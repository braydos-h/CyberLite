from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.data.identifier_screen import screen_cve_identifiers
from cyberlite.data.schema import Record


def test_cve_screen_removes_group_and_handles_nested_unicode(tmp_path: Path) -> None:
    evaluation = tmp_path / "held-out.jsonl"
    evaluation.write_text(json.dumps({"nested": [{"value": "cve\u20102024\u201012345"}]}) + "\n")
    records = [
        Record(
            id="a",
            source="test",
            license="Synthetic",
            prompt="p",
            response="r",
            metadata={"cve_id": "CVE-2024-12345", "group": "same"},
        ),
        Record(
            id="b",
            source="test",
            license="Synthetic",
            prompt="p",
            response="r",
            metadata={"group": "same"},
        ),
        Record(
            id="c",
            source="test",
            license="Synthetic",
            prompt="p",
            response="r",
            metadata={"group": "different"},
        ),
    ]
    kept, direct, removed = screen_cve_identifiers(records, [str(evaluation)])
    assert [record.id for record in kept] == ["c"]
    assert (direct, removed) == (1, 2)


def test_cve_screen_fails_closed_on_bad_evaluation_json(tmp_path: Path) -> None:
    evaluation = tmp_path / "broken.jsonl"
    evaluation.write_text('{"broken":\n')
    with pytest.raises(json.JSONDecodeError):
        screen_cve_identifiers([], [str(evaluation)])
