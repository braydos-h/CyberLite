#!/usr/bin/env python3
"""Enforce a quantisation quality-regression gate on two evaluation summaries."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.inference.quant_gate import (  # noqa: E402
    QuantizationGateError,
    evaluate_gate,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--task", default="mcq")
    parser.add_argument("--min-retention", type=float, default=0.95)
    parser.add_argument("--max-absolute-drop", type=float, default=0.02)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = evaluate_gate(
            args.reference,
            args.candidate,
            task=args.task,
            min_retention=args.min_retention,
            max_absolute_drop=args.max_absolute_drop,
        )
    except (OSError, QuantizationGateError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(f"reference : {result.reference_accuracy:.4f}")
        print(f"candidate : {result.candidate_accuracy:.4f}")
        print(f"retention : {result.retention:.4f} (min {result.min_retention})")
        print(f"drop      : {result.absolute_drop:.4f} (max {result.max_absolute_drop})")
        print(f"passed    : {result.passed} ({result.reason})")
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
