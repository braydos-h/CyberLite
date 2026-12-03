"""Quality-regression gate for quantized deployment.

The gate compares a candidate quantized evaluation summary against a
full-precision reference on the same task. It enforces both a relative
retention floor and an absolute drop ceiling. It is deliberately a fail-closed
policy: an unreadable or mismatched summary is an error, not a pass.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class QuantizationGateError(ValueError):
    """The summaries cannot be compared."""


@dataclass
class GateResult:
    task: str
    reference_accuracy: float
    candidate_accuracy: float
    retention: float
    absolute_drop: float
    min_retention: float
    max_absolute_drop: float
    passed: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "task": self.task,
            "reference_accuracy": round(self.reference_accuracy, 6),
            "candidate_accuracy": round(self.candidate_accuracy, 6),
            "retention": round(self.retention, 6),
            "absolute_drop": round(self.absolute_drop, 6),
            "min_retention": self.min_retention,
            "max_absolute_drop": self.max_absolute_drop,
            "passed": self.passed,
            "reason": self.reason,
            "policy": "fail-closed quantisation quality gate",
        }


def _accuracy(path: str | Path, task: str) -> float:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    metrics = payload.get("metrics") or {}
    if task not in metrics:
        raise QuantizationGateError(f"{path}: metrics has no task {task!r}")
    accuracy = metrics[task].get("accuracy")
    if not isinstance(accuracy, (int, float)):
        raise QuantizationGateError(f"{path}: metrics.{task}.accuracy is not numeric")
    return float(accuracy)


def evaluate_gate(
    reference_path: str | Path,
    candidate_path: str | Path,
    *,
    task: str = "mcq",
    min_retention: float = 0.95,
    max_absolute_drop: float = 0.02,
) -> GateResult:
    if not 0 < min_retention <= 1:
        raise QuantizationGateError("min_retention must be in (0, 1]")
    if max_absolute_drop < 0:
        raise QuantizationGateError("max_absolute_drop must be non-negative")
    reference = _accuracy(reference_path, task)
    candidate = _accuracy(candidate_path, task)
    retention = candidate / reference if reference > 0 else 0.0
    drop = reference - candidate
    passed = retention >= min_retention and drop <= max_absolute_drop
    if passed:
        reason = "candidate meets both retention and absolute-drop thresholds"
    elif retention < min_retention:
        reason = "candidate retention is below the configured floor"
    else:
        reason = "candidate absolute drop exceeds the configured ceiling"
    return GateResult(
        task=task,
        reference_accuracy=reference,
        candidate_accuracy=candidate,
        retention=retention,
        absolute_drop=drop,
        min_retention=min_retention,
        max_absolute_drop=max_absolute_drop,
        passed=passed,
        reason=reason,
    )
