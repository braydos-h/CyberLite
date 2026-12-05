from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, load_records, sha256_file, write_jsonl
from scripts.quarantine_reference_cves import main


def _corpus(path: Path, rows: dict[str, list[Record]]) -> Path:
    path.mkdir()
    files = {}
    for split in ("train", "validation", "test"):
        target = path / f"{split}.jsonl"
        write_jsonl(rows.get(split, []), target)
        files[split] = {"sha256": sha256_file(target)}
    manifest = path / "manifest.json"
    manifest.write_text(json.dumps({"dataset_version": "v1", "files": files}))
    return manifest


def _record(identifier: str, split: str, response: str, group: str) -> Record:
    return Record(
        id=identifier,
        source="unit",
        license="CC0-1.0",
        prompt="Q",
        response=response,
        split=split,
        metadata={"group": group},
    )


def test_reference_cves_quarantine_complete_groups_and_check_input_hashes(tmp_path: Path) -> None:
    candidate = tmp_path / "candidate"
    reference = tmp_path / "reference"
    cmanifest = _corpus(
        candidate,
        {
            "train": [
                _record("a", "train", "CVE-2024-1234", "shared"),
                _record("b", "train", "Other text", "shared"),
                _record("c", "train", "Unrelated", "keep"),
            ]
        },
    )
    rmanifest = _corpus(reference, {"test": [_record("r", "test", "CVE-2024-1234", "r")]})
    before = sha256_file(reference / "test.jsonl")
    out = tmp_path / "out"
    args = [
        "--splits-dir",
        str(candidate),
        "--manifest",
        str(cmanifest),
        "--reference-dir",
        str(reference),
        "--reference-manifest",
        str(rmanifest),
        "--out-dir",
        str(out),
    ]
    assert main(args) == 0
    assert [r.id for r in load_records(out / "train.jsonl")] == ["c"]
    report = json.loads((out / "manifest.json").read_text())
    assert report["reference_cve_screen"] == {"direct_matches": 1, "quarantined_records": 2}
    assert sha256_file(reference / "test.jsonl") == before
    (reference / "test.jsonl").write_text("")
    args[-1] = str(tmp_path / "other")
    with pytest.raises(SystemExit, match="mismatched"):
        main(args)
