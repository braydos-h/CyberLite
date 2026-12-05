#!/usr/bin/env python3
"""Audit a frozen KEV build's near-duplicate decisions without printing identifiers."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.data.cleaning import Deduplicator  # noqa: E402
from cyberlite.data.config import DatasetConfig  # noqa: E402
from cyberlite.data.prepare import PrepareOptions, _clean_text_fields, _required_metadata  # noqa: E402
from cyberlite.data.quality import assess_record  # noqa: E402
from cyberlite.data.sources import SourceRegistry, normalize_cisa_kev  # noqa: E402

_WORDS = re.compile(r"[a-z0-9]+")


def description_jaccard(left: str, right: str) -> float:
    """Compare description word sets; do not include boilerplate or identifiers."""
    a = set(_WORDS.findall(left.lower()))
    b = set(_WORDS.findall(right.lower()))
    return len(a & b) / len(a | b) if a or b else 1.0


def audit(config_path: Path, raw_path: Path, quarantine_path: Path) -> dict[str, Any]:
    config = DatasetConfig.load(config_path)
    selection = config.sources[0]
    if hashlib.sha256(raw_path.read_bytes()).hexdigest() != selection.sha256:
        raise ValueError("raw catalog SHA-256 differs from frozen configuration")
    registry = SourceRegistry.load(config.registry)
    spec = registry.get(selection.name)
    records = normalize_cisa_kev(raw_path, spec)
    catalog = json.loads(raw_path.read_text(encoding="utf-8"))
    fields = {entry["cveID"]: entry for entry in catalog["vulnerabilities"]}
    options = PrepareOptions(out_dir=Path(config.out_dir), quality=config.quality)
    deduper = Deduplicator(threshold=config.dedup_threshold)
    kept = []
    pairs: list[dict[str, Any]] = []
    actual_reasons: dict[str, str] = {}
    for record in records:
        record, _ = _clean_text_fields(record, options)
        assessment = assess_record(
            record, options.quality, required_metadata=_required_metadata(record.source)
        )
        if not assessment.accepted or len(record.text_for_dedup()) < config.min_chars:
            raise ValueError("quality filtering changed; cannot reconstruct frozen ordering")
        duplicate, reason = deduper.is_duplicate(record.text_for_dedup())
        if not duplicate:
            kept.append(record)
            continue
        actual_reasons[record.id] = f"duplicate:{reason}"
        if reason.startswith("near:"):
            position = int(reason.split(":", 1)[1])
            if not 1 <= position <= len(kept):
                raise ValueError("invalid kept position")
            left = fields[kept[position - 1].metadata["cve_id"]]
            right = fields[record.metadata["cve_id"]]
            left_desc, right_desc = left["shortDescription"], right["shortDescription"]
            pairs.append(
                {
                    "description_jaccard": description_jaccard(left_desc, right_desc),
                    "identical_description": left_desc == right_desc,
                    "same_vendor": left["vendorProject"].casefold()
                    == right["vendorProject"].casefold(),
                    "same_product": left["product"].casefold() == right["product"].casefold(),
                    "same_added_date": left["dateAdded"] == right["dateAdded"],
                    "same_ransomware_status": left["knownRansomwareCampaignUse"]
                    == right["knownRansomwareCampaignUse"],
                }
            )
    expected = {}
    for line in quarantine_path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        if item["reason"].startswith("duplicate:"):
            expected[item["id"]] = item["reason"]
    if expected != actual_reasons:
        raise ValueError("reconstructed duplicate decisions do not match frozen quarantine")
    values = sorted(pair["description_jaccard"] for pair in pairs)

    def pct(q: float) -> float:
        return round(values[int((len(values) - 1) * q)], 4) if values else 0.0

    bins = Counter(
        "<0.25" if x < 0.25 else "0.25-<0.5" if x < 0.5 else "0.5-<0.75" if x < 0.75 else "0.75-1"
        for x in values
    )
    # Evenly spaced in the original candidate order; no IDs or source text exported.
    sample_count = min(20, len(pairs))
    indexes = (
        [i * (len(pairs) - 1) // (sample_count - 1) for i in range(sample_count)]
        if sample_count > 1
        else list(range(sample_count))
    )
    return {
        "raw_sha256": selection.sha256,
        "reconstructed_candidates": len(records),
        "duplicate_pairs": len(pairs),
        "quarantine_decisions_match": True,
        "description_jaccard": {
            "p10": pct(0.1),
            "p50": pct(0.5),
            "p90": pct(0.9),
            "bins": dict(sorted(bins.items())),
        },
        "identical_descriptions": sum(p["identical_description"] for p in pairs),
        "same_vendor": sum(p["same_vendor"] for p in pairs),
        "same_product": sum(p["same_product"] for p in pairs),
        "different_ransomware_status": sum(not p["same_ransomware_status"] for p in pairs),
        "sample_method": "20 evenly spaced near-duplicate decisions in upstream catalog order",
        "sample": [
            {k: round(v, 4) if isinstance(v, float) else v for k, v in pairs[i].items()}
            for i in indexes
        ],
        "limitations": "Word-set similarity and shared fields do not establish technical equivalence or label a decision false; review source context and held-out status before any reuse.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/dataset_cisa_kev_v2.yaml"))
    parser.add_argument(
        "--raw", type=Path, default=Path("data/raw/cisa_kev/known_exploited_vulnerabilities.json")
    )
    parser.add_argument(
        "--quarantine", type=Path, default=Path("data/processed/cisa-kev-v2/quarantine.jsonl")
    )
    args = parser.parse_args()
    print(json.dumps(audit(args.config, args.raw, args.quarantine), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
