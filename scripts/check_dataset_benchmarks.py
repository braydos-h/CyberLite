#!/usr/bin/env python
"""Report held-out benchmark overlap counts without exporting matched records.

Screens the supplied dataset splits against locally available JSONL benchmarks.
This diagnostic does not remove records or certify absent/semantic contamination.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cyberlite.data.contamination import build_benchmark_index, check_contamination_v2
from cyberlite.data.identifier_screen import screen_cve_identifiers
from cyberlite.data.schema import load_records, sha256_file


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", required=True, type=Path)
    parser.add_argument("--eval-dir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.out.exists():
        raise SystemExit("report already exists")
    records = []
    inputs = {}
    for name in ("train", "validation", "test"):
        path = args.splits_dir / f"{name}.jsonl"
        if not path.is_file():
            raise SystemExit(f"missing split: {path}")
        loaded = load_records(path)
        if any(record.split != name for record in loaded):
            raise SystemExit(f"split label mismatch: {path}")
        inputs[name] = {"sha256": sha256_file(path), "records": len(loaded)}
        records.extend(loaded)
    if not records:
        raise SystemExit("dataset contains no records")
    if len({record.id for record in records}) != len(records):
        raise SystemExit("duplicate record IDs")
    eval_files = sorted(args.eval_dir.glob("*.jsonl"))
    if not eval_files:
        raise SystemExit("no local evaluation files")
    # Both parsers must succeed; an empty benchmark index is not a pass.
    index = build_benchmark_index(eval_files, n=13)
    after_ids, direct, removed = screen_cve_identifiers(records, [str(p) for p in eval_files])
    kept, findings, _ = check_contamination_v2(
        after_ids, index, threshold=0.2, group_quarantine=True
    )
    report = {
        "inputs": inputs,
        "benchmark_files": {p.name: sha256_file(p) for p in eval_files},
        "records": len(records),
        "identifier_direct_matches": direct,
        "identifier_group_records_affected": removed,
        "lexical_findings": len(findings),
        "lexical_group_records_affected": len(after_ids) - len(kept),
        "limitations": "Exact CVE and 13-gram lexical checks only; unavailable benchmarks, paraphrases, translations, and conceptual overlap remain unchecked. Counts are not a training approval.",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"screened {len(records)} records against {len(eval_files)} benchmark files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
