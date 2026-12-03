from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.data.build_synthesis import BuildOptions, _contamination, build, write_build
from cyberlite.data.schema import Record, load_records

from test_synthesis import _fact, _pack


def _options(tmp_path: Path, **overrides) -> BuildOptions:
    options = BuildOptions(
        packs_dir=tmp_path,
        out_dir=tmp_path / "out",
        manifest_dir=tmp_path / "manifest",
        stage="calibration",
        limit=20,
        pilot_dir=None,
        include_pilot=False,
        evaluation_dir=tmp_path / "eval",
        tokenizer="missing/tokenizer",
        tokenizer_local_only=True,
        semantic_threshold=0.95,
    )
    for key, value in overrides.items():
        setattr(options, key, value)
    return options


def test_build_is_deterministic_and_splits(tmp_path: Path) -> None:
    _pack(tmp_path, [_fact("lnx-test-001"), _fact("lnx-test-002")])
    first = build(_options(tmp_path))
    second = build(_options(tmp_path))
    first_ids = [record.id for record in first.records]
    second_ids = [record.id for record in second.records]
    assert first_ids == second_ids
    assert first.manifest["accepted_records"] == len(first.records)
    assert set(first.splits) == {"train", "validation", "test"}
    assert first.preferences
    assert all(record.metadata["token_count"] >= 0 for record in first.records)
    assert first.manifest["contamination"]["status"] == "not_screened"


def test_write_and_reload(tmp_path: Path) -> None:
    _pack(tmp_path)
    options = _options(tmp_path)
    result = build(options)
    manifest = write_build(result, options)
    reloaded = load_records(options.out_dir / "train.jsonl")
    assert len(reloaded) == manifest["split_counts"]["train"]
    preferences = (options.out_dir / "preferences.jsonl").read_text().strip().splitlines()
    assert preferences
    assert json.loads(preferences[0])["chosen"] != json.loads(preferences[0])["rejected"]


def test_limit_is_respected(tmp_path: Path) -> None:
    _pack(tmp_path)
    result = build(_options(tmp_path, limit=5))
    assert len(result.records) <= 5


def test_synthesis_quarantines_cve_group_without_disclosing_identifier(tmp_path: Path) -> None:
    options = _options(tmp_path)
    options.evaluation_dir.mkdir()
    identifier = "CVE-2025-12345"
    (options.evaluation_dir / "heldout.jsonl").write_text(
        json.dumps({"question": identifier + " " + " ".join(f"word{i}" for i in range(20))}) + "\n"
    )
    records = [
        Record(
            id="a",
            source="unit",
            license="Synthetic",
            prompt="Analyze",
            response=identifier,
            metadata={"group": "g"},
        ),
        Record(
            id="b",
            source="unit",
            license="Synthetic",
            prompt="Other",
            response="group peer",
            metadata={"group": "g"},
        ),
        Record(id="c", source="unit", license="Synthetic", prompt="Separate", response="unrelated"),
    ]
    kept, rejected, report = _contamination(records, options)
    assert [record.id for record in kept] == ["c"]
    assert len(rejected) == 2
    assert report["cve_identifier_screen"]["direct_matches"] == 1
    assert identifier not in json.dumps([rejected, report])


def test_synthesis_invalid_evaluation_json_fails_closed(tmp_path: Path) -> None:
    options = _options(tmp_path)
    options.evaluation_dir.mkdir()
    (options.evaluation_dir / "bad.jsonl").write_text("invalid json with enough words " * 5)
    with pytest.raises(ValueError):
        _contamination([], options)


def test_synthesis_identifier_screen_precedes_quality_rejection(
    tmp_path: Path, monkeypatch
) -> None:
    from cyberlite.data import build_synthesis

    _pack(tmp_path)
    options = _options(tmp_path)
    options.evaluation_dir.mkdir()
    identifier = "CVE-2025-12345"
    text = " ".join(f"distinctword{i}" for i in range(20))
    (options.evaluation_dir / "heldout.jsonl").write_text(
        json.dumps({"question": identifier + " " + text}) + "\n"
    )
    record = Record(id=identifier, source="unit", license="Synthetic", prompt="short", response="x")
    monkeypatch.setattr(build_synthesis, "_stratified_sample", lambda *_: [record])
    result = build(options)
    assert result.manifest["considered_candidates"] == 1
    assert result.manifest["contamination"]["cve_identifier_screen"]["direct_matches"] == 1
    assert len(result.rejected) == 1
    assert identifier not in json.dumps([result.rejected, result.manifest["contamination"]])
