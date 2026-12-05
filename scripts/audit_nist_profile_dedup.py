#!/usr/bin/env python3
"""Audit NIST profile near-duplicate decisions without exporting record text."""

from __future__ import annotations

import argparse
import json
import re
import sys
from itertools import combinations
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.data.cleaning import Deduplicator, hamming_distance, simhash64  # noqa: E402
from cyberlite.data.config import DatasetConfig  # noqa: E402
from cyberlite.data.schema import Record, sha256_file  # noqa: E402

_WORD = re.compile(r"[a-z0-9]+")
_THRESHOLDS = (1, 2, 3)


def _word_jaccard(left: str, right: str) -> float:
    a = set(_WORD.findall(left.lower()))
    b = set(_WORD.findall(right.lower()))
    return round(len(a & b) / len(a | b), 4) if a or b else 1.0


def _pair_summary(left: Record, right: Record, distance: int) -> dict[str, Any]:
    left_meta = left.metadata
    right_meta = right.metadata
    return {
        "hamming_distance": distance,
        "left": {
            "id": left.id,
            "split": left.split,
            "upstream_id": left_meta.get("upstream_id", ""),
            "table": left_meta.get("profile_table", ""),
            "csf_element_id": left_meta.get("csf_element_id", ""),
        },
        "right": {
            "id": right.id,
            "split": right.split,
            "upstream_id": right_meta.get("upstream_id", ""),
            "table": right_meta.get("profile_table", ""),
            "csf_element_id": right_meta.get("csf_element_id", ""),
        },
        "response_word_jaccard": _word_jaccard(left.response or "", right.response or ""),
    }


def analyze_records(records: list[Record], *, configured_threshold: int) -> dict[str, Any]:
    """Report exact-key collisions and full 64-bit SimHash neighbors."""
    exact_keys: dict[str, list[Record]] = {}
    exact_key_by_id: dict[str, str] = {}
    fingerprints = {record.id: simhash64(record.text_for_dedup()) for record in records}
    for record in records:
        key = Deduplicator._exact_key(record.text_for_dedup())
        exact_key_by_id[record.id] = key
        exact_keys.setdefault(key, []).append(record)

    exact_pairs: list[dict[str, Any]] = []
    for group in exact_keys.values():
        for left, right in combinations(group, 2):
            exact_pairs.append(_pair_summary(left, right, 0))

    close_pairs: list[dict[str, Any]] = []
    for left, right in combinations(records, 2):
        if exact_key_by_id[left.id] == exact_key_by_id[right.id]:
            continue
        distance = hamming_distance(fingerprints[left.id], fingerprints[right.id])
        if distance <= max(_THRESHOLDS):
            close_pairs.append(_pair_summary(left, right, distance))

    counts = {
        str(threshold): sum(1 for pair in close_pairs if pair["hamming_distance"] <= threshold)
        for threshold in _THRESHOLDS
    }
    return {
        "records_compared": len(records),
        "pairwise_comparisons": len(records) * (len(records) - 1) // 2,
        "exact_duplicate_pairs": len(exact_pairs),
        "exact_duplicate_pair_ids": exact_pairs,
        "simhash_nonexact_pair_counts_within_threshold": counts,
        "simhash_nonexact_pairs_within_3_bits": sorted(
            close_pairs,
            key=lambda item: (
                item["hamming_distance"],
                item["left"]["id"],
                item["right"]["id"],
            ),
        ),
        "configured_dedup_threshold": configured_threshold,
        "configured_threshold_nonexact_pairs": counts.get(str(configured_threshold), 0),
    }


def _load_records(
    dataset_dir: Path, manifest: dict[str, Any]
) -> tuple[list[Record], dict[str, str]]:
    records: list[Record] = []
    file_hashes: dict[str, str] = {}
    for split in ("train", "validation", "test"):
        item = manifest.get("files", {}).get(split, {})
        path = dataset_dir / f"{split}.jsonl"
        expected = item.get("sha256")
        if not path.is_file() or not expected or sha256_file(path) != expected:
            raise ValueError(f"{split} split is missing or differs from the manifest")
        file_hashes[split] = expected
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    record = Record.from_dict(json.loads(line))
                except (json.JSONDecodeError, TypeError, ValueError) as exc:
                    raise ValueError(f"invalid {split} record at line {line_number}") from exc
                if record.split != split:
                    raise ValueError(f"record split mismatch in {split} at line {line_number}")
                records.append(record)
    ids = [record.id for record in records]
    if len(ids) != len(set(ids)):
        raise ValueError("record IDs are not unique")
    return records, file_hashes


def audit(config_path: Path, manifest_path: Path, dataset_dir: Path) -> dict[str, Any]:
    config = DatasetConfig.load(config_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if config.sha256() != manifest.get("config_sha256"):
        raise ValueError("effective config hash differs from the manifest")
    if config.name != "nist-incident-response-v1":
        raise ValueError("this audit accepts only nist-incident-response-v1")
    if manifest.get("cleaning", {}).get("dedup", {}).get("near_duplicates") != 0:
        raise ValueError("configured dataset build suppressed near-duplicate records")
    records, split_hashes = _load_records(dataset_dir, manifest)
    if len(records) != manifest.get("output_records"):
        raise ValueError("split record total differs from the manifest")
    source_hash = ""
    for source in manifest.get("sources", []):
        for item in source.get("inputs", []):
            if item.get("sha256"):
                source_hash = item["sha256"]
                break
    if not source_hash:
        raise ValueError("manifest has no source input hash")
    return {
        "report": "nist-800-61r3-dedup-shadow",
        "schema_version": 1,
        "dataset_name": config.name,
        "dataset_version": manifest.get("dataset_version"),
        "source_pdf_sha256": source_hash,
        "config_sha256": config.sha256(),
        "tokenizer": config.tokenizer,
        "tokenizer_revision": config.tokenizer_revision,
        "split_sha256": split_hashes,
        "method": (
            "Pairwise full-record 64-bit SimHash using the current normalized-word implementation. "
            "The normalizer also computes exact normalized-token matches. No response text is exported."
        ),
        "interpretation": (
            "SimHash proximity is a screening signal, not proof of semantic duplication. "
            "The two CSF profile tables may include different guidance for related elements."
        ),
        **analyze_records(records, configured_threshold=config.dedup_threshold),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config", type=Path, default=ROOT / "configs/dataset_nist_incident_response_v1.yaml"
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=ROOT / "data/manifests/nist-incident-response-v1/manifest.json",
    )
    parser.add_argument(
        "--dataset", type=Path, default=ROOT / "data/processed/nist-incident-response-v1"
    )
    parser.add_argument(
        "--out", type=Path, default=ROOT / "docs/reports/nist-800-61r3-dedup-shadow-v1.json"
    )
    args = parser.parse_args()
    report = audit(args.config, args.manifest, args.dataset)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"records={report['records_compared']} exact_duplicate_pairs="
        f"{report['exact_duplicate_pairs']} simhash<=1="
        f"{report['simhash_nonexact_pair_counts_within_threshold']['1']} simhash<=3="
        f"{report['simhash_nonexact_pair_counts_within_threshold']['3']} report={args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
