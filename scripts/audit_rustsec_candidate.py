#!/usr/bin/env python
"""Count-only provenance and content-risk audit for a pinned RustSec snapshot."""

from __future__ import annotations

import argparse
import json
import re
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any

from cyberlite.data.cleaning import contains_pii_like, find_secrets
from cyberlite.data.schema import load_records, sha256_file

_FRONT_MATTER = re.compile(r"\A```toml\s*(.*?)```\s*", re.DOTALL)
_CVE = re.compile(r"\bCVE-\d{4}-\d{4,}\b", re.IGNORECASE)
_GHSA = re.compile(r"\bGHSA-[0-9A-Za-z]{4}-[0-9A-Za-z]{4}-[0-9A-Za-z]{4}\b", re.IGNORECASE)
_GHSA_URL = re.compile(
    r"\Ahttps://github\.com/(?:advisories/GHSA-[0-9A-Za-z-]+|[^/?#]+/[^/?#]+/security/advisories/GHSA-[0-9A-Za-z-]+)/?\Z",
    re.IGNORECASE,
)


def _front_matter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    match = _FRONT_MATTER.match(text)
    if match is None:
        raise ValueError(f"missing RustSec TOML front matter: {path.name}")
    payload = tomllib.loads(match.group(1))
    advisory = payload.get("advisory")
    if not isinstance(advisory, dict) or not advisory.get("id"):
        raise ValueError(f"missing RustSec advisory ID: {path.name}")
    return payload, text[match.end() :]


def _string_values(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [item for item in value if isinstance(item, str)]
    return []


def audit(
    archive: Path,
    source_dir: Path,
    expected_sha256: str,
    revision: str,
    compare_dirs: list[Path] | None = None,
) -> dict[str, Any]:
    observed = sha256_file(archive)
    if not expected_sha256 or observed != expected_sha256:
        raise ValueError("archive SHA-256 missing or mismatched")
    if (
        not revision
        or source_dir.name != f"advisory-db-{revision}"
        or not (source_dir / "LICENSE.txt").is_file()
    ):
        raise ValueError("source directory or pinned revision is invalid")
    files = sorted(source_dir.glob("crates/*/RUSTSEC-*.md"))
    if not files:
        raise ValueError("no RustSec advisory files found")

    licenses: Counter[str] = Counter()
    informational: Counter[str] = Counter()
    categories: Counter[str] = Counter()
    cc0_records_with_ghsa_alias = 0
    rustsec_ids: set[str] = set()
    cve_aliases: set[str] = set()
    ghsa_aliases: set[str] = set()
    direct_ghsa_urls = 0
    ghsa_reference_urls = 0
    ccby_ghsa_reference_urls = 0
    withdrawn = 0
    code_fenced = 0
    email_pattern = 0
    secret_pattern = 0
    malformed = 0
    body_word_count = 0

    for path in files:
        try:
            payload, body = _front_matter(path)
        except (ValueError, tomllib.TOMLDecodeError):
            malformed += 1
            continue
        advisory = payload["advisory"]
        identifier = str(advisory["id"])
        if identifier in rustsec_ids:
            raise ValueError("duplicate RustSec advisory ID")
        rustsec_ids.add(identifier)
        license_name = str(advisory.get("license", "CC0-1.0"))
        licenses[license_name] += 1
        aliases = _string_values(advisory.get("aliases"))
        cve_aliases.update(alias.upper() for alias in aliases if _CVE.fullmatch(alias))
        ghsa = {alias.upper() for alias in aliases if _GHSA.fullmatch(alias)}
        ghsa_aliases.update(ghsa)
        if license_name == "CC0-1.0" and ghsa:
            cc0_records_with_ghsa_alias += 1
        url = advisory.get("url")
        direct_ghsa_urls += (
            license_name == "CC-BY-4.0" and isinstance(url, str) and bool(_GHSA_URL.fullmatch(url))
        )
        references = _string_values(advisory.get("references"))
        has_ghsa_reference = any(_GHSA_URL.fullmatch(item) for item in references)
        ghsa_reference_urls += has_ghsa_reference
        ccby_ghsa_reference_urls += license_name == "CC-BY-4.0" and has_ghsa_reference
        withdrawn += bool(advisory.get("withdrawn"))
        informational_value = advisory.get("informational")
        if isinstance(informational_value, str):
            informational[informational_value] += 1
        categories.update(_string_values(advisory.get("categories")))
        code_fenced += "```" in body
        email_pattern += contains_pii_like(body)
        secret_pattern += bool(find_secrets(body))
        body_word_count += len(re.findall(r"\w+", body))

    if malformed:
        raise ValueError(f"{malformed} advisory files have invalid metadata")

    overlap: dict[str, Any] = {}
    for directory in compare_dirs or []:
        if not directory.is_dir():
            raise ValueError(f"missing comparison dataset: {directory}")
        local_cve: set[str] = set()
        local_ghsa: set[str] = set()
        records_by_split: dict[str, int] = {}
        for split in ("train", "validation", "test"):
            path = directory / f"{split}.jsonl"
            if not path.is_file():
                raise ValueError(f"missing comparison split: {path}")
            records = load_records(path)
            records_by_split[split] = len(records)
            for record in records:
                content = record.text_for_dedup() + json.dumps(record.metadata, sort_keys=True)
                local_cve.update(match.upper() for match in _CVE.findall(content))
                local_ghsa.update(match.upper() for match in _GHSA.findall(content))
        overlap[str(directory)] = {
            "split_records": records_by_split,
            "shared_cve_identifiers": len(cve_aliases & local_cve),
            "shared_ghsa_identifiers": len(ghsa_aliases & local_ghsa),
        }

    return {
        "source": {
            "homepage": "https://github.com/RustSec/advisory-db",
            "revision": revision,
            "archive_sha256": observed,
            "archive_bytes": archive.stat().st_size,
        },
        "advisories": {
            "files": len(files),
            "rustsec_identifiers": len(rustsec_ids),
            "license_counts": dict(sorted(licenses.items())),
            "cc0_records_with_ghsa_alias": cc0_records_with_ghsa_alias,
            "ccby_records_with_direct_ghsa_url": direct_ghsa_urls,
            "ccby_records_with_ghsa_reference_url": ccby_ghsa_reference_urls,
            "records_with_ghsa_reference_url": ghsa_reference_urls,
            "withdrawn": withdrawn,
            "informational_categories": dict(sorted(informational.items())),
            "vulnerability_categories": dict(sorted(categories.items())),
            "cve_aliases": len(cve_aliases),
            "ghsa_aliases": len(ghsa_aliases),
        },
        "content_risk_counts": {
            "records_with_code_fences": code_fenced,
            "records_with_email_pattern_in_body": email_pattern,
            "records_with_secret_pattern_in_body": secret_pattern,
            "body_word_count": body_word_count,
        },
        "local_identifier_overlap": overlap,
        "limitations": "Count-only audit; no advisory text or identifiers are exported. CC0/CC-BY lineage, source-owner training/redistribution interpretation, privacy, technical correctness, and content risk remain unresolved. Identifier overlap does not establish text duplication. No records are approved for training.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--source-dir", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--compare-dir", action="append", type=Path, default=[])
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit("report already exists")
    report = audit(args.archive, args.source_dir, args.sha256, args.revision, args.compare_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"counted {report['advisories']['files']} pinned RustSec advisories; none exported")


if __name__ == "__main__":
    main()
