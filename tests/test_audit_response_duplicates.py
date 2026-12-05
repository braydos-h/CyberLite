from __future__ import annotations

from pathlib import Path

from cyberlite.data.schema import Record, write_jsonl
from scripts.audit_response_duplicates import audit


def _record(identifier: str, split: str, response: str) -> Record:
    return Record(
        id=identifier,
        source="unit",
        license="CC0-1.0",
        split=split,
        prompt=f"Prompt {identifier}",
        response=response,
    )


def test_response_audit_separates_within_split_and_cross_split_matches(tmp_path: Path) -> None:
    write_jsonl([_record("t", "test", "Common answer")], tmp_path / "test.jsonl")
    write_jsonl([_record("v", "validation", "common   answer")], tmp_path / "validation.jsonl")
    write_jsonl(
        [_record("a", "train", "Common answer"), _record("b", "train", "Common answer")],
        tmp_path / "train.jsonl",
    )
    report = audit(tmp_path)
    assert report["response_exact_duplicate_records"] == 3
    assert report["cross_split_exact_response_matches"] == {
        "test": 0,
        "train": 2,
        "validation": 1,
    }
    assert report["cross_split_simhash_response_matches"] == {
        "train": 2,
        "validation": 1,
    }
