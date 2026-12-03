#!/usr/bin/env python
"""Count duplicate and cross-split overlap in candidate corpora without exporting text.

This diagnostic does not merge corpora, validate their licenses, or establish
training readiness. SimHash is a lexical approximation; semantic overlap and
unavailable corpora or benchmarks are not covered.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from cyberlite.data.cleaning import Deduplicator
from cyberlite.data.contamination import cross_split_leakage
from cyberlite.data.identifier_screen import quarantine_cross_split_cves
from cyberlite.data.schema import load_records, sha256_file


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", action="append", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    out = Path(args.out)
    if out.exists():
        raise SystemExit("report already exists")
    dirs = [Path(path).resolve() for path in args.splits_dir]
    if len(dirs) != len(set(dirs)):
        raise SystemExit("repeated corpus directory")
    splits = {name: [] for name in ("train", "validation", "test")}
    inputs = []
    for display, directory in zip(args.splits_dir, dirs, strict=True):
        file_info = {}
        for name in splits:
            path = directory / f"{name}.jsonl"
            if not path.is_file():
                raise SystemExit(f"required split missing: {path}")
            records = load_records(path)
            if any(record.split != name for record in records):
                raise SystemExit(f"split label mismatch: {path}")
            splits[name].extend(records)
            file_info[name] = {"sha256": sha256_file(path), "records": len(records)}
        inputs.append({"directory": display, "files": file_info})
    findings = cross_split_leakage(splits, threshold=3)
    _, direct, removed = quarantine_cross_split_cves(splits)
    deduper = Deduplicator(threshold=3)
    kept_sources = []
    cross_source_near = 0
    for name in splits:
        for record in splits[name]:
            duplicate, reason = deduper.is_duplicate(record.text_for_dedup())
            if not duplicate:
                kept_sources.append(record.source)
            elif reason.startswith("near:"):
                position = int(reason.split(":", 1)[1])
                if kept_sources[position - 1] != record.source:
                    cross_source_near += 1
    all_records = [record for records in splits.values() for record in records]
    report = {
        "inputs": inputs,
        "split_counts": {name: len(records) for name, records in splits.items()},
        "duplicate_record_ids": len(all_records) - len({record.id for record in all_records}),
        "cross_split_findings_by_kind": dict(
            sorted(Counter(item.kind for item in findings).items())
        ),
        "cross_split_cve_direct_matches": direct,
        "cross_split_cve_records_affected": removed,
        "global_deduplication": {
            **deduper.stats,
            "near_duplicates_cross_source": cross_source_near,
        },
        "limitations": "Only supplied splits were checked. SimHash and CVE IDs do not detect all paraphrases or conceptual overlap; duplicate findings are not adjudicated. No benchmark or human review is implied.",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"checked {len(all_records)} records from {len(dirs)} corpora; report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
