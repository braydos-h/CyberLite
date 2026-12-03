#!/usr/bin/env python
"""Measure canonical record text using a pinned, locally cached tokenizer.

This does not render a training template or estimate packing efficiency. It
fails when the requested tokenizer is unavailable; it never substitutes an
estimate in a report labeled measured. Input data and model weights are not
written or downloaded by this script.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from cyberlite.data.quality import TokenCounter, load_token_counter, token_length_report
from cyberlite.data.schema import load_records, sha256_file
from huggingface_hub import snapshot_download


class CanonicalTextCounter:
    """Avoid chat rendering so all aggregate counts use the same raw text."""

    def __init__(self, counter: TokenCounter) -> None:
        self.counter = counter
        self.name = counter.name

    def count(self, text: str) -> int:
        return self.counter.count(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="A single canonical JSONL split")
    parser.add_argument("--out", required=True, help="New report path")
    parser.add_argument("--tokenizer", default="Qwen/Qwen3.5-0.8B")
    parser.add_argument("--revision", required=True, help="Immutable tokenizer revision")
    args = parser.parse_args(argv)
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"report already exists: {out}")
    records = load_records(args.input)
    if not records:
        raise SystemExit("input split is empty")
    try:
        snapshot = Path(
            snapshot_download(args.tokenizer, revision=args.revision, local_files_only=True)
        )
    except Exception as exc:
        raise SystemExit("requested tokenizer revision is not available in local cache") from exc
    if snapshot.name != args.revision:
        raise SystemExit("tokenizer snapshot does not match the requested immutable revision")
    counter, info = load_token_counter(str(snapshot), local_only=True)
    if info["estimated"]:
        raise SystemExit("requested tokenizer revision is not available in local cache")
    info.update({"name": args.tokenizer, "revision": args.revision})
    tokens: Counter[str] = Counter()
    for record in records:
        tokens[record.source] += counter.count(record.text_for_dedup())
    total = sum(tokens.values())
    report = {
        "input": args.input,
        "input_sha256": sha256_file(args.input),
        "tokenizer": info,
        "records": len(records),
        "total_tokens": total,
        "tokens_by_source": dict(sorted(tokens.items())),
        "source_token_shares": {
            key: round(value / total, 6) for key, value in sorted(tokens.items())
        }
        if total
        else {},
        "length_distribution": token_length_report(records, CanonicalTextCounter(counter)),
        "limitations": "Canonical record text only; excludes training-template overhead and packing. Not a quality or readiness assessment.",
    }
    report["length_distribution"]["tokenizer"] = args.tokenizer
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"measured {len(records)} records and {total} tokens; report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
