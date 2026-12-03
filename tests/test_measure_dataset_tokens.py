"""Token reports require a pinned measured tokenizer and immutable output."""

import json
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, write_jsonl
from scripts import measure_dataset_tokens


class Counter:
    name = "fixture"

    def count(self, text: str) -> int:
        return len(text.split())


def test_report_is_bound_to_input_and_refuses_overwrite(tmp_path: Path, monkeypatch) -> None:
    source = tmp_path / "train.jsonl"
    write_jsonl(
        [
            Record(
                id="one", source="source", license="Synthetic", prompt="two words", response="one"
            )
        ],
        source,
    )
    monkeypatch.setattr(measure_dataset_tokens, "snapshot_download", lambda *a, **k: "/cache/abc")
    monkeypatch.setattr(
        measure_dataset_tokens,
        "load_token_counter",
        lambda *a, **k: (Counter(), {"estimated": False, "revision": "abc"}),
    )
    out = tmp_path / "report.json"
    args = ["--input", str(source), "--out", str(out), "--revision", "abc"]
    assert measure_dataset_tokens.main(args) == 0
    report = json.loads(out.read_text())
    assert report["total_tokens"] == 3
    assert report["tokens_by_source"] == {"source": 3}
    with pytest.raises(SystemExit, match="already exists"):
        measure_dataset_tokens.main(args)


def test_estimate_is_not_reported_as_measurement(tmp_path: Path, monkeypatch) -> None:
    source = tmp_path / "train.jsonl"
    write_jsonl(
        [Record(id="one", source="source", license="Synthetic", prompt="x", response="y")], source
    )
    monkeypatch.setattr(measure_dataset_tokens, "snapshot_download", lambda *a, **k: "/cache/abc")
    monkeypatch.setattr(
        measure_dataset_tokens,
        "load_token_counter",
        lambda *a, **k: (Counter(), {"estimated": True}),
    )
    with pytest.raises(SystemExit, match="not available"):
        measure_dataset_tokens.main(
            ["--input", str(source), "--out", str(tmp_path / "report.json"), "--revision", "abc"]
        )
