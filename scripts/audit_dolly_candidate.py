#!/usr/bin/env python
"""Audit pinned Dolly instruction data in memory; emit aggregate counts only.

This does not normalize, export, approve, or create training records. Benchmark
files are used solely as held-out screening material.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from cyberlite.data.cleaning import find_secrets
from cyberlite.data.contamination import build_benchmark_index, check_contamination_v2
from cyberlite.data.identifier_screen import screen_cve_identifiers
from cyberlite.data.quality import _EMAIL_RE, assess_record
from cyberlite.data.schema import Record, sha256_file

_CATEGORIES = {
    "closed_qa",
    "classification",
    "open_qa",
    "information_extraction",
    "brainstorming",
    "general_qa",
    "summarization",
    "creative_writing",
}


def audit(source: Path, expected: str, eval_files: list[Path]) -> dict:
    if not expected or sha256_file(source) != expected:
        raise ValueError("source SHA-256 missing or mismatched")
    if not eval_files:
        raise ValueError("evaluation files are required")
    index = build_benchmark_index(eval_files, n=13)
    categories: Counter[str] = Counter()
    rejection_reasons: Counter[str] = Counter()
    counts: Counter[str] = Counter()
    seen: set[str] = set()
    seen_responses: set[str] = set()
    records = []
    with source.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if len(line) > 1_000_000:
                raise ValueError("oversized input line")
            obj = json.loads(line)
            if not isinstance(obj, dict) or any(
                not isinstance(obj.get(field), str)
                for field in ("instruction", "context", "response", "category")
            ):
                raise ValueError(f"invalid schema at line {number}")
            instruction, context, response = (
                obj[k] for k in ("instruction", "context", "response")
            )
            if not instruction.strip() or not response.strip():
                raise ValueError(f"empty instruction or response at line {number}")
            category = obj["category"] if obj["category"] in _CATEGORIES else "other"
            categories[category] += 1
            prompt = instruction + (f"\n\nContext:\n{context}" if context.strip() else "")
            record = Record(
                id=f"candidate-{number}",
                source="dolly_candidate",
                license="CC-BY-SA-3.0",
                prompt=prompt,
                response=response,
            )
            records.append(record)
            counts["records"] += 1
            counts["context_present"] += bool(context.strip())
            counts["email_like_records"] += bool(_EMAIL_RE.search(record.text_for_dedup()))
            counts["secret_pattern_records"] += bool(find_secrets(record.text_for_dedup()))
            assessment = assess_record(record)
            counts["quality_screen_accepted"] += assessment.accepted
            rejection_reasons.update(assessment.rejection_reasons)
            fingerprint = hashlib.sha256(
                " ".join(record.text_for_dedup().lower().split()).encode()
            ).hexdigest()
            counts["exact_text_duplicate_records"] += fingerprint in seen
            seen.add(fingerprint)
            response_key = hashlib.sha256(
                " ".join(response.casefold().split()).encode()
            ).hexdigest()
            counts["exact_response_duplicate_records"] += response_key in seen_responses
            seen_responses.add(response_key)
    if not records:
        raise ValueError("empty source")
    after_ids, id_matches, id_removed = screen_cve_identifiers(
        records, [str(p) for p in eval_files]
    )
    retained, findings, _ = check_contamination_v2(
        after_ids, index, threshold=0.2, group_quarantine=True
    )
    return {
        "source_sha256": expected,
        "benchmark_files": {p.name: sha256_file(p) for p in eval_files},
        "counts": dict(sorted(counts.items())),
        "categories": dict(sorted(categories.items())),
        "quality_rejection_reasons": dict(sorted(rejection_reasons.items())),
        "benchmark_screen": {
            "cve_matches": id_matches,
            "cve_groups_removed": id_removed,
            "lexical_findings": len(findings),
            "lexical_groups_removed": len(after_ids) - len(retained),
        },
        "limitations": "Count-only candidate assessment, not a corpus build or approval. Heuristics have false positives and miss PII, secrets, injection and semantic overlap. Wikipedia attribution, share-alike, privacy, technical review and unavailable benchmarks remain unresolved.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--eval-dir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit("report already exists")
    report = audit(args.source, args.sha256, sorted(args.eval_dir.glob("*.jsonl")))
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"assessed {report['counts']['records']} candidate records; none exported")


if __name__ == "__main__":
    main()
