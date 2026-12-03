"""Exploratory screening must not export held-out conversation content."""

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import sha256_file
from scripts import screen_oasst_candidate


def test_validation_overlap_removes_whole_candidate_tree(tmp_path: Path, monkeypatch) -> None:
    pa = pytest.importorskip("pyarrow")
    pq = pytest.importorskip("pyarrow.parquet")
    labels = {
        "name": ["pii", "not_appropriate", "hate_speech", "sexual_content"],
        "value": [0.0] * 4,
        "count": [1] * 4,
    }
    common = {
        "lang": "en",
        "review_result": True,
        "deleted": False,
        "labels": labels,
        "message_tree_id": "tree",
    }
    train = tmp_path / "train.parquet"
    validation = tmp_path / "validation.parquet"
    pq.write_table(
        pa.Table.from_pylist(
            [
                {
                    **common,
                    "message_id": "p",
                    "parent_id": None,
                    "text": "question",
                    "role": "prompter",
                },
                {
                    **common,
                    "message_id": "a",
                    "parent_id": "p",
                    "text": "answer",
                    "role": "assistant",
                },
                {
                    **common,
                    "message_id": "b",
                    "parent_id": "p",
                    "text": "other",
                    "role": "assistant",
                },
            ]
        ),
        train,
    )
    pq.write_table(pa.Table.from_pylist([{"text": "answer"}]), validation)
    eval_dir = tmp_path / "eval"
    eval_dir.mkdir()
    (eval_dir / "eval.jsonl").write_text(
        json.dumps(
            {
                "question": "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen"
            }
        )
        + "\n"
    )
    monkeypatch.setattr(screen_oasst_candidate, "TRAIN_HASH", sha256_file(train))
    monkeypatch.setattr(screen_oasst_candidate, "VALIDATION_HASH", sha256_file(validation))
    out = tmp_path / "report.json"
    assert (
        screen_oasst_candidate.main(
            [
                "--train",
                str(train),
                "--validation",
                str(validation),
                "--eval-dir",
                str(eval_dir),
                "--out",
                str(out),
            ]
        )
        == 0
    )
    report = json.loads(out.read_text())
    assert report["counts"]["metadata_candidates"] == 2
    assert report["counts"]["removed_upstream_validation_tree"] == 2
    assert report["counts"]["remaining_after_heuristics"] == 0
    assert "question" not in out.read_text()
