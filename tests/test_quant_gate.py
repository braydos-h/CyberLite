from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.inference.quant_gate import QuantizationGateError, evaluate_gate

ROOT = Path(__file__).resolve().parents[1]


def _summary(path: Path, accuracy: float) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"metrics": {"mcq": {"accuracy": accuracy}}}))
    return path


def test_q8_passes_and_q4_fails_on_committed_probe(tmp_path: Path) -> None:
    reference = ROOT / "results/e1-lora/probe/summary.json"
    q8 = ROOT / "results/e5-quant/gguf-q8-probe/summary.json"
    q4 = ROOT / "results/e5-quant/gguf-probe/summary.json"
    assert evaluate_gate(reference, q8).passed
    q4_result = evaluate_gate(reference, q4)
    assert not q4_result.passed
    assert q4_result.retention < 0.95


def test_absolute_drop_ceiling(tmp_path: Path) -> None:
    reference = _summary(tmp_path / "ref.json", 0.99)
    candidate = _summary(tmp_path / "cand.json", 0.96)
    result = evaluate_gate(
        reference,
        candidate,
        min_retention=0.95,
        max_absolute_drop=0.02,
    )
    assert not result.passed
    assert "absolute drop" in result.reason


def test_missing_task_fails_closed(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"metrics": {"generation": {"token_f1": 0.3}}}))
    with pytest.raises(QuantizationGateError, match="no task"):
        evaluate_gate(path, path)
