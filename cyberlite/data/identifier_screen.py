"""Conservative exact CVE identifier screening against held-out material."""

from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from cyberlite.data.schema import Record

_CVE = re.compile(r"\bCVE-\d{4}-\d{4,}\b", re.IGNORECASE)


def _strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from _strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from _strings(child)


def _identifiers(value: Any) -> set[str]:
    result: set[str] = set()
    for text in _strings(value):
        normalized = "".join(
            "-" if unicodedata.category(char) == "Pd" else char
            for char in unicodedata.normalize("NFKC", text)
        )
        result.update(match.upper() for match in _CVE.findall(normalized))
    return result


def screen_cve_identifiers(
    records: list[Record],
    evaluation_files: list[str],
) -> tuple[list[Record], int, int]:
    """Remove whole groups matching any held-out CVE, returning counts only.

    No benchmark identifiers, matched record IDs, or source text are returned.
    Parse all JSON values, including nested metadata; malformed JSON fails closed.
    """
    held_out: set[str] = set()
    for filename in evaluation_files:
        text = Path(filename).read_text(encoding="utf-8")
        try:
            payloads = [json.loads(text)]
        except json.JSONDecodeError:
            payloads = [json.loads(line) for line in text.splitlines() if line.strip()]
        for payload in payloads:
            held_out.update(_identifiers(payload))
    matching = [record for record in records if _identifiers(record.to_dict()) & held_out]
    groups = {str(record.metadata.get("group") or record.id) for record in matching}
    kept = [r for r in records if str(r.metadata.get("group") or r.id) not in groups]
    return kept, len(matching), len(records) - len(kept)


def quarantine_cross_split_cves(
    splits: dict[str, list[Record]],
) -> tuple[dict[str, list[Record]], int, int]:
    """Quarantine groups sharing CVEs across splits, returning counts only.

    Preserve test, then validation, then train. Every training-text and metadata
    field is scanned. Only accepted higher-priority groups contribute IDs, and
    matches within a single split are allowed. No identifiers are returned.
    """
    seen: set[str] = set()
    kept: dict[str, list[Record]] = {}
    direct_count = 0
    removed_count = 0
    for split in ("test", "validation", "train"):
        records = splits.get(split, [])
        identifiers = [(_identifiers(record.to_dict()), record) for record in records]
        matching = [(ids, record) for ids, record in identifiers if ids & seen]
        direct_count += len(matching)
        groups = {str(record.metadata.get("group") or record.id) for _, record in matching}
        remaining = [
            (ids, record)
            for ids, record in identifiers
            if str(record.metadata.get("group") or record.id) not in groups
        ]
        removed_count += len(records) - len(remaining)
        kept[split] = [record for _, record in remaining]
        for ids, _ in remaining:
            seen.update(ids)
    return kept, direct_count, removed_count
