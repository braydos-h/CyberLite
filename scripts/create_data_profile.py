#!/usr/bin/env python
"""Create an immutable, deterministic subset of a frozen training split.

The validation and test splits are copied byte-for-byte. This does not balance,
review, or certify data for training; all research gates still apply.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

from cyberlite.data.schema import load_records, sha256_file, write_jsonl

PROFILE_SIZES = {
    "smoke": 256,
    "development": 1000,
    "lightweight": 10000,
    "standard": 25000,
    "production": 100000,
    "extended": 250000,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--profile", required=True, choices=tuple(PROFILE_SIZES))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    source = Path(args.splits_dir).resolve()
    out = Path(args.out_dir).resolve()
    if source == out or source in out.parents or out in source.parents:
        raise SystemExit("input and output directories must not overlap")
    if out.exists() and any(out.iterdir()):
        raise SystemExit("output directory must be empty")
    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    splits = {}
    seen: set[str] = set()
    for name in ("train", "validation", "test"):
        path = source / f"{name}.jsonl"
        expected = manifest.get("files", {}).get(name, {}).get("sha256")
        if not path.is_file() or not expected or sha256_file(path) != expected:
            raise SystemExit(f"missing split or manifest hash mismatch: {name}")
        splits[name] = load_records(path)
        for record in splits[name]:
            if record.split != name or record.id in seen:
                raise SystemExit("duplicate ID or split label mismatch")
            seen.add(record.id)
    target = PROFILE_SIZES[args.profile]
    if len(splits["train"]) < target:
        raise SystemExit(
            f"profile requires {target} train records; available: {len(splits['train'])}"
        )

    def rank(record):
        return hashlib.sha256(
            f"{args.seed}\0{record.id}\0{record.content_hash()}".encode()
        ).digest()

    selected = sorted(splits["train"], key=rank)[:target]
    out.mkdir(parents=True, exist_ok=True)
    write_jsonl(selected, out / "train.jsonl")
    for name in ("validation", "test"):
        shutil.copyfile(source / f"{name}.jsonl", out / f"{name}.jsonl")
    files = {}
    for name in ("train", "validation", "test"):
        path = out / f"{name}.jsonl"
        files[name] = {
            "path": str(Path(args.out_dir) / f"{name}.jsonl"),
            "sha256": sha256_file(path),
            "records": target if name == "train" else len(splits[name]),
        }
    version = (
        "profile-"
        + hashlib.sha256(
            json.dumps(
                {
                    "parent": sha256_file(manifest_path),
                    "files": {n: v["sha256"] for n, v in files.items()},
                    "seed": args.seed,
                    "profile": args.profile,
                },
                sort_keys=True,
            ).encode()
        ).hexdigest()[:16]
    )
    report = {
        "dataset_name": f"cyberlite-{args.profile}-profile",
        "dataset_version": version,
        "parent_manifest_sha256": sha256_file(manifest_path),
        "profile": args.profile,
        "seed": args.seed,
        "selection": "sha256(seed, record id, content hash)",
        "split_counts": {name: info["records"] for name, info in files.items()},
        "files": files,
        "manual_review": {"completed": False},
        "note": "Subset only; no new contamination, license, quality or human review is implied. Run all readiness gates.",
    }
    (out / "manifest.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"created {args.profile} profile: {target} train records, version {version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
