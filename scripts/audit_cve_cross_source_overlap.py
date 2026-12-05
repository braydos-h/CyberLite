#!/usr/bin/env python3
"""Count CVE identifier overlap across two prepared dataset directories.

The report contains split-pair counts and file hashes only. It does not emit
CVE IDs, source text, or record identifiers.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ("train", "validation", "test")


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _cve_by_split(dataset_dir: Path) -> tuple[dict[str, list[str]], dict[str, str]]:
    found: defaultdict[str, list[str]] = defaultdict(list)
    hashes: dict[str, str] = {}
    for split in SPLITS:
        path = dataset_dir / f"{split}.jsonl"
        if not path.is_file():
            raise FileNotFoundError(f"missing {split} split in {dataset_dir}")
        hashes[split] = _hash_file(path)
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid JSONL at {path}:{line_number}") from exc
                metadata = record.get("metadata", {})
                if not isinstance(metadata, dict):
                    continue
                candidates: list[Any] = []
                cve_id = metadata.get("cve_id")
                if isinstance(cve_id, str):
                    candidates.append(cve_id)
                aliases = metadata.get("cve_aliases", [])
                if isinstance(aliases, list):
                    candidates.extend(aliases)
                for identifier in candidates:
                    if isinstance(identifier, str) and identifier.startswith("CVE-"):
                        found[identifier].append(split)
    return dict(found), hashes


def compare_datasets(left_dir: Path, right_dir: Path) -> dict[str, Any]:
    """Return count-only cross-source CVE matches and split-pair counts."""
    left, left_hashes = _cve_by_split(left_dir)
    right, right_hashes = _cve_by_split(right_dir)
    shared = set(left) & set(right)
    pairs: Counter[tuple[str, str]] = Counter()
    left_records = 0
    right_records = 0
    for identifier in shared:
        left_records += len(left[identifier])
        right_records += len(right[identifier])
        for left_split in left[identifier]:
            for right_split in right[identifier]:
                pairs[(left_split, right_split)] += 1
    matrix = {
        f"{left_split}:{right_split}": pairs[(left_split, right_split)]
        for left_split in SPLITS
        for right_split in SPLITS
    }
    cross_split_pairs = sum(
        count for (left_split, right_split), count in pairs.items() if left_split != right_split
    )
    return {
        "schema_version": 1,
        "method": "exact-primary-CVE-identifier-intersection-v1",
        "left_dataset": str(left_dir),
        "right_dataset": str(right_dir),
        "left_split_sha256": left_hashes,
        "right_split_sha256": right_hashes,
        "shared_unique_cve_ids": len(shared),
        "left_records_with_shared_cve": left_records,
        "right_records_with_shared_cve": right_records,
        "matched_record_pairs": sum(pairs.values()),
        "cross_split_record_pairs": cross_split_pairs,
        "same_split_record_pairs": sum(pairs.values()) - cross_split_pairs,
        "split_pair_counts": matrix,
        "limitations": [
            "Exact CVE IDs identify related vulnerability records, not semantic duplicates.",
            "This report does not decide whether source-specific additional details are useful.",
            "Distinct CVEs and paraphrased or non-CVE records are outside this screen.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--left",
        type=Path,
        default=ROOT / "data/processed/psf-python-vulnerability-intelligence-v1",
    )
    parser.add_argument(
        "--right",
        type=Path,
        default=ROOT / "data/processed/nvd-vulnerability-intelligence-2020-2025-v2",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "docs/reports/psf-nvd-cross-source-cve-overlap-v1.json",
    )
    args = parser.parse_args()
    report = compare_datasets(args.left, args.right)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        "shared_cves={shared_unique_cve_ids} cross_split_pairs={cross_split_record_pairs} "
        "report={report}".format(**report, report=args.out)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
