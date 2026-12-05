#!/usr/bin/env python3
"""Count-only sequential shadow tests for Go source-aware deduplication.

Each hypothetical rule builds its own retained set and SimHash index. Nothing
is restored, split, exported or approved for training by this diagnostic.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tarfile
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.data.cleaning import Deduplicator, hamming_distance, license_allowed, simhash64  # noqa: E402
from cyberlite.data.config import DatasetConfig  # noqa: E402
from cyberlite.data.identifier_screen import screen_cve_identifiers  # noqa: E402
from cyberlite.data.prepare import PrepareOptions, _clean_text_fields, _required_metadata  # noqa: E402
from cyberlite.data.quality import assess_record  # noqa: E402
from cyberlite.data.schema import sha256_file  # noqa: E402
from cyberlite.data.sources import SourceRegistry, normalize_go_vulndb  # noqa: E402
from scripts.audit_go_vulndb_dedup import audit as audit_frozen  # noqa: E402

_ENTRY = re.compile(r"[^/]+/data/osv/GO-\d{4}-\d+\.json")
_WORDS = re.compile(r"[a-z0-9]+")


def word_jaccard(left: frozenset[str], right: frozenset[str]) -> float:
    return len(left & right) / len(left | right) if left or right else 1.0


class ShadowDeduper:
    """Require source confirmation for SimHash matches, keeping independent anchors."""

    def __init__(self, threshold: float, *, allow_alias: bool = False, hamming: int = 3) -> None:
        self.threshold = threshold
        self.allow_alias = allow_alias
        self.hamming = hamming
        self.exact: set[str] = set()
        self.bands: dict[tuple[int, int], list[int]] = {}
        self.kept: list[tuple[int, frozenset[str], frozenset[str]]] = []
        self.exact_removed = 0
        self.near_removed = 0
        self.near_unconfirmed = 0
        self.simhash_comparisons = 0
        self.confirmed_by_alias = 0
        self.confirmed_by_description = 0

    def consider(self, text: str, words: frozenset[str], aliases: frozenset[str]) -> bool:
        key = Deduplicator._exact_key(text)
        if key in self.exact:
            self.exact_removed += 1
            return False
        fingerprint = simhash64(text)
        seen: set[int] = set()
        near_found = False
        for band in range(4):
            bucket = (band, (fingerprint >> (band * 16)) & 0xFFFF)
            for index in self.bands.get(bucket, []):
                if index in seen:
                    continue
                seen.add(index)
                other_hash, other_words, other_aliases = self.kept[index]
                self.simhash_comparisons += 1
                if hamming_distance(fingerprint, other_hash) > self.hamming:
                    continue
                near_found = True
                shared = bool(aliases & other_aliases)
                similar = word_jaccard(words, other_words) >= self.threshold
                if similar or (self.allow_alias and shared):
                    self.near_removed += 1
                    self.confirmed_by_description += bool(similar)
                    self.confirmed_by_alias += bool(self.allow_alias and shared)
                    return False
        if near_found:
            self.near_unconfirmed += 1
        self.exact.add(key)
        index = len(self.kept)
        self.kept.append((fingerprint, words, aliases))
        for band in range(4):
            bucket = (band, (fingerprint >> (band * 16)) & 0xFFFF)
            self.bands.setdefault(bucket, []).append(index)
        return True

    def stats(self) -> dict[str, int]:
        return {
            "kept": len(self.kept),
            "exact_removed": self.exact_removed,
            "near_removed": self.near_removed,
            "retained_after_unconfirmed_near": self.near_unconfirmed,
            "simhash_comparisons": self.simhash_comparisons,
            "confirmed_by_description": self.confirmed_by_description,
            "confirmed_by_alias": self.confirmed_by_alias,
        }


def run(
    config_path: Path, manifest_path: Path, archive: Path, quarantine: Path, eval_dir: Path
) -> dict[str, Any]:
    # This verifies all frozen hashes and reconstructs every historical decision.
    baseline = audit_frozen(config_path, manifest_path, archive, quarantine, eval_dir)
    config = DatasetConfig.load(config_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    eval_files = [
        str(eval_dir / Path(item["path"]).name) for item in manifest["contamination"]["sets"]
    ]
    spec = SourceRegistry.load(config.resolve(config.registry)).get(config.sources[0].name)
    sources = {}
    records = []
    with (
        tempfile.TemporaryDirectory(prefix="cyberlite-shadow-") as temp,
        tarfile.open(archive, "r:gz") as tar,
    ):
        members = sorted(
            (m for m in tar.getmembers() if _ENTRY.fullmatch(m.name)), key=lambda m: m.name
        )
        for member in members:
            if not member.isfile() or member.size > 1_000_000:
                raise ValueError("invalid source member")
            handle = tar.extractfile(member)
            if handle is None:
                raise ValueError("cannot read source member")
            raw = handle.read()
            entry = json.loads(raw)
            path = Path(temp) / Path(member.name).name
            path.write_bytes(raw)
            normalized = normalize_go_vulndb(path, spec)
            if normalized:
                record = normalized[0]
                records.append(record)
                sources[record.id] = (
                    frozenset(_WORDS.findall(entry["details"].lower())),
                    frozenset(entry.get("aliases", [])),
                )
    screened, _, removed = screen_cve_identifiers(records, eval_files)
    if removed != baseline["early_benchmark_quarantined"] or len(sources) != len(records):
        raise ValueError("candidate or benchmark screening mismatch")
    options = PrepareOptions(
        out_dir=Path(config.out_dir),
        quality=config.quality,
        allowed_licenses=config.allowed_licenses,
        min_chars=config.min_chars,
        max_chars=config.max_chars,
        redact=config.redact,
    )
    policies = {
        "details_jaccard_075": ShadowDeduper(0.75, hamming=config.dedup_threshold),
        "details_jaccard_090": ShadowDeduper(0.90, hamming=config.dedup_threshold),
        "details_jaccard_100": ShadowDeduper(1.0, hamming=config.dedup_threshold),
        "alias_or_details_jaccard_090": ShadowDeduper(
            0.90, allow_alias=True, hamming=config.dedup_threshold
        ),
    }
    eligible = 0
    for record in screened:
        if not license_allowed(record.license, options.allowed_licenses):
            continue
        try:
            record, _ = _clean_text_fields(record, options)
        except ValueError:
            continue
        assessment = assess_record(
            record, options.quality, required_metadata=_required_metadata(record.source)
        )
        if not assessment.accepted or len(record.text_for_dedup()) < config.min_chars:
            continue
        eligible += 1
        words, aliases = sources[record.id]
        for policy in policies.values():
            policy.consider(record.text_for_dedup(), words, aliases)
    # These are pre-split shadow counts, not accepted records or dataset sizes.
    if any(len(p.kept) + p.exact_removed + p.near_removed != eligible for p in policies.values()):
        raise ValueError("shadow accounting mismatch")
    return {
        "manifest_sha256": sha256_file(manifest_path),
        "effective_config_sha256": config.sha256(),
        "archive_sha256": sha256_file(archive),
        "quarantine_sha256": sha256_file(quarantine),
        "registry_sha256": sha256_file(config.resolve(config.registry)),
        "benchmark_file_count": baseline["benchmark_file_count"],
        "normalized_records": len(records),
        "early_benchmark_quarantined": removed,
        "eligible_for_deduplication": eligible,
        "frozen_baseline": {
            "near_removed": baseline["near_duplicate_pairs"],
            "exact_removed": baseline["exact_duplicates"],
            "decisions_match": baseline["dedup_decisions_match_quarantine"],
        },
        "shadow_policies": {name: policy.stats() for name, policy in policies.items()},
        "limitations": "Sequential pre-split simulations only; high word overlap or shared aliases do not prove equivalent examples. No technical, privacy, semantic-contamination, cross-source, cross-split, license or human review is implied. No records are exported or restored.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("config", "manifest", "archive", "quarantine", "eval-dir", "out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit("report already exists")
    result = run(args.config, args.manifest, args.archive, args.quarantine, args.eval_dir)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"simulated {len(result['shadow_policies'])} sequential policies; no records exported")


if __name__ == "__main__":
    main()
