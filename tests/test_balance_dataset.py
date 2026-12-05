from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, write_jsonl
from scripts import balance_dataset


def _setup(tmp_path: Path) -> tuple[Path, Path]:
    source = tmp_path / "source"
    source.mkdir()
    for split in ("train", "validation", "test"):
        write_jsonl(
            [
                Record(
                    id=split,
                    source="unit",
                    license="Synthetic",
                    prompt="question",
                    response=f"answer for {split}",
                    split=split,
                )
            ],
            source / f"{split}.jsonl",
        )
    return source, tmp_path / "output"


def test_balancing_writes_only_in_output(tmp_path: Path, monkeypatch) -> None:
    source, out = _setup(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(balance_dataset, "_load_mix_policy", lambda _: {})
    monkeypatch.setattr(balance_dataset, "_quota_sample", lambda records, *a, **k: (records, {}))
    assert balance_dataset.main(["--splits-dir", str(source), "--out-dir", str(out)]) == 0
    assert json.loads((out / "manifest.json").read_text())["split_counts"] == {
        "train": 1,
        "validation": 1,
        "test": 1,
    }
    assert not (tmp_path / "data" / "manifests").exists()


def test_missing_split_fails_before_writing(tmp_path: Path) -> None:
    source, out = _setup(tmp_path)
    (source / "test.jsonl").unlink()
    with pytest.raises(SystemExit, match="required input split"):
        balance_dataset.main(["--splits-dir", str(source), "--out-dir", str(out)])
    assert not out.exists()


def test_wrong_split_field_fails_before_writing(tmp_path: Path) -> None:
    source, out = _setup(tmp_path)
    (source / "test.jsonl").write_text((source / "train.jsonl").read_text())
    with pytest.raises(SystemExit, match="split field"):
        balance_dataset.main(["--splits-dir", str(source), "--out-dir", str(out)])
    assert not out.exists()


def test_wrong_source_manifest_fails_before_writing(tmp_path: Path) -> None:
    source, out = _setup(tmp_path)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"files": {"train": {"sha256": "wrong"}}}))
    with pytest.raises(SystemExit, match="hash mismatch"):
        balance_dataset.main(
            ["--splits-dir", str(source), "--out-dir", str(out), "--source-manifest", str(manifest)]
        )
    assert not out.exists()


@pytest.mark.parametrize("nested", ["source-in-output", "output-in-source"])
def test_overlapping_paths_fail_before_writing(tmp_path: Path, nested: str) -> None:
    source, out = _setup(tmp_path)
    if nested == "output-in-source":
        out = source / "balanced"
    else:
        out = tmp_path
    with pytest.raises(SystemExit, match="must not overlap"):
        balance_dataset.main(["--splits-dir", str(source), "--out-dir", str(out), "--force"])


def test_force_does_not_leave_unrelated_stale_files(tmp_path: Path, monkeypatch) -> None:
    source, out = _setup(tmp_path)
    out.mkdir()
    (out / "stale.jsonl").write_text("old data")
    monkeypatch.setattr(balance_dataset, "_load_mix_policy", lambda _: {})
    monkeypatch.setattr(balance_dataset, "_quota_sample", lambda records, *a, **k: (records, {}))
    with pytest.raises(SystemExit, match="unexpected files"):
        balance_dataset.main(["--splits-dir", str(source), "--out-dir", str(out), "--force"])
    assert (out / "stale.jsonl").read_text() == "old data"
    assert not (out / "manifest.json").exists()
