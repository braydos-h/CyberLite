from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.data.sources import SourceSpec, normalize_source


def _payload() -> dict:
    return {
        "id": "GO-2024-1234",
        "modified": "2024-01-01T00:00:00Z",
        "summary": "Fictional parsing issue",
        "details": "A fictional parser mishandles invalid input, which may cause a denial of service. "
        "The circumstances and affected versions must be checked in the original advisory.",
        "aliases": ["CVE-2024-12345", "GHSA-2345-6789-cfgh"],
        "credits": [{"name": "Excluded contact"}],
        "affected": [{"ranges": [{"events": [{"fixed": "1.2.3"}]}]}],
    }


def _spec() -> SourceSpec:
    return SourceSpec(
        name="go_test", title="Go test", kind="go_vulndb", license="CC-BY-4.0", revision="a" * 40
    )


def test_go_advisory_extract_retains_aliases_and_scope(tmp_path: Path) -> None:
    path = tmp_path / "entry.json"
    path.write_text(json.dumps(_payload()))
    records = normalize_source(path, _spec())
    assert len(records) == 1
    record = records[0]
    assert record.metadata["aliases"] == ["CVE-2024-12345", "GHSA-2345-6789-cfgh"]
    assert record.metadata["review_status"] == "pending-technical-review"
    assert record.metadata["source_allowed_uses"] == ["research"]
    assert "Structured affected-package ranges and remediation are omitted" in record.response
    assert "1.2.3" not in record.response
    assert "Excluded contact" not in json.dumps(record.to_dict())
    assert record.url.endswith("GO-2024-1234")
    assert record.metadata["source_evidence"].endswith("/data/osv/GO-2024-1234.json")
    assert "a" * 40 in record.metadata["source_evidence"]


def test_withdrawn_go_advisory_is_not_normalized(tmp_path: Path) -> None:
    data = _payload()
    data["withdrawn"] = "2024-02-01T00:00:00Z"
    path = tmp_path / "entry.json"
    path.write_text(json.dumps(data))
    assert normalize_source(path, _spec()) == []


def test_placeholder_date_and_duplicate_summary_are_not_presented_as_facts(tmp_path: Path) -> None:
    data = _payload()
    data["modified"] = "0001-01-01T00:00:00Z"
    data["summary"] = data["details"]
    path = tmp_path / "entry.json"
    path.write_text(json.dumps(data))
    record = normalize_source(path, _spec())[0]
    assert "0001-01-01" not in record.response
    assert "timestamp is a placeholder" in record.response
    assert record.response.count(data["details"]) == 1
    assert record.metadata["source_modified_placeholder"] is True


@pytest.mark.parametrize("field", ["aliases", "details"])
def test_invalid_or_oversized_go_advisory_fails_closed(tmp_path: Path, field: str) -> None:
    data = _payload()
    data[field] = ["arbitrary contact"] if field == "aliases" else "x" * 25_000
    path = tmp_path / "entry.json"
    path.write_text(json.dumps(data))
    # The outcome API quarantines per-file errors; fail-fast surfaces them.
    from cyberlite.data.sources import normalize_source_outcome

    with pytest.raises(ValueError):
        normalize_source_outcome(path, _spec(), fail_fast=True)
