#!/usr/bin/env python3
"""Reconstruct a Go pilot's deduplication and compare source descriptions.

Only counts and aggregate statistics are exported. This reads benchmark files
solely for the original identifier quarantine and never prints their contents.
Word overlap and shared aliases do not establish equivalent vulnerabilities.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tarfile
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.data.cleaning import Deduplicator, license_allowed  # noqa: E402
from cyberlite.data.config import DatasetConfig  # noqa: E402
from cyberlite.data.identifier_screen import screen_cve_identifiers  # noqa: E402
from cyberlite.data.prepare import PrepareOptions, _clean_text_fields, _required_metadata  # noqa: E402
from cyberlite.data.quality import assess_record  # noqa: E402
from cyberlite.data.schema import sha256_file  # noqa: E402
from cyberlite.data.sources import SourceRegistry, normalize_go_vulndb  # noqa: E402

_ENTRY = re.compile(r"[^/]+/data/osv/GO-\d{4}-\d+\.json")
_WORDS = re.compile(r"[a-z0-9]+")


def description_jaccard(left: str, right: str) -> float:
    a, b = set(_WORDS.findall(left.lower())), set(_WORDS.findall(right.lower()))
    return len(a & b) / len(a | b) if a or b else 1.0


def _checked_file(path: Path, expected: str, label: str) -> None:
    if not expected or not path.is_file() or sha256_file(path) != expected:
        raise ValueError(f"{label} missing or hash mismatch")


def audit(
    config_path: Path, manifest_path: Path, archive: Path, quarantine: Path, eval_dir: Path
) -> dict[str, Any]:
    config = DatasetConfig.load(config_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if config.sha256() != manifest.get("config_sha256"):
        raise ValueError("effective config hash mismatch")
    _checked_file(archive, config.sources[0].sha256, "source archive")
    registry_path = config.resolve(config.registry)
    _checked_file(registry_path, manifest.get("source_registry_sha256", ""), "registry")
    _checked_file(
        quarantine, manifest.get("files", {}).get("quarantine", {}).get("sha256", ""), "quarantine"
    )
    eval_sets = manifest.get("contamination", {}).get("sets", [])
    if not eval_sets:
        raise ValueError("frozen manifest has no benchmark evidence")
    eval_files = []
    for item in eval_sets:
        path = eval_dir / Path(item["path"]).name
        _checked_file(path, item.get("sha256", ""), "benchmark file")
        eval_files.append(str(path))
    if len(eval_files) != len(set(eval_files)):
        raise ValueError("duplicate benchmark path")
    registry = SourceRegistry.load(registry_path)
    spec = registry.get(config.sources[0].name)
    records = []
    sources: dict[str, dict[str, Any]] = {}
    # Read only expected regular files, without extracting an untrusted archive.
    with (
        tempfile.TemporaryDirectory(prefix="cyberlite-go-dedup-") as temp,
        tarfile.open(archive, "r:gz") as tar,
    ):
        members = sorted(
            (m for m in tar.getmembers() if _ENTRY.fullmatch(m.name)), key=lambda m: m.name
        )
        seen = set()
        for member in members:
            name = Path(member.name).name
            if not member.isfile() or name in seen or member.size > 1_000_000:
                raise ValueError("invalid source archive member")
            seen.add(name)
            handle = tar.extractfile(member)
            if handle is None:
                raise ValueError("cannot read source archive member")
            raw = handle.read()
            entry = json.loads(raw)
            local = Path(temp) / name
            local.write_bytes(raw)
            normalized = normalize_go_vulndb(local, spec)
            if normalized:
                records.extend(normalized)
                sources[normalized[0].id] = entry
    if len(records) != manifest.get("input_records"):
        raise ValueError("normalized input count differs from frozen manifest")
    if len(sources) != len(records):
        raise ValueError("duplicate normalized record IDs")
    screened, _, early_removed = screen_cve_identifiers(records, eval_files)
    expected_screened = manifest.get("contamination", {}).get("cve_identifier_screen", {})
    if early_removed != expected_screened.get("removed_including_groups"):
        raise ValueError("early benchmark screening count differs from manifest")
    options = PrepareOptions(
        out_dir=Path(config.out_dir),
        quality=config.quality,
        allowed_licenses=config.allowed_licenses,
        min_chars=config.min_chars,
        max_chars=config.max_chars,
        redact=config.redact,
    )
    kept = []
    deduper = Deduplicator(threshold=config.dedup_threshold)
    decisions = {}
    pairs = []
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
        duplicate, reason = deduper.is_duplicate(record.text_for_dedup())
        if not duplicate:
            kept.append(record)
            continue
        decisions[record.id] = f"duplicate:{reason}"
        if reason.startswith("near:"):
            position = int(reason.split(":", 1)[1])
            if not 1 <= position <= len(kept):
                raise ValueError("invalid deduplicator position")
            left, right = sources[kept[position - 1].id], sources[record.id]
            left_aliases, right_aliases = (
                set(left.get("aliases", [])),
                set(right.get("aliases", [])),
            )
            pairs.append(
                {
                    "similarity": description_jaccard(left["details"], right["details"]),
                    "identical": left["details"] == right["details"],
                    "shared_alias": bool(left_aliases & right_aliases),
                    "both_have_aliases": bool(left_aliases) and bool(right_aliases),
                }
            )
    expected = {}
    for line in quarantine.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        if item["reason"].startswith("duplicate:"):
            expected[item["id"]] = item["reason"]
    if expected != decisions:
        raise ValueError("deduplication decisions differ from frozen quarantine")
    values = sorted(pair["similarity"] for pair in pairs)

    def percentile(fraction: float) -> float:
        return round(values[int((len(values) - 1) * fraction)], 4) if values else 0.0

    bins = Counter(
        "<0.25" if x < 0.25 else "0.25-<0.5" if x < 0.5 else "0.5-<0.75" if x < 0.75 else "0.75-1"
        for x in values
    )
    return {
        "config_sha256": sha256_file(config_path),
        "effective_config_sha256": config.sha256(),
        "manifest_sha256": sha256_file(manifest_path),
        "source_archive_sha256": sha256_file(archive),
        "quarantine_sha256": sha256_file(quarantine),
        "registry_sha256": sha256_file(registry_path),
        "benchmark_file_count": len(eval_files),
        "normalized_records": len(records),
        "early_benchmark_quarantined": early_removed,
        "dedup_decisions_match_quarantine": True,
        "near_duplicate_pairs": len(pairs),
        "exact_duplicates": deduper.exact_duplicates,
        "description_word_set_jaccard": {
            "p10": percentile(0.1),
            "p50": percentile(0.5),
            "p90": percentile(0.9),
            "bins": dict(sorted(bins.items())),
        },
        "identical_source_descriptions": sum(p["identical"] for p in pairs),
        "shared_alias_pairs": sum(p["shared_alias"] for p in pairs),
        "both_have_aliases_pairs": sum(p["both_have_aliases"] for p in pairs),
        "limitations": "Counts describe heuristic comparisons, not a false-positive rate. Different aliases or low word overlap do not prove distinct vulnerabilities; matching aliases or descriptions do not prove equivalent training examples. No record was restored.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("config", "manifest", "archive", "quarantine", "eval-dir", "out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit("report already exists")
    report = audit(args.config, args.manifest, args.archive, args.quarantine, args.eval_dir)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"audited {report['near_duplicate_pairs']} near-duplicate decisions; no text exported")


if __name__ == "__main__":
    main()
