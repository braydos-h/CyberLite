from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import sha256_file
from scripts.audit_dolly_candidate import audit


def test_dolly_audit_reports_counts_only_and_checks_hash(tmp_path: Path) -> None:
    source = tmp_path / "source.jsonl"
    row = {
        "instruction": "Explain a fictional security control.",
        "context": "",
        "response": "A defensive control restricts access and should be reviewed periodically.",
        "category": "general_qa",
    }
    source.write_text("\n".join(json.dumps(row) for _ in range(2)))
    benchmark = tmp_path / "benchmark.jsonl"
    benchmark.write_text(
        json.dumps(
            {
                "question": "one two three four five six seven eight nine ten eleven twelve thirteen fourteen"
            }
        )
        + "\n"
    )
    report = audit(source, sha256_file(source), [benchmark])
    assert report["counts"]["records"] == 2
    assert report["counts"]["exact_text_duplicate_records"] == 1
    assert report["counts"]["exact_response_duplicate_records"] == 1
    assert report["categories"] == {"general_qa": 2}
    assert "fictional security control" not in json.dumps(report)
    with pytest.raises(ValueError, match="SHA-256"):
        audit(source, "0" * 64, [benchmark])
