from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.data.sources import SourceSpec, normalize_source, normalize_source_outcome


def _spec() -> SourceSpec:
    return SourceSpec(
        name="dolly15k_candidate",
        title="Dolly",
        kind="dolly_context_free",
        license="CC-BY-SA-3.0",
        revision="abc",
        url="https://example.invalid/pinned.jsonl",
        terms_url="https://example.invalid/terms",
    )


def test_dolly_adapter_excludes_reference_context_and_preserves_lineage(tmp_path: Path) -> None:
    path = tmp_path / "data.jsonl"
    rows = [
        {
            "instruction": "Explain briefly",
            "context": "",
            "response": "An answer.",
            "category": "general_qa",
        },
        {
            "instruction": "Summarize",
            "context": "Excluded reference",
            "response": "A summary",
            "category": "summarization",
        },
        {
            "instruction": "Unknown category",
            "context": "",
            "response": "A response",
            "category": "other",
        },
    ]
    path.write_text("\n".join(json.dumps(row) for row in rows))
    records = normalize_source(path, _spec())
    assert len(records) == 1
    record = records[0]
    assert record.metadata["upstream_id"] == "line-1"
    assert record.metadata["source_allowed_uses"] == ["research"]
    assert record.metadata["human_reviewed"] is False
    assert record.url == "https://example.invalid/pinned.jsonl"
    assert record.metadata["terms_url"] == "https://example.invalid/terms"
    assert "Excluded reference" not in json.dumps(record.to_dict())


def test_dolly_adapter_rejects_bad_schema_without_partial_output(tmp_path: Path) -> None:
    path = tmp_path / "bad.jsonl"
    path.write_text(
        json.dumps({"instruction": "q", "context": [], "response": "a", "category": "general_qa"})
    )
    with pytest.raises(ValueError, match="invalid Dolly"):
        normalize_source_outcome(path, _spec(), fail_fast=True)
