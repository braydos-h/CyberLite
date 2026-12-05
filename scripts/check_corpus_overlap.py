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
from cyberlite.data.semantic import find_near_duplicates


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", action="append", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument(
        "--minhash-max-pairs", type=int, default=100_000, help="Candidate-pair cap (1 to 2,000,000)"
    )
    parser.add_argument(
        "--minhash", action="store_true", help="Run an additional bounded MinHash lexical screen"
    )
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
    minhash_report = None
    if args.minhash:
        if not 1 <= args.minhash_max_pairs <= 2_000_000:
            raise SystemExit("MinHash candidate cap must be between 1 and 2,000,000")
        if len(all_records) > 5000:
            raise SystemExit("MinHash diagnostic is limited to 5,000 records")
        by_id = {record.id: record for record in all_records}
        if len(by_id) != len(all_records):
            raise SystemExit("MinHash diagnostic requires unique record IDs")
        minhash_stats: dict[str, int | bool] = {}
        pairs = find_near_duplicates(
            all_records, threshold=0.8, max_pairs=args.minhash_max_pairs, stats=minhash_stats
        )
        minhash_report = {
            "threshold": 0.8,
            "candidate_limit": args.minhash_max_pairs,
            **minhash_stats,
            "reported_pairs": len(pairs),
            "cross_source_pairs": sum(
                by_id[p.left_id].source != by_id[p.right_id].source for p in pairs
            ),
            "cross_split_pairs": sum(
                by_id[p.left_id].split != by_id[p.right_id].split for p in pairs
            ),
            "limitations": "Approximate five-word-shingle MinHash/LSH with a finite candidate-pair cap; a hit means the screen is incomplete. Paraphrases and missed LSH candidates are possible.",
        }
    report = {
        "inputs": inputs,
        "split_counts": {name: len(records) for name, records in splits.items()},
        "duplicate_record_ids": len(all_records) - len({record.id for record in all_records}),
        "cross_split_findings_by_kind": dict(
            sorted(Counter(item.kind for item in findings).items())
        ),
        "cross_split_cve_direct_matches": direct,
        "cross_split_cve_records_affected": removed,
        "minhash": minhash_report,
        "global_deduplication": {
            **deduper.stats,
            "near_duplicates_cross_source": cross_source_near,
        },
        "limitations": "Only supplied splits were checked. SimHash and CVE IDs do not detect all paraphrases or conceptual overlap; duplicate findings are not adjudicated. No benchmark or human review is implied.",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"checked {len(all_records)} records from {len(dirs)} corpora; report: {out}")
    if minhash_report and minhash_report["candidate_cap_hit"]:
        print("MinHash candidate cap hit; diagnostic is incomplete")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
