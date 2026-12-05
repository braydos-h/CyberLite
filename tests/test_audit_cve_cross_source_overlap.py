from __future__ import annotations

import json
from pathlib import Path

from scripts.audit_cve_cross_source_overlap import compare_datasets


def _write_dataset(
    path: Path, *, train: list[dict], validation: list[dict], test: list[dict]
) -> None:
    path.mkdir()
    for split, records in (("train", train), ("validation", validation), ("test", test)):
        (path / f"{split}.jsonl").write_text(
            "".join(json.dumps(record) + "\n" for record in records), encoding="utf-8"
        )


def test_cross_source_cve_report_counts_split_pairs_without_ids(tmp_path: Path) -> None:
    left = tmp_path / "left"
    right = tmp_path / "right"
    _write_dataset(
        left,
        train=[{"metadata": {"cve_aliases": ["CVE-2024-1000"]}}],
        validation=[{"metadata": {"cve_id": "CVE-2024-2000"}}],
        test=[],
    )
    _write_dataset(
        right,
        train=[{"metadata": {"cve_id": "CVE-2024-1000"}}],
        validation=[],
        test=[{"metadata": {"cve_id": "CVE-2024-2000"}}],
    )

    report = compare_datasets(left, right)

    assert report["shared_unique_cve_ids"] == 2
    assert report["matched_record_pairs"] == 2
    assert report["same_split_record_pairs"] == 1
    assert report["cross_split_record_pairs"] == 1
    assert report["split_pair_counts"]["validation:test"] == 1
    assert "CVE-2024-1000" not in json.dumps(report)
