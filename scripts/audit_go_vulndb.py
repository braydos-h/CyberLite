#!/usr/bin/env python
"""Count-only assessment of a pinned Go vulnerability database archive.

This diagnostic never extracts archives or exports source or benchmark records.
It is not a normalization, license approval, or training preparation pipeline.
"""

from __future__ import annotations

import argparse
import json
import re
import tarfile
from collections import Counter
from pathlib import Path

from cyberlite.data.identifier_screen import _identifiers
from cyberlite.data.schema import load_records, sha256_file

_ENTRY = re.compile(r"^[^/]+/data/osv/GO-\d{4}-\d+\.json$")
_EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")


def _heldout_ids(paths: list[Path]) -> set[str]:
    result: set[str] = set()
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                result.update(_identifiers(json.loads(line)))
    return result


def audit(archive: Path, expected_sha256: str, eval_files: list[Path], cisa: Path) -> dict:
    if not expected_sha256 or sha256_file(archive) != expected_sha256:
        raise ValueError("archive SHA-256 missing or does not match")
    if not eval_files:
        raise ValueError("at least one local benchmark file is required")
    heldout = _heldout_ids(eval_files)
    cisa_ids: set[str] = set()
    cisa_files = []
    for split in ("train", "validation", "test"):
        path = cisa / f"{split}.jsonl"
        if not path.is_file():
            raise ValueError(f"missing comparison split: {path}")
        cisa_files.append({"path": str(path), "sha256": sha256_file(path)})
        for record in load_records(path):
            cisa_ids.update(_identifiers(record.to_dict()))
    counts: Counter[str] = Counter()
    seen: set[str] = set()
    with tarfile.open(archive, "r:gz") as handle:
        for member in handle:
            if not _ENTRY.fullmatch(member.name):
                continue
            if not member.isfile() or member.name in seen or member.size > 1_000_000:
                raise ValueError("invalid, duplicate, or oversized source entry")
            seen.add(member.name)
            if len(seen) > 50_000:
                raise ValueError("source entry limit exceeded")
            data = handle.extractfile(member)
            if data is None:
                raise ValueError("source entry could not be read")
            obj = json.load(data)
            if not isinstance(obj, dict):
                raise ValueError("source entry is not a JSON object")
            ids = _identifiers(obj)
            affected = obj.get("affected", [])
            if not isinstance(affected, list) or any(not isinstance(a, dict) for a in affected):
                raise ValueError("invalid affected array")
            ranges = [r for package in affected for r in package.get("ranges", [])]
            events = [event for item in ranges for event in item.get("events", [])]
            if any(not isinstance(event, dict) for event in events):
                raise ValueError("invalid range event")
            counts["entries"] += 1
            counts["uncompressed_bytes"] += member.size
            counts["missing_summary"] += not bool(obj.get("summary"))
            counts["missing_details"] += not bool(obj.get("details"))
            counts["withdrawn"] += bool(obj.get("withdrawn"))
            counts["credits_present"] += bool(obj.get("credits"))
            counts["email_like"] += bool(_EMAIL.search(json.dumps(obj, ensure_ascii=False)))
            counts["has_cve_identifier"] += bool(ids)
            counts["benchmark_cve_overlap"] += bool(ids & heldout)
            counts["cisa_cve_overlap"] += bool(ids & cisa_ids)
            counts["multiple_affected_packages"] += len(affected) > 1
            counts["has_fixed_event"] += any("fixed" in event for event in events)
            counts["has_last_affected_event"] += any("last_affected" in event for event in events)
            counts["has_limit_event"] += any("limit" in event for event in events)
            counts["no_range_events"] += not bool(events)
            counts["no_references"] += not bool(obj.get("references"))
    if not seen:
        raise ValueError("archive has no matching source entries")
    return {
        "archive_sha256": expected_sha256,
        "benchmark_files": [{"path": str(p), "sha256": sha256_file(p)} for p in eval_files],
        "cisa_files": cisa_files,
        "counts": dict(sorted(counts.items())),
        "limitations": "Candidate records only; no ingestion or approval. CVE exact matching and email patterns miss semantic overlap and other PII. Benchmark availability is incomplete. Fields can contain third-party material.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--eval-dir", required=True, type=Path)
    parser.add_argument("--cisa-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = audit(args.archive, args.sha256, sorted(args.eval_dir.glob("*.jsonl")), args.cisa_dir)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"counted {report['counts']['entries']} candidate entries; none exported")


if __name__ == "__main__":
    main()
