#!/usr/bin/env python
"""Create a new split-preserving view after a bounded MinHash leakage screen.

The source split files must match a frozen parent manifest. The output is a new
unreviewed derivative; it does not inherit the parent's training approval,
benchmark screen, license or human-review conclusions.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from cyberlite.data.schema import load_records, sha256_file, write_jsonl
from cyberlite.data.semantic import quarantine_cross_split_near


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--threshold", type=float, default=0.8)
    parser.add_argument("--max-pairs", type=int, default=2_000_000)
    args = parser.parse_args(argv)
    if not 0 < args.threshold <= 1 or args.max_pairs < 1:
        raise SystemExit("threshold must be in (0, 1] and max-pairs positive")
    source = Path(args.splits_dir).resolve()
    out = Path(args.out_dir).resolve()
    if source == out or source in out.parents or out in source.parents:
        raise SystemExit("input and output directories must not overlap")
    if out.exists() and any(out.iterdir()):
        raise SystemExit("output directory must be empty")
    manifest_path = Path(args.manifest)
    parent = json.loads(manifest_path.read_text(encoding="utf-8"))
    splits = {}
    for name in ("train", "validation", "test"):
        path = source / f"{name}.jsonl"
        expected = parent.get("files", {}).get(name, {}).get("sha256")
        if not path.is_file() or not expected or sha256_file(path) != expected:
            raise SystemExit(f"parent split missing or hash mismatch: {name}")
        splits[name] = load_records(path)
    if not any(splits.values()):
        raise SystemExit("dataset contains no records")
    try:
        kept, screening = quarantine_cross_split_near(
            splits, threshold=args.threshold, max_pairs=args.max_pairs
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, records in kept.items():
        path = out / f"{name}.jsonl"
        write_jsonl(records, path)
        files[name] = {
            "path": str(Path(args.out_dir) / f"{name}.jsonl"),
            "records": len(records),
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
    kept_ids = {r.id for rows in kept.values() for r in rows}
    quarantined = [r for rows in splits.values() for r in rows if r.id not in kept_ids]
    quarantine_path = out / "quarantine.jsonl"
    with quarantine_path.open("w", encoding="utf-8") as handle:
        for record in quarantined:
            handle.write(
                json.dumps(
                    {"reason": "cross_split_minhash", "record": record.to_dict()}, sort_keys=True
                )
                + "\n"
            )
    files["quarantine"] = {
        "path": str(Path(args.out_dir) / "quarantine.jsonl"),
        "records": len(quarantined),
        "bytes": quarantine_path.stat().st_size,
        "sha256": sha256_file(quarantine_path),
    }
    fingerprint = hashlib.sha256(
        json.dumps(
            {
                "parent": sha256_file(manifest_path),
                "files": {name: item["sha256"] for name, item in files.items()},
                "threshold": args.threshold,
                "max_pairs": args.max_pairs,
                "screen_method": screening["method"],
            },
            sort_keys=True,
        ).encode()
    ).hexdigest()
    records = [r for name in ("train", "validation", "test") for r in kept[name]]
    report = {
        "dataset_name": f"{parent.get('dataset_name', 'dataset')}-minhash-isolated",
        "dataset_version": f"minhash-isolated-{fingerprint[:16]}",
        "parent_manifest_sha256": sha256_file(manifest_path),
        "parent_dataset_version": parent.get("dataset_version"),
        "split_counts": {name: len(items) for name, items in kept.items()},
        "files": files,
        "source_counts": dict(sorted(Counter(r.source for r in records).items())),
        "license_counts": dict(sorted(Counter(r.license for r in records).items())),
        "cross_split_minhash": screening,
        "manual_review": {"completed": False},
        "limitations": "New derivative; MinHash is approximate. Rerun all benchmark, license, privacy and technical review gates. No training readiness is implied.",
    }
    (out / "manifest.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(
        f"screened {sum(map(len, splits.values()))} records; removed {sum(screening['removed_by_split'].values())} records"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
