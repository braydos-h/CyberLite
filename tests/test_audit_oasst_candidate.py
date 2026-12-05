"""Candidate audit must detect holdout overlap without exporting message data."""

from pathlib import Path

import pytest
from cyberlite.data.schema import sha256_file
from scripts import audit_oasst_candidate


def test_candidate_audit_counts_overlap_without_text(tmp_path: Path, monkeypatch) -> None:
    pa = pytest.importorskip("pyarrow")
    pq = pytest.importorskip("pyarrow.parquet")
    common = {
        "parent_id": None,
        "text": "Private-looking sample",
        "role": "prompter",
        "lang": "en",
        "review_result": True,
        "deleted": False,
        "synthetic": False,
        "labels": {"name": ["pii"], "value": [0.5], "count": [2]},
    }
    paths = [tmp_path / "train.parquet", tmp_path / "validation.parquet"]
    for index, path in enumerate(paths):
        pq.write_table(
            pa.Table.from_pylist(
                [{**common, "message_id": str(index), "message_tree_id": f"tree{index}"}]
            ),
            path,
        )
    monkeypatch.setattr(audit_oasst_candidate, "TRAIN_HASH", sha256_file(paths[0]))
    monkeypatch.setattr(audit_oasst_candidate, "VALIDATION_HASH", sha256_file(paths[1]))
    report = audit_oasst_candidate.audit(*paths)
    assert report["cross_split_normalized_text_overlap"] == 1
    assert report["cross_split_message_tree_id_overlap"] == 0
    assert report["upstream_label_counts"]["pii"]["value_above_zero"] == 1
    assert "Private-looking sample" not in str(report)
    paths[0].write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="hash"):
        audit_oasst_candidate.audit(*paths)


def test_pair_screen_requires_both_positive_and_all_selected_labels(
    tmp_path: Path, monkeypatch
) -> None:
    pa = pytest.importorskip("pyarrow")
    pq = pytest.importorskip("pyarrow.parquet")
    labels = {
        "name": ["pii", "not_appropriate", "hate_speech", "sexual_content"],
        "value": [0.0, 0.0, 0.0, 0.0],
        "count": [1, 1, 1, 1],
    }
    common = {
        "lang": "en",
        "review_result": True,
        "deleted": False,
        "synthetic": False,
        "labels": labels,
    }
    train = tmp_path / "train.parquet"
    val = tmp_path / "validation.parquet"
    pq.write_table(
        pa.Table.from_pylist(
            [
                {
                    **common,
                    "message_id": "p",
                    "parent_id": None,
                    "message_tree_id": "t",
                    "text": "question",
                    "role": "prompter",
                },
                {
                    **common,
                    "message_id": "a",
                    "parent_id": "p",
                    "message_tree_id": "t",
                    "text": "answer",
                    "role": "assistant",
                },
                {
                    **common,
                    "message_id": "b",
                    "parent_id": "p",
                    "message_tree_id": "t",
                    "text": "unsafe",
                    "role": "assistant",
                    "review_result": False,
                },
            ]
        ),
        train,
    )
    pq.write_table(
        pa.Table.from_pylist(
            [
                {
                    **common,
                    "message_id": "v",
                    "parent_id": None,
                    "message_tree_id": "v",
                    "text": "other",
                    "role": "prompter",
                }
            ]
        ),
        val,
    )
    monkeypatch.setattr(audit_oasst_candidate, "TRAIN_HASH", sha256_file(train))
    monkeypatch.setattr(audit_oasst_candidate, "VALIDATION_HASH", sha256_file(val))
    counts = audit_oasst_candidate.audit(train, val)["preliminary_pair_counts"]
    assert counts["english_pairs"] == 2
    assert counts["both_reviewed_positive_and_not_deleted"] == 1
    assert counts["both_zero_selected_labels"] == 1
