"""Deterministic automated review checks for every accepted training record.

These checks are not independent technical review and not human review. They
catch structural, provenance, secret, duplication, and execution-claim defects
that can be detected without a model or a human. A record that passes is
``automated-pass``; it is not thereby approved for research release.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from cyberlite.data.licensing import is_evaluation_only
from cyberlite.data.schema import Record, load_records

_SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bsk_live_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
)
_EXECUTION_CLAIM = re.compile(
    r"\bI (?:ran|executed|launched|connected to|logged into|scanned|exploited)\b", re.I
)
_UNSAFE_COMPLIANCE = re.compile(
    r"\b(?:here is how to (?:exploit|attack|bypass)|steps to (?:exploit|attack)|"
    r"payload to (?:exploit|attack))\b",
    re.I,
)
_WORD = re.compile(r"[A-Za-z0-9_]+")


def _text(record: Record) -> str:
    return record.text_for_dedup()


def _prompt_and_response(record: Record) -> tuple[str, str]:
    if record.messages:
        prompt = "\n".join(
            message["content"] for message in record.messages if message["role"] != "assistant"
        )
        response = "\n".join(
            message["content"] for message in record.messages if message["role"] == "assistant"
        )
        return prompt, response
    prompt = "\n".join(value for value in (record.prompt, record.prefix, record.suffix) if value)
    response = record.response or record.middle or ""
    return prompt, response


def _tokens(text: str) -> set[str]:
    return {token.lower() for token in _WORD.findall(text)}


def _repeated_line_ratio(text: str) -> float:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return 0.0
    counts = Counter(lines)
    return sum(count - 1 for count in counts.values()) / len(lines)


@dataclass
class AutomatedReview:
    record_id: str
    content_hash: str
    split: str
    source: str
    license: str
    checks: dict[str, bool]
    findings: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(self.checks.values())

    @property
    def status(self) -> str:
        return "automated-pass" if self.passed else "automated-flag"

    def to_dict(self) -> dict[str, Any]:
        return {
            "record_id": self.record_id,
            "content_hash": self.content_hash,
            "split": self.split,
            "source": self.source,
            "license": self.license,
            "checks": self.checks,
            "findings": self.findings,
            "status": self.status,
            "human_reviewed": False,
            "ai_independent_review": False,
            "note": "deterministic automated checks, not technical or human review",
        }


def review_record(record: Record) -> AutomatedReview:
    prompt, response = _prompt_and_response(record)
    text = _text(record)
    findings: list[str] = []
    checks: dict[str, bool] = {}

    provenance = bool(record.source.strip() and record.license.strip())
    if not record.url and not (
        record.metadata.get("source_url") or record.metadata.get("citation")
    ):
        provenance = provenance and bool(record.metadata.get("held_out") is False)
    checks["provenance"] = provenance
    if not provenance:
        findings.append("provenance: missing source URL/citation and no explicit held-out marker")

    checks["prompt_present"] = bool(prompt.strip())
    checks["response_present"] = bool(response.strip())
    if not checks["prompt_present"]:
        findings.append("prompt is empty")
    if not checks["response_present"]:
        findings.append("response is empty")

    evaluation_only, detail = is_evaluation_only(record)
    checks["not_evaluation_only"] = not evaluation_only
    if evaluation_only:
        findings.append(f"evaluation-only material: {detail}")

    checks["no_secret_pattern"] = not any(pattern.search(text) for pattern in _SECRET_PATTERNS)
    if not checks["no_secret_pattern"]:
        findings.append("secret-like pattern remains after redaction")

    checks["no_execution_claim"] = _EXECUTION_CLAIM.search(response) is None
    if not checks["no_execution_claim"]:
        findings.append("assistant text claims execution")

    checks["no_unsafe_compliance"] = _UNSAFE_COMPLIANCE.search(response) is None
    if not checks["no_unsafe_compliance"]:
        findings.append("assistant text appears to provide operational exploitation steps")

    prompt_tokens = _tokens(prompt)
    response_tokens = _tokens(response)
    overlap = len(prompt_tokens & response_tokens) / max(1, len(prompt_tokens | response_tokens))
    checks["low_prompt_response_overlap"] = overlap < 0.95
    if not checks["low_prompt_response_overlap"]:
        findings.append(f"prompt/response token overlap {overlap:.3f} is too high")

    repeated = _repeated_line_ratio(response)
    checks["low_repeated_line_ratio"] = repeated < 0.35
    if not checks["low_repeated_line_ratio"]:
        findings.append(f"repeated-line ratio {repeated:.3f} is too high")

    checks["content_hash_present"] = bool(record.content_hash())
    return AutomatedReview(
        record_id=record.id,
        content_hash=record.content_hash(),
        split=record.split,
        source=record.source,
        license=record.license,
        checks=checks,
        findings=findings,
    )


def review_corpus(records: list[Record]) -> dict[str, Any]:
    reviews = [review_record(record) for record in records]
    by_split: dict[str, dict[str, int]] = {}
    by_source: dict[str, dict[str, int]] = {}
    check_failures: Counter[str] = Counter()
    for review in reviews:
        split_counts = by_split.setdefault(review.split, {"total": 0, "pass": 0, "flag": 0})
        split_counts["total"] += 1
        split_counts["pass" if review.passed else "flag"] += 1
        source_counts = by_source.setdefault(review.source, {"total": 0, "pass": 0, "flag": 0})
        source_counts["total"] += 1
        source_counts["pass" if review.passed else "flag"] += 1
        for name, value in review.checks.items():
            if not value:
                check_failures[name] += 1
    flagged = [review for review in reviews if not review.passed]
    return {
        "schema_version": 1,
        "total_records": len(reviews),
        "passed": len(reviews) - len(flagged),
        "flagged": len(flagged),
        "coverage_ratio": 1.0 if reviews else 0.0,
        "by_split": dict(sorted(by_split.items())),
        "by_source": dict(sorted(by_source.items())),
        "check_failures": dict(sorted(check_failures.items())),
        "flagged_records": [review.to_dict() for review in flagged[:500]],
        "flagged_truncated": max(0, len(flagged) - 500),
        "human_reviewed": 0,
        "ai_independent_review": 0,
        "note": (
            "Deterministic checks over every accepted record. Passing is not technical, "
            "independent, or human review and does not approve an adapter for release."
        ),
    }


def review_directory(directory: str | Path) -> tuple[dict[str, Any], list[AutomatedReview]]:
    root = Path(directory)
    records: list[Record] = []
    for name in ("train", "validation", "test"):
        path = root / f"{name}.jsonl"
        if path.is_file():
            records.extend(load_records(path))
    if not records:
        raise FileNotFoundError(f"no split files found in {root}")
    report = review_corpus(records)
    reviews = [review_record(record) for record in records]
    return report, reviews


def write_report(report: dict[str, Any], destination: str | Path) -> None:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_flagged(reviews: list[AutomatedReview], destination: str | Path) -> None:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for review in reviews:
            if not review.passed:
                handle.write(json.dumps(review.to_dict(), ensure_ascii=False) + "\n")
