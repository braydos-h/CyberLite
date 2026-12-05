"""New MinHash views preserve held-out data and refuse unchecked inputs."""

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, sha256_file, write_jsonl
from scripts.quarantine_cross_split_minhash import main


def test_view_quarantines_train_match_and_preserves_validation(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    files = {}
    for split in ("train", "validation", "test"):
        records = []
        if split != "test":
            records = [
                Record(
                    id=split,
                    source="x",
                    license="Synthetic",
                    split=split,
                    prompt="question",
                    response="distinctive source text " * 40,
                )
            ]
        path = source / f"{split}.jsonl"
        write_jsonl(records, path)
        files[split] = {"sha256": sha256_file(path)}
    parent = tmp_path / "manifest.json"
    parent.write_text(json.dumps({"files": files, "dataset_version": "parent"}))
    out = tmp_path / "view"
    args = ["--splits-dir", str(source), "--manifest", str(parent), "--out-dir", str(out)]
    assert main(args) == 0
    report = json.loads((out / "manifest.json").read_text())
    assert report["split_counts"] == {"train": 0, "validation": 1, "test": 0}
    assert report["cross_split_minhash"]["cross_split_pairs"] == 1
    assert report["manual_review"]["completed"] is False
    quarantine = json.loads((out / "quarantine.jsonl").read_text())
    assert quarantine["reason"] == "cross_split_minhash"
    assert quarantine["record"]["id"] == "train"
    assert (out / "validation.jsonl").read_bytes() == (source / "validation.jsonl").read_bytes()
    with pytest.raises(SystemExit, match="must be empty"):
        main(args)


def test_view_refuses_unverified_parent(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    parent = tmp_path / "manifest.json"
    parent.write_text("{}")
    with pytest.raises(SystemExit, match="hash mismatch"):
        main(
            [
                "--splits-dir",
                str(source),
                "--manifest",
                str(parent),
                "--out-dir",
                str(tmp_path / "out"),
            ]
        )
