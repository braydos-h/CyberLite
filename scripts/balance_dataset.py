#!/usr/bin/env python
"""Write a mixture-capped training view of a built corpus.

The full accepted corpus remains the archive. This script selects a balanced
subset under the family/domain caps and 30/40/25/5 difficulty targets in
``configs/synthesis/mix.yaml`` so a training run does not overfit the dominant
source. Splits are preserved; no group moves between splits.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from cyberlite.data.build_synthesis import _load_mix_policy, _quota_sample
from cyberlite.data.schema import load_records, sha256_file, write_jsonl


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", default="data/processed/synthesis-production")
    parser.add_argument("--out-dir", default="data/processed/synthesis-production-balanced")
    parser.add_argument("--config", default="configs/synthesis/mix.yaml")
    parser.add_argument("--source-manifest", help="Optional manifest of the input dataset")
    parser.add_argument("--target", type=int, default=14000)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    if args.target <= 0:
        raise SystemExit("--target must be positive")
    source_dir = Path(args.splits_dir).resolve()
    output_dir = Path(args.out_dir).resolve()
    if (
        source_dir == output_dir
        or source_dir in output_dir.parents
        or output_dir in source_dir.parents
    ):
        raise SystemExit("input and output directories must not overlap")
    records = []
    for name in ("train", "validation", "test"):
        path = Path(args.splits_dir) / f"{name}.jsonl"
        if not path.is_file():
            raise SystemExit(f"required input split is missing: {path}")
        split_records = load_records(path)
        if any(record.split != name for record in split_records):
            raise SystemExit(f"split field does not match input file: {path}")
        records.extend(split_records)
    if not records:
        raise SystemExit(f"no records in {args.splits_dir}")
    source_manifest_path = (
        Path(args.source_manifest)
        if args.source_manifest
        else Path(args.splits_dir) / "manifest.json"
    )
    if args.source_manifest and not source_manifest_path.is_file():
        raise SystemExit(f"source manifest not found: {source_manifest_path}")
    source_manifest = (
        json.loads(source_manifest_path.read_text()) if source_manifest_path.is_file() else {}
    )
    if source_manifest:
        for name in ("train", "validation", "test"):
            expected = source_manifest.get("files", {}).get(name, {}).get("sha256")
            if not expected or expected != sha256_file(Path(args.splits_dir) / f"{name}.jsonl"):
                raise SystemExit(f"source manifest hash mismatch or missing for {name}")
    policy = _load_mix_policy(Path(args.config))
    selected, stats = _quota_sample(
        records, min(args.target, len(records)), policy, strict_mix=True
    )
    by_split = {"train": [], "validation": [], "test": []}
    for record in selected:
        by_split[record.split].append(record)
    out = Path(args.out_dir)
    if out.exists() and any(out.iterdir()) and not args.force:
        raise SystemExit(f"{out} is not empty; pass --force")
    if out.exists() and args.force:
        expected_outputs = {
            "train.jsonl",
            "validation.jsonl",
            "test.jsonl",
            "manifest.json",
            "balanced_manifest.json",
        }
        unexpected = sorted(
            path.name for path in out.iterdir() if path.name not in expected_outputs
        )
        if unexpected:
            raise SystemExit(
                f"{out} contains unexpected files; use a clean output directory: {unexpected}"
            )
        if any(path.is_symlink() or not path.is_file() for path in out.iterdir()):
            raise SystemExit(f"{out} contains non-regular output files")
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, items in by_split.items():
        path = out / f"{name}.jsonl"
        write_jsonl(items, path)
        files[name] = {
            "path": str(path),
            "records": len(items),
            "sha256": sha256_file(path),
            "bytes": path.stat().st_size,
        }
    from collections import Counter

    def dist(key):
        counts = Counter()
        for record in selected:
            metadata = record.metadata or {}
            if key == "source":
                value = record.source
            elif key == "license":
                value = record.license
            elif key == "kind":
                value = record.kind
            else:
                value = str(metadata.get(key) or record.task)
            counts[value] += 1
        return dict(sorted(counts.items()))

    version_hash = hashlib.sha256()
    for record in sorted(selected, key=lambda item: item.id):
        version_hash.update(record.id.encode())
        version_hash.update(b"\x00")
        version_hash.update(record.content_hash().encode())
        version_hash.update(b"\x00")
        version_hash.update(record.split.encode())
        version_hash.update(b"\x00")
    dataset_version = f"{source_manifest.get('dataset_version', 'cyberlite-syn')}-balanced-{version_hash.hexdigest()[:8]}"
    full_manifest = {}
    full_manifest.update(
        {
            "dataset_name": "cyberlite-synthesis-production-balanced",
            "dataset_version": dataset_version,
            "accepted_records": len(selected),
            "rejected_records": 0,
            "deferred_records": stats.get("deferred", 0),
            "split_counts": {name: len(items) for name, items in by_split.items()},
            "files": files,
            "balanced_view": True,
            "balanced_target": args.target,
            "balanced_selection": stats,
            "distributions": {
                "source": dist("source"),
                "license": dist("license"),
                "domain": dist("domain"),
                "task_family": dist("task_family"),
                "task": dist("task"),
                "difficulty": dist("difficulty"),
                "kind": dist("kind"),
                "origin": dist("origin"),
                "review_status": dist("review_status"),
            },
        }
    )
    (out / "manifest.json").write_text(
        json.dumps(full_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    manifest = {
        "source_splits": args.splits_dir,
        "dataset_version": dataset_version,
        "target": args.target,
        "selected": len(selected),
        "selection": stats,
        "splits": {name: len(items) for name, items in by_split.items()},
        "files": files,
        "policy": args.config,
        "note": "Mixture-capped training view; the full accepted corpus is the archive.",
    }
    (out / "balanced_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"selected {len(selected)} of {len(records)} records; splits {manifest['splits']}")
    print(f"manifest: {out / 'balanced_manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
