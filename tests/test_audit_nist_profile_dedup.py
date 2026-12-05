from __future__ import annotations

import json

from cyberlite.data.schema import Record
from scripts.audit_nist_profile_dedup import analyze_records


def test_nist_dedup_audit_exports_hash_counts_and_ids_not_record_text() -> None:
    records = [
        Record(
            id="row-a",
            source="nist_800_61r3",
            license="Public-Domain",
            prompt="What does this source row require?",
            response="Fictional response text retained only inside the test.",
            metadata={"upstream_id": "table:CSF-01", "csf_element_id": "CSF-01"},
        ),
        Record(
            id="row-b",
            source="nist_800_61r3",
            license="Public-Domain",
            prompt="What does this source row require?",
            response="Fictional response text retained only inside the test.",
            metadata={"upstream_id": "table:CSF-02", "csf_element_id": "CSF-02"},
        ),
    ]
    report = analyze_records(records, configured_threshold=1)
    encoded = json.dumps(report)
    assert report["exact_duplicate_pairs"] == 1
    assert report["exact_duplicate_pair_ids"][0]["left"]["id"] == "row-a"
    assert report["exact_duplicate_pair_ids"][0]["right"]["id"] == "row-b"
    assert report["configured_threshold_nonexact_pairs"] == 0
    assert "Fictional response text" not in encoded
