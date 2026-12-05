from __future__ import annotations

import json
from pathlib import Path

from cyberlite.data.review import aggregate, load_review
from cyberlite.data.schema import Record, load_records, write_jsonl
from scripts.apply_reviews import main as apply_reviews


def _scores(value: float = 9.5) -> dict[str, float]:
    keys = (
        "technical_accuracy",
        "source_grounding",
        "completeness",
        "relevance",
        "clarity",
        "practical_usefulness",
        "originality_diversity",
        "small_model_suitability",
    )
    return {key: value for key in keys}


def _write(tmp_path: Path, name: str, reviewer: str, decision: str = "accept", score=9.5) -> Path:
    payload = {
        "reviewer": reviewer,
        "review_type": "technical",
        "artifact": "synthesis-calibration",
        "dataset_version": "v1",
        "items": [
            {
                "record_id": "rec-1",
                "scores": _scores(score),
                "findings": ["verified against primary documentation"]
                if decision == "accept"
                else ["wrong default value"],
                "decision": decision,
            }
        ],
    }
    path = tmp_path / name
    path.write_text(json.dumps(payload))
    return path


def test_accept_threshold(tmp_path: Path) -> None:
    ledger = load_review(_write(tmp_path, "d.json", "agent-D"))
    assert ledger.items[0].accepted


def test_low_technical_score_rejected(tmp_path: Path) -> None:
    payload = json.loads(_write(tmp_path, "d.json", "agent-D").read_text())
    payload["items"][0]["scores"]["technical_accuracy"] = 8.0
    path = tmp_path / "low.json"
    path.write_text(json.dumps(payload))
    ledger = load_review(path)
    assert not ledger.items[0].accepted


def test_revise_needs_finding(tmp_path: Path) -> None:
    payload = json.loads(_write(tmp_path, "d.json", "agent-D", decision="revise").read_text())
    payload["items"][0]["findings"] = []
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(payload))
    try:
        load_review(path)
    except ValueError as exc:
        assert "finding" in str(exc)
    else:
        raise AssertionError("expected a validation error")


def test_disagreement_and_quarantine(tmp_path: Path) -> None:
    first = load_review(_write(tmp_path, "d.json", "agent-D", "accept", 9.5))
    second = load_review(_write(tmp_path, "e.json", "agent-E", "quarantine", 7.0))
    grouped, summary = aggregate([first, second])
    assert grouped["rec-1"].decision == "quarantine"
    assert grouped["rec-1"].disagreements
    assert summary["disagreement_rate"] == 1.0


def test_missing_rubric_dimension_rejected(tmp_path: Path) -> None:
    payload = json.loads(_write(tmp_path, "d.json", "agent-D").read_text())
    del payload["items"][0]["scores"]["clarity"]
    path = tmp_path / "missing.json"
    path.write_text(json.dumps(payload))
    try:
        load_review(path)
    except ValueError as exc:
        assert "missing scores" in str(exc)
    else:
        raise AssertionError("expected a validation error")


def test_apply_binds_actual_text_and_reports_only_eligible_reviews(tmp_path: Path) -> None:
    splits = tmp_path / "splits"
    reviews = tmp_path / "reviews"
    manifest = tmp_path / "manifest"
    splits.mkdir()
    reviews.mkdir()
    record = Record(
        id="rec-1", source="example", license="CC0-1.0", prompt="Question?", response="Answer."
    )
    old_hash = record.content_hash()
    record.response = "Changed answer."
    record.metadata = {"content_hash": old_hash, "authoring_agent": "author"}
    write_jsonl([record], splits / "train.jsonl")
    for name, reviewer, decision, content_hash in (
        ("stale", "reviewer-old", "quarantine", old_hash),
        ("valid", "reviewer-new", "accept", record.content_hash()),
        ("self", "author", "accept", record.content_hash()),
    ):
        path = _write(reviews, f"{name}.json", reviewer, decision)
        payload = json.loads(path.read_text())
        payload["items"][0]["content_hash"] = content_hash
        path.write_text(json.dumps(payload))

    assert (
        apply_reviews(
            [
                "--splits-dir",
                str(splits),
                "--manifest-dir",
                str(manifest),
                "--reviews-dir",
                str(reviews),
            ]
        )
        == 0
    )
    report = json.loads((manifest / "review_report.json").read_text())
    assert report["applied"]["reviewed_records"] == 1
    assert report["applied"]["quarantined_records"] == 0
    assert report["applied"]["stale_review_records"] == 1
    assert report["applied"]["independence_warnings"] == ["rec-1"]
    assert report["summary"]["reviews"] == 1
    assert report["summary"]["disagreement_rate"] == 0
    assert report["decisions"] == {"accept": 1}

    # A matching metadata hash must not make an old acceptance valid.
    (reviews / "valid.json").unlink()
    (reviews / "self.json").unlink()
    stale_path = reviews / "stale.json"
    stale_payload = json.loads(stale_path.read_text())
    stale_payload["items"][0]["decision"] = "accept"
    stale_path.write_text(json.dumps(stale_payload))
    assert (
        apply_reviews(
            [
                "--splits-dir",
                str(splits),
                "--manifest-dir",
                str(manifest),
                "--reviews-dir",
                str(reviews),
            ]
        )
        == 0
    )
    report = json.loads((manifest / "review_report.json").read_text())
    assert report["applied"]["reviewed_records"] == 0
    assert report["summary"]["reviews"] == 0

    # A negative self-review remains a conservative reason to quarantine.
    self_path = _write(reviews, "self-negative.json", "author", "revise")
    self_payload = json.loads(self_path.read_text())
    self_payload["items"][0]["content_hash"] = record.content_hash()
    self_path.write_text(json.dumps(self_payload))
    assert (
        apply_reviews(
            [
                "--splits-dir",
                str(splits),
                "--manifest-dir",
                str(manifest),
                "--reviews-dir",
                str(reviews),
            ]
        )
        == 0
    )
    report = json.loads((manifest / "review_report.json").read_text())
    assert report["applied"]["quarantined_records"] == 1
    assert report["decisions"] == {"revise": 1}

    # Applying a valid independent acceptance also repairs stale stored metadata.
    self_path.unlink()
    stale_path.unlink()
    valid_path = _write(reviews, "valid.json", "reviewer-new")
    valid_payload = json.loads(valid_path.read_text())
    valid_payload["items"][0]["content_hash"] = record.content_hash()
    valid_path.write_text(json.dumps(valid_payload))
    (manifest / "manifest.json").write_text(json.dumps({"dataset_version": "v1"}))
    assert (
        apply_reviews(
            [
                "--splits-dir",
                str(splits),
                "--manifest-dir",
                str(manifest),
                "--reviews-dir",
                str(reviews),
                "--apply",
            ]
        )
        == 0
    )
    saved = load_records(splits / "train.jsonl")[0]
    assert saved.metadata["content_hash"] == saved.content_hash()
    assert saved.metadata["review_status"] == "ai-independently-reviewed"


def test_apply_rejects_duplicate_ids_across_splits(tmp_path: Path) -> None:
    import pytest

    splits = tmp_path / "splits"
    reviews = tmp_path / "reviews"
    splits.mkdir()
    reviews.mkdir()
    record = Record(id="rec-1", source="example", license="CC0-1.0", prompt="Q", response="A")
    write_jsonl([record], splits / "train.jsonl")
    write_jsonl([record], splits / "test.jsonl")
    _write(reviews, "review.json", "reviewer")
    with pytest.raises(SystemExit, match="duplicate record id"):
        apply_reviews(
            [
                "--splits-dir",
                str(splits),
                "--manifest-dir",
                str(tmp_path / "manifest"),
                "--reviews-dir",
                str(reviews),
            ]
        )
