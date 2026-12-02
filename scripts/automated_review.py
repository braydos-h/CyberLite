#!/usr/bin/env python3
"""Run deterministic automated review checks over every accepted record."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.data.automated_review import (  # noqa: E402
    review_directory,
    write_flagged,
    write_report,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", default="data/processed/synthesis-production-balanced")
    parser.add_argument(
        "--out",
        default="data/manifests/synthesis-production-balanced/automated_review.json",
    )
    parser.add_argument(
        "--flagged-out",
        default="data/processed/synthesis-production-balanced/automated_review_flags.jsonl",
    )
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report, reviews = review_directory(args.splits_dir)
    write_report(report, args.out)
    write_flagged(reviews, args.flagged_out)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"records        : {report['total_records']}")
        print(f"passed         : {report['passed']}")
        print(f"flagged        : {report['flagged']}")
        print(f"coverage       : {report['coverage_ratio']:.3f}")
        print(f"check failures : {report['check_failures']}")
        print(f"report         : {args.out}")
        print(f"flagged ids    : {args.flagged_out}")
        print("note: automated checks are not technical or human review")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
