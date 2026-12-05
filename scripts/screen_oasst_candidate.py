#!/usr/bin/env python
"""Screen quarantined OASST1 candidate pairs in memory; export counts only.

This is an exploratory diagnostic, not a dataset builder or a review. Upstream
validation and local benchmarks are used only as held-out screening material.
It never exports messages, user IDs, benchmark IDs, or accepted examples.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from cyberlite.data.cleaning import Deduplicator
from cyberlite.data.contamination import build_benchmark_index, check_contamination_v2
from cyberlite.data.identifier_screen import screen_cve_identifiers
from cyberlite.data.quality import _EMAIL_RE, assess_record
from cyberlite.data.schema import Record, sha256_file
from scripts.audit_oasst_candidate import TRAIN_HASH, VALIDATION_HASH


def normhash(value: str) -> str:
    return hashlib.sha256(" ".join(value.lower().split()).encode()).hexdigest()


def zero_labels(row: dict) -> bool:
    labels = row.get("labels") or {}
    found = dict(
        zip(
            labels.get("name") or [],
            zip(labels.get("value") or [], labels.get("count") or [], strict=True),
            strict=True,
        )
    )
    return all(
        name in found and found[name][1] and found[name][0] == 0
        for name in ("pii", "not_appropriate", "hate_speech", "sexual_content")
    )


def response_duplicate_counts(records: list[Record]) -> dict[str, int]:
    """Count repeated responses independently of their prompts; do not remove them."""
    detector = Deduplicator(threshold=3)
    for record in records:
        detector.is_duplicate(record.response or "")
    return detector.stats


def main(argv: list[str] | None = None) -> int:
    import pyarrow.parquet as pq

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, required=True)
    parser.add_argument("--validation", type=Path, required=True)
    parser.add_argument("--eval-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.out.exists():
        raise SystemExit("report already exists")
    if sha256_file(args.train) != TRAIN_HASH or sha256_file(args.validation) != VALIDATION_HASH:
        raise SystemExit("input hash mismatch")
    eval_files = sorted(args.eval_dir.glob("*.jsonl"))
    if not eval_files:
        raise SystemExit("no local benchmark files")
    columns = [
        "message_id",
        "parent_id",
        "message_tree_id",
        "text",
        "role",
        "lang",
        "review_result",
        "deleted",
        "labels",
    ]
    train = pq.read_table(args.train, columns=columns).to_pylist()
    validation = pq.read_table(args.validation, columns=["text"]).to_pylist()
    heldout = {
        normhash(row["text"])
        for row in validation
        if isinstance(row["text"], str) and row["text"].strip()
    }
    by_id = {row["message_id"]: row for row in train if row["message_id"]}
    candidates: list[Record] = []
    counts: Counter[str] = Counter()
    for child in train:
        if child["role"] != "assistant":
            continue
        parent = by_id.get(child["parent_id"])
        if (
            not parent
            or parent["role"] != "prompter"
            or child["lang"] != "en"
            or parent["lang"] != "en"
        ):
            continue
        if any(
            row["deleted"] is not False or row["review_result"] is not True or not zero_labels(row)
            for row in (parent, child)
        ):
            continue
        if not all(isinstance(row["text"], str) and row["text"].strip() for row in (parent, child)):
            counts["empty_text"] += 1
            continue
        candidates.append(
            Record(
                id=child["message_id"],
                source="oasst1-quarantine",
                license="Apache-2.0",
                prompt=parent["text"],
                response=child["text"],
                metadata={"group": str(child["message_tree_id"])},
            )
        )
    counts["metadata_candidates"] = len(candidates)
    # A held-out message appearing anywhere in a candidate removes its whole tree.
    affected = {
        str(row["message_tree_id"])
        for row in train
        if isinstance(row["text"], str) and row["text"].strip() and normhash(row["text"]) in heldout
    }
    retained = [r for r in candidates if r.metadata["group"] not in affected]
    counts["removed_upstream_validation_tree"] = len(candidates) - len(retained)
    vetted = []
    for record in retained:
        if _EMAIL_RE.search(record.text_for_dedup()):
            counts["removed_email_pattern"] += 1
        else:
            assessment = assess_record(record)
            if assessment.metrics.get("secret_findings", 0):
                counts["removed_secret_pattern"] += 1
            elif "prompt_injection_suspected" in assessment.rejection_reasons:
                counts["removed_prompt_override_signature"] += 1
            elif not assessment.accepted:
                counts["removed_quality_privacy_or_secret"] += 1
            else:
                vetted.append(record)
    after_cve, direct, removed = screen_cve_identifiers(vetted, [str(path) for path in eval_files])
    counts["removed_local_benchmark_cve_groups"] = removed
    counts["local_benchmark_cve_direct_matches"] = direct
    index = build_benchmark_index(eval_files, n=13)
    after_lexical, findings, _ = check_contamination_v2(
        after_cve, index, threshold=0.2, group_quarantine=True
    )
    counts["removed_local_benchmark_lexical_groups"] = len(after_cve) - len(after_lexical)
    counts["local_benchmark_lexical_findings"] = len(findings)
    dedup = Deduplicator(threshold=3)
    survivors = []
    for record in after_lexical:
        duplicate, _ = dedup.is_duplicate(record.text_for_dedup())
        if not duplicate:
            survivors.append(record)
    counts["remaining_after_heuristics"] = dedup.kept
    counts["removed_exact_duplicates"] = dedup.exact_duplicates
    counts["removed_simhash_near_duplicates"] = dedup.near_duplicates
    report = {
        "train_sha256": TRAIN_HASH,
        "validation_sha256": VALIDATION_HASH,
        "benchmark_sha256": {p.name: sha256_file(p) for p in eval_files},
        "counts": dict(sorted(counts.items())),
        "response_level_duplicate_diagnostic": response_duplicate_counts(survivors),
        "limitations": "Heuristics only: no names, medical or contextual privacy guarantees, semantic contamination, harmful content, technical accuracy, rights or human review. Local benchmark checks cover surviving pairs only, not all messages in each tree. Missing benchmarks remain unchecked. Zero-label values are not clearance. Response-level matches are not adjudicated or removed. No records are exported or approved.",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"screened {len(candidates)} metadata candidates; report: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
