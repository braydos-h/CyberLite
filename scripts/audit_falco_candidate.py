#!/usr/bin/env python3
"""Audit a pinned Falco rules archive without extracting or exporting rule text."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tarfile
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
    falco_review_holds,
    falco_rule_rejection_reasons,
)

_REVISION = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_RULE_FILES = (
    "rules/falco_rules.yaml",
    "rules/falco-incubating_rules.yaml",
    "rules/falco-sandbox_rules.yaml",
    "archive/falco-deprecated_rules.yaml",
)
_ALLOWED_MATURITY = {"maturity_stable", "maturity_incubating"}
_MAX_FILE_BYTES = 1_000_000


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
        raise ValueError("Falco source archive is missing or its SHA-256 differs")

    expected_root = f"rules-{revision}"
    file_metrics: dict[str, dict[str, Any]] = {}
    maturity_counts: Counter[str] = Counter()
    enabled_counts: Counter[str] = Counter()
    rejection_counts: Counter[str] = Counter()
    rule_counts_by_file: Counter[str] = Counter()
    eligible_counts_by_file: Counter[str] = Counter()
    parse_errors: list[str] = []
    unsafe_members = 0
    license_sha256 = ""
    license_bytes = 0
    total_archive_members = 0
    configured_candidates = 0
    eligible_candidates = 0
    held_candidates = 0
    held_eligible_candidates = 0
    held_by_reason: Counter[str] = Counter()
    seen_hold_ids: set[str] = set()
    review_reports: list[dict[str, str]] = []
    review_holds: dict[str, str] = {}
    if apply_review_holds:
        source_spec = SourceRegistry.load(ROOT / "data/sources.yaml").get("falco_rules")
        if source_spec.revision != revision:
            raise ValueError("review holds are registered for a different Falco revision")
        if source_spec.options.get("archive_sha256") != expected_sha256:
            raise ValueError("review holds are registered for a different Falco archive")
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
                    if isinstance(entry, dict) and entry.get("name") == "falco_rules"
                ),
                None,
            )
            if not isinstance(source_entry, dict) or not isinstance(
                source_entry.get("options", {}), dict
            ):
                raise ValueError("review-holds config must define Falco source options")
            source_spec = replace(
                source_spec,
                options={**source_spec.options, **source_entry.get("options", {})},
            )
        source_spec = replace(
            source_spec,
            options={**source_spec.options, "apply_review_holds": True},
        )
        review_holds = falco_review_holds(source_spec)
        hold_metadata = source_spec.options["review_holds"]
        for group in hold_metadata["reports"]:
            review_reports.append(
                {"path": str(group["report"]), "sha256": str(group["report_sha256"])}
            )

    with tarfile.open(archive, "r:gz") as tar:
        members = tar.getmembers()
        total_archive_members = len(members)
        member_by_name: dict[str, tarfile.TarInfo] = {}
        for member in members:
            member_path = PurePosixPath(member.name)
            if (
                member_path.is_absolute()
                or ".." in member_path.parts
                or member.issym()
                or member.islnk()
                or not (member.isfile() or member.isdir())
            ):
                unsafe_members += 1
                continue
            if member.name.startswith(expected_root + "/"):
                member_by_name[member.name[len(expected_root) + 1 :]] = member
        if unsafe_members:
            raise ValueError("Falco archive contains unsafe paths, links, or special files")

        license_member = member_by_name.get("LICENSE")
        if license_member is None or license_member.size > 100_000:
            raise ValueError("pinned Falco root LICENSE is missing or unexpectedly large")
        license_file = tar.extractfile(license_member)
        if license_file is None:
            raise ValueError("unable to read pinned Falco root LICENSE")
        license_bytes_value = license_file.read()
        if b"Apache License, Version 2.0" not in license_bytes_value:
            raise ValueError("pinned Falco root LICENSE does not identify Apache-2.0")
        license_sha256 = hashlib.sha256(license_bytes_value).hexdigest()
        license_bytes = len(license_bytes_value)

        registry_member = member_by_name.get("registry.yaml")
        if registry_member is None or registry_member.size > 100_000:
            raise ValueError("pinned Falco rules registry is missing or unexpectedly large")
        registry_file = tar.extractfile(registry_member)
        registry_payload = yaml.safe_load(registry_file.read()) if registry_file else None
        registry_entries = (
            registry_payload.get("rulesfiles", []) if isinstance(registry_payload, dict) else []
        )
        falco_rule_files = {
            PurePosixPath(str(entry.get("path"))).name: {
                "path": str(entry.get("path")),
                "license": str(entry.get("license", "")).lower(),
            }
            for entry in registry_entries
            if isinstance(entry, dict) and isinstance(entry.get("path"), str)
        }
        if any(
            falco_rule_files.get(PurePosixPath(path).name, {}).get("license") != "apache-2.0"
            for path in _RULE_FILES
        ):
            raise ValueError("Falco registry does not declare Apache-2.0 for every audited file")

        for relative_path in _RULE_FILES:
            member = member_by_name.get(relative_path)
            if member is None:
                parse_errors.append(f"missing:{relative_path}")
                continue
            if member.size > _MAX_FILE_BYTES:
                parse_errors.append(f"oversized:{relative_path}")
                continue
            payload_file = tar.extractfile(member)
            if payload_file is None:
                parse_errors.append(f"unreadable:{relative_path}")
                continue
            raw = payload_file.read()
            if b"SPDX-License-Identifier: Apache-2.0" not in raw[:2_000]:
                parse_errors.append(f"missing_apache_spdx:{relative_path}")
                continue
            try:
                payload = yaml.safe_load(raw.decode("utf-8"))
            except (UnicodeDecodeError, yaml.YAMLError):
                parse_errors.append(f"parse_error:{relative_path}")
                continue
            if not isinstance(payload, list):
                parse_errors.append(f"unexpected_schema:{relative_path}")
                continue
            rules = [item for item in payload if isinstance(item, dict) and "rule" in item]
            rule_counts_by_file[relative_path] = len(rules)
            eligible_file_count = 0
            for rule in rules:
                tags = rule.get("tags")
                maturity = tags[0] if isinstance(tags, list) and tags else "unclassified"
                maturity_counts[maturity] += 1
                enabled = rule.get("enabled", True)
                enabled_counts[
                    "enabled" if enabled is True else "disabled" if enabled is False else "invalid"
                ] += 1
                if relative_path not in {
                    "rules/falco_rules.yaml",
                    "rules/falco-incubating_rules.yaml",
                }:
                    continue
                if maturity not in _ALLOWED_MATURITY or enabled is False:
                    continue
                configured_candidates += 1
                identifier = f"{PurePosixPath(relative_path).name}:{rule.get('rule', '')}"
                reasons = falco_rule_rejection_reasons(rule)
                rejection_counts.update(reasons)
                if not reasons:
                    eligible_file_count += 1
                    eligible_candidates += 1
                if identifier in review_holds:
                    held_candidates += 1
                    held_by_reason[review_holds[identifier]] += 1
                    seen_hold_ids.add(identifier)
                    if not reasons:
                        held_eligible_candidates += 1
                    continue
            eligible_counts_by_file[relative_path] = eligible_file_count
            file_metrics[relative_path] = {
                "bytes": member.size,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "rule_count": len(rules),
                "eligible_count": eligible_file_count,
                "repository_registry_license": falco_rule_files.get(
                    PurePosixPath(relative_path).name, {}
                ).get("license", "not_registered"),
                "repository_registry_path": falco_rule_files.get(
                    PurePosixPath(relative_path).name, {}
                ).get("path", "not_registered"),
                "repository_registry_path_matches": falco_rule_files.get(
                    PurePosixPath(relative_path).name, {}
                ).get("path")
                == relative_path,
            }

    if parse_errors:
        raise ValueError(f"Falco candidate source failed archive/schema checks: {parse_errors}")
    if not rule_counts_by_file:
        raise ValueError("no Falco detection rules found in audited files")
    if seen_hold_ids != set(review_holds):
        missing = sorted(set(review_holds) - seen_hold_ids)
        raise ValueError(
            f"configured Falco review holds did not match selected source rules: {missing}"
        )

    return {
        "schema_version": 1,
        "source": "falco_rules",
        "publisher": "The Falco Authors",
        "homepage": "https://github.com/falcosecurity/rules",
        "revision": revision,
        "archive": {
            "sha256": expected_sha256,
            "bytes": archive.stat().st_size,
            "member_count": total_archive_members,
        },
        "license": {
            "identifier": "Apache-2.0",
            "root_license_sha256": license_sha256,
            "root_license_bytes": license_bytes,
            "selected_rule_file_registry_licenses": {
                path: file_metrics.get(path, {}).get(
                    "repository_registry_license", "not_registered"
                )
                for path in _RULE_FILES
            },
            "registry_path_mismatches": [
                {
                    "archive_path": path,
                    "registry_path": values["repository_registry_path"],
                }
                for path, values in file_metrics.items()
                if not values["repository_registry_path_matches"]
            ],
        },
        "selected_files": file_metrics,
        "counts": {
            "detection_rules_in_audited_files": dict(sorted(rule_counts_by_file.items())),
            "maturity": dict(sorted(maturity_counts.items())),
            "enabled_state": dict(sorted(enabled_counts.items())),
            "policy_candidates_stable_or_incubating_enabled": configured_candidates,
            "review_hold_count": held_candidates,
            "candidates_after_review_holds": configured_candidates - held_candidates,
            "eligible_after_deterministic_screens": eligible_candidates,
            "eligible_records_held": held_eligible_candidates,
            "eligible_after_review_holds": eligible_candidates - held_eligible_candidates,
            "review_holds_by_reason": dict(sorted(held_by_reason.items())),
            "deterministic_screen_rejections": dict(sorted(rejection_counts.items())),
        },
        "review_holds": {
            "enabled": apply_review_holds,
            "registered_rule_count": len(review_holds),
            "applied_rule_count": len(seen_hold_ids),
            "reports": review_reports,
        },
        "policy": {
            "included_maturity": sorted(_ALLOWED_MATURITY),
            "excluded": [
                "sandbox and deprecated maturity levels",
                "disabled rules",
                "macros and lists (not question-answer detection records)",
                "archived application rules",
            ],
            "screens": [
                "required field and tag schema",
                "maximum rule text length",
                "literal IPv4, URL, and common-TLD hostname indicators",
                "secret patterns",
                "email-like PII patterns",
            ],
        },
        "limitations": [
            "Static source YAML inspection only; no Falco engine or event simulation was executed.",
            "Macros, lists, plugin requirements, and condition dependencies are not resolved.",
            "Upstream MITRE ATT&CK tags are not independently validated by this audit.",
            "Automated screens do not establish rule correctness, low false-positive rates, or human review.",
            "Lexical screens do not establish benchmark independence or source-text uniqueness.",
            "Only the four listed rule files were inspected; other repository content is outside this report.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--apply-review-holds", action="store_true")
    parser.add_argument("--review-holds-config", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = audit_archive(
        args.archive,
        args.sha256,
        args.revision,
        apply_review_holds=args.apply_review_holds,
        review_holds_config=args.review_holds_config,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        "audited Falco rules archive: "
        f"{sum(report['counts']['detection_rules_in_audited_files'].values())} rules in "
        f"{len(report['selected_files'])} pinned files; "
        f"{report['counts']['eligible_after_deterministic_screens']} eligible; report {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
