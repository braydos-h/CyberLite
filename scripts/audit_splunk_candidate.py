#!/usr/bin/env python3
"""Audit a pinned Splunk Security Content archive without exporting rule text."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tarfile
import unicodedata
from collections import Counter
from dataclasses import replace
from pathlib import Path, PurePosixPath
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.data.schema import sha256_file  # noqa: E402
from cyberlite.data.sources import (  # noqa: E402
    SourceRegistry,
    splunk_detection_rejection_reasons,
    splunk_review_holds,
)

_REVISION = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def audit_archive(
    archive: Path,
    expected_sha256: str,
    revision: str,
    *,
    apply_review_holds: bool = False,
    review_holds_config: Path | None = None,
) -> dict[str, Any]:
    if not _SHA256.fullmatch(expected_sha256) or not _REVISION.fullmatch(revision):
        raise ValueError("a full archive SHA-256 and 40-character commit are required")
    if not archive.is_file() or sha256_file(archive) != expected_sha256:
        raise ValueError("Splunk source archive is missing or its SHA-256 differs")

    expected_root = f"security_content-{revision}"
    status_counts: Counter[str] = Counter()
    rejection_counts: Counter[str] = Counter()
    mitre_status_counts: Counter[str] = Counter()
    nfkc_changed_records_by_status: Counter[str] = Counter()
    nfkc_changed_fields: Counter[str] = Counter()
    nfkc_changed_codepoints: Counter[int] = Counter()
    nfkc_eligible_records = 0
    nfkc_eligible_after_holds = 0
    duplicate_rule_ids = 0
    parse_errors = 0
    candidate_count = 0
    eligible_count = 0
    detection_bytes = 0
    max_file_size = 250_000
    max_search_chars = 4_000
    seen_ids: set[str] = set()
    held_rule_reasons: dict[str, str] = {}
    eligible_after_holds = 0
    entries = 0
    unsafe_entries = 0
    license_text = b""
    notices: list[str] = []

    review_holds: dict[str, str] = {}
    review_reports: list[dict[str, str]] = []
    if apply_review_holds:
        source_spec = SourceRegistry.load(ROOT / "data/sources.yaml").get("splunk_security_content")
        if source_spec.revision != revision:
            raise ValueError("review holds are registered for a different Splunk revision")
        if source_spec.options.get("archive_sha256") != expected_sha256:
            raise ValueError("review holds are registered for a different Splunk archive")
        if review_holds_config is not None:
            config_path = review_holds_config.resolve()
            if ROOT.resolve() not in config_path.parents or not config_path.is_file():
                raise ValueError("review-holds config must be a repository file")
            config_payload = yaml.safe_load(config_path.read_text(encoding="utf-8"))
            source_entries = config_payload.get("sources", [])
            source_entry = next(
                (
                    entry
                    for entry in source_entries
                    if isinstance(entry, dict) and entry.get("name") == "splunk_security_content"
                ),
                None,
            )
            if not isinstance(source_entry, dict) or not isinstance(
                source_entry.get("options", {}), dict
            ):
                raise ValueError("review-holds config must define Splunk source options")
            source_spec = replace(
                source_spec,
                options={**source_spec.options, **source_entry.get("options", {})},
            )
        source_spec = replace(
            source_spec,
            options={**source_spec.options, "apply_review_holds": True},
        )
        review_holds = splunk_review_holds(source_spec)
        hold_metadata = source_spec.options["review_holds"]
        report_groups = hold_metadata.get("reports") or [hold_metadata]
        for group in report_groups:
            report = str(group["report"])
            report_sha256 = str(group["report_sha256"])
            report_path = (ROOT / report).resolve()
            if ROOT.resolve() not in report_path.parents or not report_path.is_file():
                raise ValueError("hash-bound Splunk AI review report is missing")
            if sha256_file(report_path) != report_sha256:
                raise ValueError("Splunk AI review report hash differs from its recorded value")
            review_reports.append({"path": report, "sha256": report_sha256})

    with tarfile.open(archive, "r:gz") as tar:
        members = tar.getmembers()
        entries = len(members)
        for member in members:
            member_path = PurePosixPath(member.name)
            if (
                member_path.is_absolute()
                or ".." in member_path.parts
                or member.issym()
                or member.islnk()
                or not (member.isfile() or member.isdir())
            ):
                unsafe_entries += 1
                raise ValueError("archive contains an unsafe or unsupported member")
            if not member_path.parts or member_path.parts[0] != expected_root:
                raise ValueError("archive top-level path does not match the pinned revision")

            relative = PurePosixPath(*member_path.parts[1:])
            if str(relative) == "LICENSE" and member.isfile():
                handle = tar.extractfile(member)
                if handle is None:
                    raise ValueError("cannot read the archive license file")
                license_text = handle.read(100_001)
                if len(license_text) > 100_000:
                    raise ValueError("archive license file exceeds the audit size limit")
            if relative.name == "NOTICE" and member.isfile():
                notices.append(str(relative))

            if (
                not member.isfile()
                or len(relative.parts) < 2
                or relative.parts[0] != "detections"
                or relative.suffix.lower() not in {".yaml", ".yml"}
            ):
                continue
            candidate_count += 1
            detection_bytes += member.size
            if member.size > max_file_size:
                rejection_counts["file_too_large"] += 1
                continue
            handle = tar.extractfile(member)
            if handle is None:
                parse_errors += 1
                continue
            try:
                rule = yaml.safe_load(handle.read())
            except yaml.YAMLError:
                parse_errors += 1
                continue
            if not isinstance(rule, dict):
                parse_errors += 1
                continue

            status = str(rule.get("status", "missing"))
            status_counts[status] += 1
            rule_id = str(rule.get("id", ""))
            if rule_id:
                if rule_id in seen_ids:
                    duplicate_rule_ids += 1
                seen_ids.add(rule_id)
            has_mitre = bool(rule.get("mitre_attack_id"))
            mitre_status_counts[f"{status}:{'mapped' if has_mitre else 'unmapped'}"] += 1

            changed_fields: set[str] = set()
            changed_codepoints: Counter[int] = Counter()
            for field_name in (
                "name",
                "description",
                "search",
                "how_to_implement",
                "known_false_positives",
            ):
                value = rule.get(field_name)
                if not isinstance(value, str):
                    continue
                for character in value:
                    if unicodedata.normalize("NFKC", character) != character:
                        changed_fields.add(field_name)
                        changed_codepoints[ord(character)] += 1
            if changed_fields:
                nfkc_changed_records_by_status[status] += 1
                nfkc_changed_fields.update(changed_fields)
                nfkc_changed_codepoints.update(changed_codepoints)

            reasons = splunk_detection_rejection_reasons(
                rule,
                max_search_chars=max_search_chars,
            )
            if reasons:
                rejection_counts.update(reasons)
            else:
                eligible_count += 1
                if changed_fields:
                    nfkc_eligible_records += 1
                if rule_id in review_holds:
                    held_rule_reasons[rule_id] = review_holds[rule_id]
                else:
                    eligible_after_holds += 1
                    if changed_fields:
                        nfkc_eligible_after_holds += 1

    license_head = license_text.decode("utf-8", "replace")
    if "Apache License" not in license_head or "Version 2.0" not in license_head:
        raise ValueError("pinned root LICENSE does not identify Apache License 2.0")
    if candidate_count == 0 or parse_errors:
        raise ValueError("archive has no parseable detection collection")
    license_sha256 = hashlib.sha256(license_text).hexdigest()
    repository_license = ROOT / "data/licenses/splunk-security-content-689e177-LICENSE"
    if not repository_license.is_file() or sha256_file(repository_license) != license_sha256:
        raise ValueError("committed Splunk license copy is missing or differs from the archive")

    return {
        "report": "splunk-security-content-source-audit",
        "schema_version": 1,
        "publisher": "Splunk",
        "repository": "https://github.com/splunk/security_content",
        "revision": revision,
        "archive_url": ("https://codeload.github.com/splunk/security_content/tar.gz/" + revision),
        "archive_sha256": expected_sha256,
        "archive_bytes": archive.stat().st_size,
        "archive_entries": entries,
        "unsafe_archive_entries": unsafe_entries,
        "license": {
            "identifier": "Apache-2.0",
            "license_file": f"{expected_root}/LICENSE",
            "license_sha256": license_sha256,
            "repository_copy": "data/licenses/splunk-security-content-689e177-LICENSE",
            "repository_copy_sha256": sha256_file(repository_license),
            "notice_file_count": len(notices),
            "allowed_uses": ["training", "research", "commercial-use", "redistribution"],
            "attribution_and_notice": (
                "Preserve the root LICENSE and mark modified files. The pinned archive "
                "contains no NOTICE file. Do not imply Splunk endorsement."
            ),
        },
        "detection_yaml": {
            "candidate_files": candidate_count,
            "candidate_bytes": detection_bytes,
            "parsed_records": sum(status_counts.values()),
            "status_counts": dict(sorted(status_counts.items())),
            "unique_rule_ids": len(seen_ids),
            "duplicate_rule_ids": duplicate_rule_ids,
            "mitre_mapping_counts": dict(sorted(mitre_status_counts.items())),
            "nfkc_changed_codepoints": {
                "scope": [
                    "name",
                    "description",
                    "search",
                    "how_to_implement",
                    "known_false_positives",
                ],
                "records_by_status": dict(sorted(nfkc_changed_records_by_status.items())),
                "fields_in_records": dict(sorted(nfkc_changed_fields.items())),
                "codepoint_occurrences": {
                    f"U+{codepoint:04X}": count
                    for codepoint, count in sorted(nfkc_changed_codepoints.items())
                },
                "eligible_records_with_changes": nfkc_eligible_records,
                "eligible_after_review_holds_with_changes": nfkc_eligible_after_holds,
                "limitations": (
                    "Counts single-codepoint NFKC transformations in selected source fields; "
                    "they do not enumerate text or account for multi-codepoint composition."
                ),
            },
            "eligible_after_deterministic_screens": eligible_count,
            "eligible_after_review_holds": eligible_after_holds,
            "review_hold_exclusions": [
                {"rule_id": rule_id, "reason_code": reason_code}
                for rule_id, reason_code in sorted(held_rule_reasons.items())
            ],
            "excluded_counts_with_overlap": dict(sorted(rejection_counts.items())),
            "filter_policy": {
                "status": "production only",
                "max_file_bytes": max_file_size,
                "max_search_chars": max_search_chars,
                "rejects": [
                    "IPv4 literals",
                    "HTTP/HTTPS URL literals",
                    "common-TLD hostname literals",
                    "email-shaped PII",
                    "credential-like secret patterns",
                    "missing or malformed required rule fields",
                ],
                "limitations": (
                    "Network-literal and PII checks are deterministic pattern screens, "
                    "not a complete privacy review; the common-TLD check is not a full "
                    "public-suffix list."
                ),
            },
            "parse_errors": parse_errors,
        },
        "review_holds": {
            "enabled": apply_review_holds,
            "reports": review_reports,
            "registered_rule_count": len(review_holds),
            "applied_rule_count": len(held_rule_reasons),
        },
        "content_exported": False,
        "training_approval": "not implied; separate human and technical review required",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive",
        type=Path,
        default=ROOT / "data/cache/archives/splunk-security-content-689e177.tar.gz",
    )
    parser.add_argument(
        "--sha256",
        default="c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e",
    )
    parser.add_argument("--revision", default="689e177da0c31da9154b51d3dbdd2af40462a03c")
    parser.add_argument(
        "--apply-review-holds",
        action="store_true",
        help="apply the hash-bound independent-AI ATT&CK mapping holds",
    )
    parser.add_argument(
        "--review-holds-config",
        type=Path,
        help="use the versioned dataset config's Splunk review-hold set",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "docs/reports/splunk-security-content-source-audit.json",
    )
    args = parser.parse_args()
    report = audit_archive(
        args.archive,
        args.sha256,
        args.revision,
        apply_review_holds=args.apply_review_holds,
        review_holds_config=args.review_holds_config,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    stats = report["detection_yaml"]
    print(
        f"candidates={stats['candidate_files']} parsed={stats['parsed_records']} "
        f"production={stats['status_counts'].get('production', 0)} "
        f"eligible={stats['eligible_after_review_holds']} report={args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
