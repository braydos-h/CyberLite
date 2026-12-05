#!/usr/bin/env python
"""Count exact and SimHash response repetitions without exporting text."""

from __future__ import annotations

import argparse
import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path

from cyberlite.data.cleaning import Deduplicator, hamming_distance, simhash64
from cyberlite.data.schema import load_records, sha256_file

_PRIORITY = ("test", "validation", "train")


def _key(response: str) -> str:
    normalized = " ".join(unicodedata.normalize("NFKC", response).casefold().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _matches_index(index: Deduplicator, response: str) -> bool:
    key = index._exact_key(response)
    if key in index._exact:
        return True
    fingerprint = simhash64(response)
    seen: set[int] = set()
    for band in range(4):
        bucket = (band, (fingerprint >> (band * 16)) & 0xFFFF)
        for position, other in index._bands.get(bucket, []):
            if position in seen:
                continue
            seen.add(position)
            if hamming_distance(fingerprint, other) <= index.threshold:
                return True
    return False


def audit(splits_dir: Path) -> dict:
    splits = {}
    inputs = {}
    all_records = []
    for name in ("train", "validation", "test"):
        path = splits_dir / f"{name}.jsonl"
        if not path.is_file():
            raise ValueError(f"missing split {name}")
        records = load_records(path)
        if any(record.split != name for record in records):
            raise ValueError(f"split label mismatch: {name}")
        if any(not record.response for record in records):
            raise ValueError(f"response-level audit requires completion responses: {name}")
        splits[name] = records
        all_records.extend(records)
        inputs[name] = {"sha256": sha256_file(path), "records": len(records)}
    if len({record.id for record in all_records}) != len(all_records):
        raise ValueError("duplicate record IDs")

    exact_seen: set[str] = set()
    exact_duplicates = 0
    split_counts = Counter()
    simhash = Deduplicator(threshold=3)
    for name in ("test", "validation", "train"):
        for record in splits[name]:
            key = _key(record.response or "")
            duplicate = key in exact_seen
            split_counts[f"{name}_exact_duplicate_records"] += duplicate
            exact_duplicates += duplicate
            exact_seen.add(key)
            simhash.is_duplicate(record.response or "")

    prior_exact: set[str] = set()
    cross_split_exact = Counter()
    cross_split_simhash = Counter()
    higher = Deduplicator(threshold=3)
    for name in _PRIORITY:
        keys = [_key(record.response or "") for record in splits[name]]
        cross_split_exact[name] = sum(key in prior_exact for key in keys)
        prior_exact.update(keys)
        if name != "train":
            for record in splits[name]:
                higher.is_duplicate(record.response or "")
            next_name = _PRIORITY[_PRIORITY.index(name) + 1]
            cross_split_simhash[next_name] = sum(
                _matches_index(higher, record.response or "") for record in splits[next_name]
            )

    return {
        "inputs": inputs,
        "split_counts": {name: len(rows) for name, rows in splits.items()},
        "response_exact_duplicate_records": exact_duplicates,
        "response_exact_duplicates_by_split": dict(sorted(split_counts.items())),
        "response_simhash": simhash.stats,
        "cross_split_exact_response_matches": dict(sorted(cross_split_exact.items())),
        "cross_split_simhash_response_matches": dict(sorted(cross_split_simhash.items())),
        "limitations": "Exact response normalization folds case, Unicode and whitespace. SimHash is an approximate lexical signal. Repeated answers may be useful for different prompts; counts are not adjudications and no text or IDs are exported.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit("report already exists")
    report = audit(args.splits_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"counted repeated responses in {sum(report['split_counts'].values())} records")


if __name__ == "__main__":
    main()
