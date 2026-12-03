"""Split-specific exports must not mix held-out data into training views."""

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, write_jsonl
from scripts.export_dataset import main


def record(identifier: str, split: str) -> Record:
    return Record(
        id=identifier,
        source="example",
        license="Synthetic",
        prompt="prompt",
        response="answer",
        split=split,
    )


def test_train_export_excludes_heldout_and_unbound_preferences(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    for split in ("train", "validation", "test"):
        write_jsonl([record(split, split)], source / f"{split}.jsonl")
    (source / "preferences.jsonl").write_text("invalid, must not be read")
    out = tmp_path / "out"
    assert main(["--splits-dir", str(source), "--out-dir", str(out), "--split", "train"]) == 0
    manifest = json.loads((out / "export_manifest.json").read_text())
    assert manifest["split_selection"] == "train"
    assert manifest["records"] == 1
    assert not (out / "preferences.jsonl").exists()
    assert json.loads((out / "completion.jsonl").read_text())["id"] == "train"


def test_selected_split_rejects_mislabelled_records(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    write_jsonl([record("test", "test")], source / "train.jsonl")
    with pytest.raises(SystemExit, match="split does not match"):
        main(["--splits-dir", str(source), "--out-dir", str(tmp_path / "out"), "--split", "train"])


def test_train_export_refuses_stale_files_even_with_force(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    write_jsonl([record("train", "train")], source / "train.jsonl")
    out = tmp_path / "out"
    out.mkdir()
    (out / "preferences.jsonl").write_text("old held-out data")
    with pytest.raises(SystemExit, match="must be empty"):
        main(["--splits-dir", str(source), "--out-dir", str(out), "--split", "train", "--force"])
