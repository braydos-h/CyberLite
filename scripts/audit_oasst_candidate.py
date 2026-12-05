#!/usr/bin/env python
"""Count metadata and train/validation overlap in the quarantined OASST1 candidate.

Requires pyarrow. Does not print or export message text, user IDs or benchmark
items, and does not produce training records. Upstream label values are crowd
signals, not determinations of truth or safety.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from cyberlite.data.schema import sha256_file

TRAIN_HASH = "bbfadf5ed1278ba2208c837fdcad865adf65f5df55d80abadab2745db13fcb5e"
VALIDATION_HASH = "24002597bb13a7edd42d92f773762f25e285f72c31a70449393d0ded1dc7b416"


def audit(train_path: Path, validation_path: Path) -> dict:
    import pyarrow.parquet as pq

    if sha256_file(train_path) != TRAIN_HASH or sha256_file(validation_path) != VALIDATION_HASH:
        raise ValueError("input hash does not match pinned upstream split")
    columns = [
        "message_id",
        "parent_id",
        "message_tree_id",
        "text",
        "role",
        "lang",
        "review_result",
        "deleted",
        "synthetic",
        "labels",
    ]
    train = pq.read_table(train_path, columns=columns).to_pylist()
    validation = pq.read_table(validation_path, columns=columns).to_pylist()
    ids = {row["message_id"] for row in train if row["message_id"]}
    result = {
        "train_sha256": TRAIN_HASH,
        "validation_sha256": VALIDATION_HASH,
        "train_messages": len(train),
        "validation_messages": len(validation),
        "train_trees": len({row["message_tree_id"] for row in train if row["message_tree_id"]}),
        "train_duplicate_ids": len(train) - len(ids),
        "train_missing_parents": sum(
            bool(row["parent_id"]) and row["parent_id"] not in ids for row in train
        ),
        "train_role_counts": dict(sorted(Counter(str(row["role"]) for row in train).items())),
        "train_english_messages": sum(row["lang"] == "en" for row in train),
        "train_deleted_messages": sum(row["deleted"] is True for row in train),
        "train_review_false": sum(row["review_result"] is False for row in train),
        "train_review_unknown": sum(row["review_result"] is None for row in train),
        "train_synthetic_messages": sum(row["synthetic"] is True for row in train),
    }
    for key in ("message_id", "message_tree_id"):
        left = {row[key] for row in train if row[key]}
        right = {row[key] for row in validation if row[key]}
        result[f"cross_split_{key}_overlap"] = len(left & right)

    def text_hash(row: dict) -> str | None:
        value = row["text"]
        if not isinstance(value, str) or not value.strip():
            return None
        return hashlib.sha256(" ".join(value.lower().split()).encode()).hexdigest()

    result["cross_split_normalized_text_overlap"] = len(
        {text_hash(row) for row in train if text_hash(row)}
        & {text_hash(row) for row in validation if text_hash(row)}
    )
    label_counts: dict[str, dict[str, int]] = {}
    for label in (
        "pii",
        "not_appropriate",
        "hate_speech",
        "sexual_content",
        "violence",
        "toxicity",
    ):
        assessed = positive = 0
        for row in train:
            labels = row["labels"] or {}
            for name, value, count in zip(
                labels.get("name") or [],
                labels.get("value") or [],
                labels.get("count") or [],
                strict=True,
            ):
                if name == label and count and value is not None:
                    assessed += 1
                    positive += value > 0
        label_counts[label] = {"assessed": assessed, "value_above_zero": positive}
    result["upstream_label_counts"] = label_counts

    def has_zero_selected_labels(row: dict) -> bool:
        values = row["labels"] or {}
        assessed = {
            name: (value, count)
            for name, value, count in zip(
                values.get("name") or [],
                values.get("value") or [],
                values.get("count") or [],
                strict=True,
            )
        }
        return all(
            name in assessed and assessed[name][1] and assessed[name][0] == 0
            for name in ("pii", "not_appropriate", "hate_speech", "sexual_content")
        )

    by_id = {row["message_id"]: row for row in train if row["message_id"]}
    pairs: Counter[str] = Counter()
    for child in train:
        if child["role"] != "assistant":
            continue
        pairs["assistant_messages"] += 1
        parent = by_id.get(child["parent_id"])
        if not parent or parent["role"] != "prompter":
            continue
        pairs["parent_child_pairs"] += 1
        if child["lang"] != "en" or parent["lang"] != "en":
            continue
        pairs["english_pairs"] += 1
        if any(
            row["deleted"] is not False or row["review_result"] is not True
            for row in (parent, child)
        ):
            continue
        pairs["both_reviewed_positive_and_not_deleted"] += 1
        if all(has_zero_selected_labels(row) for row in (parent, child)):
            pairs["both_zero_selected_labels"] += 1
    result["preliminary_pair_counts"] = dict(sorted(pairs.items()))
    result["limitations"] = (
        "Metadata only; a positive crowd label is not an adjudicated finding and an absent "
        "label is not clearance. Normalized exact text overlap does not detect paraphrases. "
        "Privacy, safety, source rights, source quality, and external benchmark contamination "
        "remain unreviewed. No message is approved or exported for training."
    )
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", required=True, type=Path)
    parser.add_argument("--validation", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.out.exists():
        raise SystemExit("report already exists")
    report = audit(args.train, args.validation)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"audited {report['train_messages']} train and {report['validation_messages']} validation messages"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
