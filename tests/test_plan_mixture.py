"""Mixture reporting must distinguish absent token counts from zero tokens."""

import json
from pathlib import Path

from scripts.plan_mixture import main


def test_train_token_shares_and_missing_counts(tmp_path: Path) -> None:
    split_dir = tmp_path / "splits"
    split_dir.mkdir()
    records = [
        {
            "id": "a",
            "source": "one",
            "license": "MIT",
            "prompt": "p",
            "response": "r",
            "metadata": {"task_family": "f", "domain": "d", "token_count": 10},
        },
        {
            "id": "b",
            "source": "two",
            "license": "MIT",
            "prompt": "p",
            "response": "s",
            "metadata": {"task_family": "g", "domain": "e"},
        },
        {
            "id": "c",
            "source": "two",
            "license": "MIT",
            "prompt": "p",
            "response": "t",
            "metadata": {"task_family": "g", "domain": "e", "token_count": 30},
        },
    ]
    (split_dir / "train.jsonl").write_text("\n".join(map(json.dumps, records)) + "\n")
    (split_dir / "test.jsonl").write_text(json.dumps(records[0]) + "\n")
    config = tmp_path / "mix.yaml"
    config.write_text("{}\n")
    out = tmp_path / "plan.json"
    assert (
        main(
            [
                "--splits-dir",
                str(split_dir),
                "--config",
                str(config),
                "--out",
                str(out),
                "--split",
                "train",
            ]
        )
        == 0
    )
    report = json.loads(out.read_text())
    assert report["records"] == 3
    assert report["token_coverage"] == {
        "records_with_positive_count": 2,
        "records_missing_or_invalid": 1,
        "complete": False,
    }
    assert report["recorded_tokens"] == 40
    assert report["token_shares_by_source"] == {"one": 0.25, "two": 0.75}
    assert report["token_shares_by_domain"] == {"d": 0.25, "e": 0.75}
