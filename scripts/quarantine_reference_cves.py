#!/usr/bin/env python
"""Create a derivative excluding groups with CVE IDs in a reference corpus.

This count-oriented isolation step preserves all reference records and does not
certify license, privacy, technical quality, or semantic independence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from cyberlite.data.identifier_screen import _identifiers
from cyberlite.data.schema import load_records, sha256_file, write_jsonl


def _load_checked(directory: Path, manifest: Path) -> tuple[dict, dict]:
    parent = json.loads(manifest.read_text(encoding="utf-8"))
    splits = {}
    for name in ("train", "validation", "test"):
        path = directory / f"{name}.jsonl"
        expected = parent.get("files", {}).get(name, {}).get("sha256")
        if not path.is_file() or not expected or sha256_file(path) != expected:
            raise ValueError(f"missing or mismatched {name} split")
        records = load_records(path)
        if any(record.split != name for record in records):
            raise ValueError(f"incorrect split label in {name}")
        splits[name] = records
    return parent, splits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits-dir", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--reference-dir", required=True, type=Path)
    parser.add_argument("--reference-manifest", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    source, reference, out = (
        p.resolve() for p in (args.splits_dir, args.reference_dir, args.out_dir)
    )
    if any(
        a == b or a in b.parents or b in a.parents for a, b in ((source, out), (reference, out))
    ):
        raise SystemExit("input and output directories must not overlap")
    if source == reference:
        raise SystemExit("candidate and reference directories must differ")
    if out.exists() and any(out.iterdir()):
        raise SystemExit("output directory must be empty")
    try:
        parent, splits = _load_checked(source, args.manifest)
        _, reference_splits = _load_checked(reference, args.reference_manifest)
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from exc
    reference_ids: set[str] = set()
    for records in reference_splits.values():
        for record in records:
            reference_ids.update(_identifiers(record.to_dict()))
    all_records = [record for rows in splits.values() for record in rows]
    if not all_records or not reference_ids:
        raise SystemExit("candidate records and reference CVE identifiers must be non-empty")
    if len({r.id for r in all_records}) != len(all_records):
        raise SystemExit("duplicate candidate record IDs")
    group = lambda record: str(record.metadata.get("group") or record.id)  # noqa: E731
    matched = [r for r in all_records if _identifiers(r.to_dict()) & reference_ids]
    excluded = {group(r) for r in matched}
    kept = {name: [r for r in rows if group(r) not in excluded] for name, rows in splits.items()}
    quarantined = [r for r in all_records if group(r) in excluded]
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, records in kept.items():
        path = out / f"{name}.jsonl"
        write_jsonl(records, path)
        files[name] = {
            "path": str(args.out_dir / path.name),
            "records": len(records),
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
    path = out / "quarantine.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for record in quarantined:
            handle.write(
                json.dumps({"reason": "reference_cve", "record": record.to_dict()}, sort_keys=True)
                + "\n"
            )
    files["quarantine"] = {
        "path": str(args.out_dir / path.name),
        "records": len(quarantined),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
    }
    fingerprint = hashlib.sha256(
        json.dumps(
            {
                "parent": sha256_file(args.manifest),
                "reference": sha256_file(args.reference_manifest),
                "files": {name: item["sha256"] for name, item in files.items()},
                "method": "reference-cve-group-v1",
            },
            sort_keys=True,
        ).encode()
    ).hexdigest()
    report = {
        "dataset_name": f"{parent.get('dataset_name', 'dataset')}-reference-cve-isolated",
        "dataset_version": f"reference-cve-isolated-{fingerprint[:16]}",
        "parent_manifest_sha256": sha256_file(args.manifest),
        "reference_manifest_sha256": sha256_file(args.reference_manifest),
        "parent_dataset_version": parent.get("dataset_version"),
        "split_counts": {name: len(records) for name, records in kept.items()},
        "files": files,
        "reference_cve_screen": {
            "direct_matches": len(matched),
            "quarantined_records": len(quarantined),
        },
        "manual_review": {"completed": False},
        "limitations": "Exact CVE IDs only; no semantic, license, privacy, benchmark or technical review implied. Reference records remain unchanged.",
    }
    (out / "manifest.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"quarantined {len(quarantined)} records in {len(excluded)} groups")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
