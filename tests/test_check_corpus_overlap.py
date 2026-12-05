"""Corpus overlap diagnostics report counts without exposing record content."""

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, write_jsonl
from scripts.check_corpus_overlap import main


def test_overlap_detected_without_exporting_identifiers(tmp_path: Path) -> None:
    sources = []
    for idx in range(2):
        source = tmp_path / f"c{idx}"
        source.mkdir()
        sources.append(source)
        for split in ("train", "validation", "test"):
            records = []
            if (idx, split) in ((0, "train"), (1, "test")):
                records = [
                    Record(
                        id=f"r{idx}",
                        source=f"s{idx}",
                        license="Synthetic",
                        split=split,
                        prompt="Check CVE-2024-12345",
                        response="Example answer",
                    )
                ]
            write_jsonl(records, source / f"{split}.jsonl")
    out = tmp_path / "report.json"
    assert (
        main(
            [
                "--splits-dir",
                str(sources[0]),
                "--splits-dir",
                str(sources[1]),
                "--out",
                str(out),
                "--minhash",
            ]
        )
        == 0
    )
    text = out.read_text()
    report = json.loads(text)
    assert report["cross_split_cve_direct_matches"] == 1
    assert report["minhash"]["cross_split_pairs"] == 1
    assert report["cross_split_findings_by_kind"]["exact"] == 1
    assert "CVE-2024-12345" not in text
    capped = tmp_path / "capped.json"
    assert (
        main(
            [
                "--splits-dir",
                str(sources[0]),
                "--splits-dir",
                str(sources[1]),
                "--out",
                str(capped),
                "--minhash",
                "--minhash-max-pairs",
                "1",
            ]
        )
        == 2
    )
    assert json.loads(capped.read_text())["minhash"]["candidate_cap_hit"] is True
    with pytest.raises(SystemExit, match="already exists"):
        main(["--splits-dir", str(sources[0]), "--out", str(out)])
