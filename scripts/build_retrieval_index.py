#!/usr/bin/env python3
"""Build a local BM25 retrieval index from the curated knowledge packs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.retrieval.knowledge import build_knowledge_index  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--knowledge-dir", default="data/synthesis/knowledge")
    parser.add_argument("--out", default="data/processed/retrieval-index")
    parser.add_argument("--k1", type=float, default=1.5)
    parser.add_argument("--b", type=float, default=0.75)
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    payload = build_knowledge_index(args.knowledge_dir, args.out, k1=args.k1, b=args.b)
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"index          : {args.out}")
        print(f"documents      : {payload['documents']}")
        print(f"domains        : {', '.join(payload['domains'])}")
        print(f"documents sha  : {payload['documents_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
