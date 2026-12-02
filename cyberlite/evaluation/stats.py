"""Paired statistics for evaluation comparisons.

Implements the pre-registered analysis pieces that do not depend on a model:
McNemar's exact test for paired binary correctness, paired bootstrap intervals
for continuous metrics, Holm-Bonferroni multiplicity correction, and simple
effect sizes. The functions are deterministic given a seed and never fetch data.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any


@dataclass
class McNemarResult:
    baseline_correct_condition_wrong: int
    baseline_wrong_condition_correct: int
    discordant: int
    statistic: float
    p_value: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "baseline_correct_condition_wrong": self.baseline_correct_condition_wrong,
            "baseline_wrong_condition_correct": self.baseline_wrong_condition_correct,
            "discordant": self.discordant,
            "statistic": round(self.statistic, 6),
            "p_value": round(self.p_value, 8),
            "method": "McNemar exact binomial (two-sided)",
        }


def _binom_cdf(k: int, n: int, p: float) -> float:
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    return sum(math.comb(n, i) * (p**i) * ((1 - p) ** (n - i)) for i in range(k + 1))


def mcnemar_test(baseline: Sequence[bool], condition: Sequence[bool]) -> McNemarResult:
    if len(baseline) != len(condition):
        raise ValueError("baseline and condition must have the same length")
    if not baseline:
        raise ValueError("at least one paired observation is required")
    b = sum(1 for left, right in zip(baseline, condition, strict=True) if left and not right)
    c = sum(1 for left, right in zip(baseline, condition, strict=True) if not left and right)
    discordant = b + c
    if discordant == 0:
        return McNemarResult(b, c, 0, 0.0, 1.0)
    statistic = (abs(b - c) - 1) ** 2 / discordant
    p_value = min(1.0, 2 * _binom_cdf(min(b, c), discordant, 0.5))
    return McNemarResult(b, c, discordant, statistic, p_value)


def paired_bootstrap_difference(
    baseline: Sequence[float],
    condition: Sequence[float],
    *,
    seed: int = 42,
    resamples: int = 10_000,
) -> dict[str, Any]:
    if len(baseline) != len(condition):
        raise ValueError("baseline and condition must have the same length")
    if not baseline:
        raise ValueError("at least one paired observation is required")
    differences = [right - left for left, right in zip(baseline, condition, strict=True)]
    observed = statistics.fmean(differences)
    rng = random.Random(seed)
    n = len(differences)
    values = sorted(
        statistics.fmean(differences[rng.randrange(n)] for _ in range(n)) for _ in range(resamples)
    )
    lower = values[int(0.025 * (resamples - 1))]
    upper = values[int(0.975 * (resamples - 1))]
    return {
        "n": n,
        "mean_difference": round(observed, 6),
        "ci95_lower": round(lower, 6),
        "ci95_upper": round(upper, 6),
        "resamples": resamples,
        "method": "paired percentile bootstrap",
    }


def holm_bonferroni(p_values: Sequence[float]) -> list[float]:
    """Return Holm-adjusted p-values in the input order."""

    if any(value < 0 or value > 1 for value in p_values):
        raise ValueError("p-values must be in [0, 1]")
    count = len(p_values)
    order = sorted(range(count), key=lambda index: p_values[index])
    adjusted = [1.0] * count
    running = 0.0
    for rank, index in enumerate(order):
        candidate = (count - rank) * p_values[index]
        running = max(running, candidate)
        adjusted[index] = min(1.0, running)
    return adjusted


def risk_difference(
    baseline_correct: int, baseline_n: int, condition_correct: int, condition_n: int
) -> float:
    if baseline_n <= 0 or condition_n <= 0:
        raise ValueError("sample sizes must be positive")
    return condition_correct / condition_n - baseline_correct / baseline_n


def odds_ratio(a: int, b: int, c: int, d: int) -> float | None:
    """Odds ratio for a 2x2 table; returns None for a zero cell."""

    if 0 in {a, b, c, d}:
        return None
    return (a * d) / (b * c)
