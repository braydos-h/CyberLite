"""Benchmark checks report count-only findings and fail on missing inputs."""

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, write_jsonl
from scripts.check_dataset_benchmarks import main


def test_identifier_overlap_is_reported_without_disclosure(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    for split in ("train", "validation", "test"):
        records = []
        if split == "train":
            records = [
                Record(
                    id="unit",
                    source="unit",
                    license="Synthetic",
                    split=split,
                    prompt="Review CVE-2025-12345",
                    response="Example response",
                )
            ]
        write_jsonl(records, source / f"{split}.jsonl")
    eval_dir = tmp_path / "eval"
    eval_dir.mkdir()
    (eval_dir / "eval.jsonl").write_text(
        json.dumps(
            {
                "question": "CVE-2025-12345 one two three four five six seven eight nine ten eleven twelve thirteen fourteen"
            }
        )
        + "\n"
    )
    out = tmp_path / "report.json"
    assert main(["--splits-dir", str(source), "--eval-dir", str(eval_dir), "--out", str(out)]) == 0
    report = json.loads(out.read_text())
    assert report["identifier_direct_matches"] == 1
    assert "CVE-2025-12345" not in out.read_text()
    (source / "test.jsonl").unlink()
    with pytest.raises(SystemExit, match="missing split"):
        main(
            [
                "--splits-dir",
                str(source),
                "--eval-dir",
                str(eval_dir),
                "--out",
                str(tmp_path / "next.json"),
            ]
        )


def test_empty_dataset_is_not_a_pass(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    for split in ("train", "validation", "test"):
        write_jsonl([], source / f"{split}.jsonl")
    eval_dir = tmp_path / "eval"
    eval_dir.mkdir()
    with pytest.raises(SystemExit, match="no records"):
        main(
            [
                "--splits-dir",
                str(source),
                "--eval-dir",
                str(eval_dir),
                "--out",
                str(tmp_path / "report.json"),
            ]
        )
