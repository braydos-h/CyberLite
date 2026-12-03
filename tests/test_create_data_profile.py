"""Profiles preserve held-out splits and refuse unverifiable inputs."""

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, sha256_file, write_jsonl
from scripts import create_data_profile


def make_input(tmp_path: Path) -> tuple[Path, Path]:
    source = tmp_path / "source"
    source.mkdir()
    files = {}
    for name, count in (("train", 4), ("validation", 1), ("test", 1)):
        records = [
            Record(
                id=f"{name}{i}",
                source="example",
                license="Synthetic",
                split=name,
                prompt="question",
                response=f"answer {i}",
            )
            for i in range(count)
        ]
        path = source / f"{name}.jsonl"
        write_jsonl(records, path)
        files[name] = {"sha256": sha256_file(path)}
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"files": files}))
    return source, manifest


def test_profile_is_reproducible_and_preserves_holdouts(tmp_path: Path, monkeypatch) -> None:
    source, manifest = make_input(tmp_path)
    monkeypatch.setitem(create_data_profile.PROFILE_SIZES, "smoke", 2)
    versions = []
    for name in ("a", "b"):
        out = tmp_path / name
        assert (
            create_data_profile.main(
                [
                    "--splits-dir",
                    str(source),
                    "--manifest",
                    str(manifest),
                    "--out-dir",
                    str(out),
                    "--profile",
                    "smoke",
                ]
            )
            == 0
        )
        report = json.loads((out / "manifest.json").read_text())
        versions.append(report["dataset_version"])
        assert report["split_counts"] == {"train": 2, "validation": 1, "test": 1}
        for split in ("validation", "test"):
            assert (out / f"{split}.jsonl").read_bytes() == (source / f"{split}.jsonl").read_bytes()
    assert versions[0] == versions[1]
    assert (tmp_path / "a/train.jsonl").read_bytes() == (tmp_path / "b/train.jsonl").read_bytes()


def test_profile_refuses_bad_hash_and_insufficient_input(tmp_path: Path) -> None:
    source, manifest = make_input(tmp_path)
    args = [
        "--splits-dir",
        str(source),
        "--manifest",
        str(manifest),
        "--out-dir",
        str(tmp_path / "out"),
        "--profile",
        "production",
    ]
    with pytest.raises(SystemExit, match="requires 100000"):
        create_data_profile.main(args)
    (source / "test.jsonl").write_text("")
    with pytest.raises(SystemExit, match="hash mismatch"):
        create_data_profile.main(args)
