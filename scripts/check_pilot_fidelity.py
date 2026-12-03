#!/usr/bin/env python
"""Check selected source fields occur in source-derived training records.

This is a literal field-presence diagnostic, not a technical, human, privacy,
license, or contamination review. It does not read validation or test records.
"""

from __future__ import annotations

import argparse
import json
import unicodedata
from pathlib import Path
from typing import Any

from cyberlite.data.schema import load_records, sha256_file


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).split())


def catalog_index(payload: dict[str, Any], kind: str) -> dict[str, dict[str, Any]]:
    if kind == "kev":
        return {entry["cveID"]: entry for entry in payload["vulnerabilities"]}
    result: dict[str, dict[str, Any]] = {}

    def visit(control: dict[str, Any]) -> None:
        result[control["id"]] = control
        for child in control.get("controls", []):
            visit(child)

    for group in payload["catalog"]["groups"]:
        for control in group.get("controls", []):
            visit(control)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("kev", "nist"), required=True)
    parser.add_argument("--catalog", required=True)
    parser.add_argument("--train", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    output = Path(args.out)
    if output.exists():
        raise SystemExit("report already exists")
    payload = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
    index = catalog_index(payload, args.kind)
    records = load_records(args.train)
    if not records or any(record.split != "train" for record in records):
        raise SystemExit("input must be a non-empty training split")
    matched = missing_source = missing_fields = 0
    for record in records:
        meta = record.metadata
        key = meta.get("cve_id") if args.kind == "kev" else meta.get("control_id")
        entry = index.get(str(key))
        if entry is None:
            missing_source += 1
            continue
        response = normalize(record.response or "")
        prompt = normalize(record.prompt or "")
        if args.kind == "kev":
            values = [
                str(entry.get(key, ""))
                for key in (
                    "vendorProject",
                    "product",
                    "shortDescription",
                    "dateAdded",
                    "knownRansomwareCampaignUse",
                )
            ]
            matches = all(value and normalize(value) in response for value in values)
        else:
            label = str(meta.get("control_label") or "")
            labels = [
                str(p.get("value", ""))
                for p in entry.get("props", [])
                if p.get("name") == "label" and not p.get("class")
            ]
            prose = [
                str(p.get("prose", ""))
                for p in entry.get("parts", [])
                if p.get("name") == "guidance"
            ]
            matches = bool(
                label
                and label in labels
                and label in prompt
                and prose
                and any(normalize(p) in response for p in prose if p)
            )
        if matches:
            matched += 1
        else:
            missing_fields += 1
    report = {
        "kind": args.kind,
        "catalog_sha256": sha256_file(args.catalog),
        "train_sha256": sha256_file(args.train),
        "records": len(records),
        "all_selected_fields_present": matched,
        "missing_source_entry": missing_source,
        "field_mismatch": missing_fields,
        "limitations": "NFKC and whitespace-normalized literal field presence only; does not verify technical correctness, completeness, dates, source rights, privacy, leakage, or human review. Mismatches may reflect normalization or redaction.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"checked {len(records)} train records: {matched} field matches, {missing_fields} mismatches, {missing_source} missing entries"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
