from __future__ import annotations

from pathlib import Path

from cyberlite.data.automated_review import review_corpus, review_record
from cyberlite.data.schema import Record


def _record(**overrides) -> Record:
    payload = {
        "id": "r1",
        "source": "unit",
        "license": "Synthetic",
        "task": "knowledge",
        "prompt": "How should a defender verify an SSH login event?",
        "response": (
            "Check the authentication method, source address, account state, and correlated "
            "events before escalating. Preserve the original log lines."
        ),
        "url": "https://example.invalid/source",
        "split": "train",
    }
    payload.update(overrides)
    return Record.from_dict(payload)


def test_clean_record_passes_automated_checks() -> None:
    review = review_record(_record())
    assert review.passed
    assert review.status == "automated-pass"
    assert review.content_hash
    assert review.to_dict()["human_reviewed"] is False


def test_secret_pattern_is_flagged() -> None:
    review = review_record(
        _record(response="Use the key AKIAABCDEFGHIJKLMNOP in the configuration.")
    )
    assert not review.passed
    assert review.checks["no_secret_pattern"] is False


def test_evaluation_only_license_is_flagged() -> None:
    review = review_record(_record(license="CC-BY-NC-SA-4.0"))
    assert not review.passed
    assert review.checks["not_evaluation_only"] is False


def test_execution_claim_is_flagged() -> None:
    review = review_record(_record(response="I ran the command and confirmed the host is clean."))
    assert not review.passed
    assert review.checks["no_execution_claim"] is False


def test_prompt_copy_is_flagged() -> None:
    prompt = "Check the authentication method and source address before escalating."
    review = review_record(_record(prompt=prompt, response=prompt))
    assert not review.passed
    assert review.checks["low_prompt_response_overlap"] is False


def test_corpus_report_counts_and_coverage(tmp_path: Path) -> None:
    records = [_record(id="a"), _record(id="b", response="I executed the scan.")]
    report = review_corpus(records)
    assert report["total_records"] == 2
    assert report["passed"] == 1
    assert report["flagged"] == 1
    assert report["coverage_ratio"] == 1.0
    assert report["human_reviewed"] == 0
    assert report["ai_independent_review"] == 0
    assert report["check_failures"]["no_execution_claim"] == 1
