from __future__ import annotations

import pytest
from cyberlite.evaluation.stats import (
    holm_bonferroni,
    mcnemar_test,
    odds_ratio,
    paired_bootstrap_difference,
)


def test_mcnemar_no_discordance() -> None:
    result = mcnemar_test([True, False], [True, False])
    assert result.discordant == 0
    assert result.p_value == 1.0


def test_mcnemar_detects_direction() -> None:
    baseline = [True] * 10 + [False] * 10
    condition = [True] * 10 + [True] * 10
    result = mcnemar_test(baseline, condition)
    assert result.baseline_wrong_condition_correct == 10
    assert result.baseline_correct_condition_wrong == 0
    assert result.p_value < 0.01


def test_paired_bootstrap_interval_contains_observed() -> None:
    result = paired_bootstrap_difference([0.0] * 20, [1.0] * 20, resamples=500)
    assert result["mean_difference"] == 1.0
    assert result["ci95_lower"] == 1.0
    assert result["ci95_upper"] == 1.0


def test_holm_bonferroni_is_monotone_and_bounded() -> None:
    adjusted = holm_bonferroni([0.01, 0.04, 0.03])
    assert all(0 <= value <= 1 for value in adjusted)
    assert adjusted[0] <= adjusted[2] <= 1
    assert adjusted[0] == pytest.approx(0.03)


def test_odds_ratio_zero_cell() -> None:
    assert odds_ratio(1, 0, 1, 1) is None
    assert odds_ratio(2, 1, 1, 2) == 4.0
