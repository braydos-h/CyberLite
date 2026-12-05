#!/usr/bin/env python
"""Count response-level five-word-shingle similarity in one bounded split.

This exact pairwise diagnostic is quadratic and deliberately limited to 5,000
records. It exports counts only, makes no deduplication decision and detects
lexical overlap rather than semantic equivalence.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cyberlite.data.schema import load_records, sha256_file
from cyberlite.data.semantic import shingles


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    out = Path(args.out)
    if out.exists():
        raise SystemExit("report already exists")
    records = load_records(args.input)
    if not records or len(records) > 5000:
        raise SystemExit("input must contain 1 to 5,000 records")
    if any(record.kind != "completion" for record in records):
        raise SystemExit("this response-only diagnostic requires completion records")
    sets = [shingles(record.response or "") for record in records]
    bins = {"at_least_0.70": 0, "at_least_0.75": 0, "at_least_0.88": 0, "exact": 0}
    for i, left in enumerate(sets):
        for right in sets[i + 1 :]:
            union = len(left | right)
            similarity = len(left & right) / union if union else 0.0
            bins["at_least_0.70"] += similarity >= 0.70
            bins["at_least_0.75"] += similarity >= 0.75
            bins["at_least_0.88"] += similarity >= 0.88
            bins["exact"] += similarity == 1.0
    report = {
        "input": args.input,
        "input_sha256": sha256_file(args.input),
        "records": len(records),
        "possible_pairs": len(records) * (len(records) - 1) // 2,
        "response_five_shingle_jaccard_pair_counts": bins,
        "limitations": "Counts are pairs, not records or verified duplicates. Thresholds are descriptive; shingle similarity is lexical, ignores semantic equivalence, and no record was removed or reviewed.",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"checked {report['possible_pairs']} response pairs; report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
