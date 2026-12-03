from __future__ import annotations

import json

from cyberlite.data.identifier_screen import quarantine_cross_split_cves
from cyberlite.data.integrity import verify_dataset
from cyberlite.data.schema import Record


def _record(record_id: str, text: str, *, split: str, group: str | None = None) -> Record:
    return Record(
        id=record_id,
        source="unit",
        license="Synthetic",
        prompt="Question",
        response=text,
        split=split,
        metadata={"group": group or record_id},
    )


def test_cve_quarantine_preserves_heldout_and_groups() -> None:
    splits = {
        "test": [_record("test", "cve\u20102025\u201012345", split="test")],
        "validation": [_record("val", "CVE-2025-12345", split="validation")],
        "train": [
            _record("train", "case CVE-2025-12345", split="train", group="doc"),
            _record("peer", "another section", split="train", group="doc"),
            _record("other", "CVE-2025-12346", split="train"),
            _record("other2", "CVE-2025-12346", split="train"),
        ],
    }
    kept, direct, removed = quarantine_cross_split_cves(splits)
    assert [r.id for r in kept["test"]] == ["test"]
    assert kept["validation"] == []
    assert [r.id for r in kept["train"]] == ["other", "other2"]
    assert (direct, removed) == (2, 3)


def test_integrity_blocks_identifier_overlap_in_metadata(dataset_builder) -> None:
    identifier = "CVE-2025-12345"
    built = dataset_builder(
        splits={
            "train": [
                {
                    "id": "a",
                    "source": "unit",
                    "license": "Synthetic",
                    "prompt": "q1",
                    "response": "unrelated text",
                    "metadata": {"nested": {"cve": identifier}},
                }
            ],
            "validation": [],
            "test": [
                {
                    "id": "b",
                    "source": "unit",
                    "license": "Synthetic",
                    "prompt": "q2",
                    "response": "different summary " + identifier,
                }
            ],
        }
    )
    report = verify_dataset(
        train_file=built["paths"]["train"],
        validation_file=built["paths"]["validation"],
        test_file=built["paths"]["test"],
        manifest_file=built["manifest"],
        expected_version=built["version"],
        expected_split_counts=built["manifest_data"]["split_counts"],
        profile="research",
        require_contamination_screen=False,
        base_dir=built["root"].parent,
    )
    assert any(issue.check == "cve_cross_split_leakage" for issue in report.errors)
    assert report.cve_cross_split == {"direct_matches": 1, "records_affected_including_groups": 1}
    assert identifier not in json.dumps(report.to_dict())
