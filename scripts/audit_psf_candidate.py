#!/usr/bin/env python3
"""Produce a count-only audit of a pinned PSF advisory archive.

The script reads JSON metadata without extracting files or executing content.
It emits hashes and aggregate field statistics only; advisory text and
contact strings are never copied to the report.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import tarfile
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_REVISION = "888015b3259f27b08439109e29c6ea8d2eaf0c8a"
EXPECTED_ADVISORIES = 199
ADVISORY_RE = re.compile(r"PSF-\d{4}-\d+\.json\Z")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
ALIAS_RE = re.compile(
    r"(?:CVE-\d{4}-\d{4,}|GHSA-[23456789cfghjmpqrvwx]{4}"
    r"(?:-[23456789cfghjmpqrvwx]{4}){2})\Z"
)


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def audit_archive(
    archive_path: Path,
    *,
    expected_sha256: str,
    expected_count: int = EXPECTED_ADVISORIES,
) -> dict[str, Any]:
    """Verify archive identity and report aggregate advisory metadata."""
    archive_bytes = archive_path.read_bytes()
    archive_sha256 = _sha256(archive_bytes)
    if archive_sha256 != expected_sha256:
        raise ValueError("PSF archive SHA-256 does not match the pinned value")

    product_counts: Counter[str] = Counter()
    alias_prefixes: Counter[str] = Counter()
    missing_fields: Counter[str] = Counter()
    detail_lengths: list[int] = []
    records_with_email = 0
    withdrawn_records = 0
    invalid_aliases = 0
    parsed_count = 0
    archive_content_bytes = 0
    advisory_hashes: Counter[str] = Counter()
    license_hash = ""
    readme_hash = ""
    license_bytes = 0
    readme_bytes = 0
    unsafe_members: list[str] = []
    parse_errors = 0

    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive.getmembers():
            member_path = PurePosixPath(member.name)
            if (
                member_path.is_absolute()
                or ".." in member_path.parts
                or member.issym()
                or member.islnk()
                or not (member.isfile() or member.isdir())
            ):
                unsafe_members.append("unsafe_member_present")
                continue
            if not member.isfile():
                continue
            if member.size > 2_000_000:
                unsafe_members.append("member_exceeds_size_cap")
                continue
            extracted = archive.extractfile(member)
            if extracted is None:
                parse_errors += 1
                continue
            content = extracted.read()
            archive_content_bytes += len(content)
            parts = member_path.parts
            if member_path.name == "LICENSE":
                license_hash = _sha256(content)
                license_bytes = len(content)
            elif member_path.name == "README.md":
                readme_hash = _sha256(content)
                readme_bytes = len(content)

            if (
                "advisories" not in parts
                or len(parts) < 3
                or parts[-3] != "advisories"
                or parts[-2] != "python"
                or not ADVISORY_RE.fullmatch(parts[-1])
            ):
                continue
            product_counts[parts[-2]] += 1
            try:
                payload = json.loads(content)
            except (UnicodeDecodeError, json.JSONDecodeError):
                parse_errors += 1
                continue
            if not isinstance(payload, dict):
                parse_errors += 1
                continue
            parsed_count += 1
            advisory_hashes[_sha256(content)] += 1
            for key in ("id", "details", "published", "modified", "affected"):
                if key not in payload:
                    missing_fields[key] += 1
            details = payload.get("details")
            if isinstance(details, str):
                detail_lengths.append(len(details))
            summary = payload.get("summary")
            if not isinstance(summary, str) or not summary.strip():
                missing_fields["summary"] += 1
            if payload.get("withdrawn"):
                withdrawn_records += 1
            if EMAIL_RE.search(content.decode("utf-8", errors="replace")):
                records_with_email += 1
            aliases = payload.get("aliases", [])
            if not isinstance(aliases, list):
                invalid_aliases += 1
                continue
            for alias in aliases:
                if not isinstance(alias, str) or not ALIAS_RE.fullmatch(alias):
                    invalid_aliases += 1
                else:
                    alias_prefixes[alias.split("-", 1)[0]] += 1

    if parsed_count != expected_count:
        raise ValueError(
            f"PSF advisory count changed: expected {expected_count}, found {parsed_count}"
        )
    if unsafe_members:
        raise ValueError("PSF archive contains an unsafe or oversized member")
    if parse_errors:
        raise ValueError("PSF archive contains malformed advisory JSON")
    if not license_hash or not readme_hash:
        raise ValueError("PSF archive is missing its license or README evidence")
    ordered_lengths = sorted(detail_lengths)

    def percentile(fraction: float) -> int:
        if not ordered_lengths:
            return 0
        index = round((len(ordered_lengths) - 1) * fraction)
        return ordered_lengths[index]

    return {
        "schema_version": 1,
        "source": "psf_advisory_database_candidate",
        "source_revision": EXPECTED_REVISION,
        "license": "CC-BY-4.0",
        "archive_sha256": archive_sha256,
        "archive_bytes": len(archive_bytes),
        "archive_content_bytes": archive_content_bytes,
        "license_sha256": license_hash,
        "license_bytes": license_bytes,
        "readme_sha256": readme_hash,
        "readme_bytes": readme_bytes,
        "advisory_files": parsed_count,
        "product_directory_counts": dict(sorted(product_counts.items())),
        "duplicate_file_hashes": sum(count - 1 for count in advisory_hashes.values() if count > 1),
        "withdrawn_records": withdrawn_records,
        "missing_fields": dict(sorted(missing_fields.items())),
        "alias_prefix_counts": dict(sorted(alias_prefixes.items())),
        "invalid_aliases": invalid_aliases,
        "records_with_email_shaped_strings": records_with_email,
        "details_characters": {
            "records": len(ordered_lengths),
            "p50": percentile(0.50),
            "p90": percentile(0.90),
            "maximum": max(ordered_lengths, default=0),
        },
        "privacy_note": "Count only; contact values and source text are not emitted.",
        "provenance_note": (
            "The upstream README says historical advisory records were converted from CVE records; "
            "overlap and downstream rights require separate review."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive",
        type=Path,
        default=ROOT / "data/cache/archives/psf-advisory-database-888015b.tar.gz",
    )
    parser.add_argument(
        "--sha256",
        default="5c67064e207c59f4abcd751dff7d83173340fc6807adf5b4bc84ce4ff6931180",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "docs/reports/psf-advisory-source-audit-v1.json",
    )
    args = parser.parse_args()
    report = audit_archive(args.archive, expected_sha256=args.sha256)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"advisories={report['advisory_files']} email-shaped-records="
        f"{report['records_with_email_shaped_strings']} archive={report['archive_sha256']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
