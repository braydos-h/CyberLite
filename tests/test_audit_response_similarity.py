"""A bounded response audit counts lexical pairs without exporting text."""

import json
from pathlib import Path

from cyberlite.data.schema import Record, write_jsonl
from scripts.audit_response_similarity import main


def test_response_similarity_counts_pairs(tmp_path: Path) -> None:
    data = tmp_path / "train.jsonl"
    answer = "one two three four five six seven eight"
    write_jsonl(
        [
            Record(
                id=str(i), source="unit", license="Synthetic", prompt=f"prompt {i}", response=answer
            )
            for i in range(2)
        ],
        data,
    )
    out = tmp_path / "out.json"
    assert main(["--input", str(data), "--out", str(out)]) == 0
    report = json.loads(out.read_text())
    assert report["possible_pairs"] == 1
    assert report["response_five_shingle_jaccard_pair_counts"]["exact"] == 1
    assert answer not in out.read_text()
