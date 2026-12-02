#!/usr/bin/env python3
"""Compare two prediction files with paired statistics.

The two runs must contain the same example IDs. MCQ/classification comparisons
use correctness and McNemar's exact test; generation/completion comparisons use
token F1 and a paired bootstrap interval. No item is silently dropped: missing
IDs are listed and the comparison fails if the sets differ.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.evaluation.stats import (  # noqa: E402
    holm_bonferroni,
    mcnemar_test,
    paired_bootstrap_difference,
)
from cyberlite.repro import write_json  # noqa: E402


def _load(path: Path) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            payload = json.loads(line)
            records[str(payload["id"])] = payload
    if not records:
        raise ValueError(f"no predictions in {path}")
    return records


def _metric(record: dict[str, Any]) -> float:
    task = record.get("task")
    score = record.get("score") or {}
    if task in {"mcq", "classification"}:
        return 1.0 if score.get("correct") else 0.0
    if "token_f1" in score:
        return float(score["token_f1"])
    return 1.0 if score.get("exact_match") else 0.0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, help="baseline predictions.jsonl")
    parser.add_argument("--condition", required=True, help="condition predictions.jsonl")
    parser.add_argument("--out", default="results/analysis/comparison.json")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--resamples", type=int, default=10_000)
    parser.add_argument("--markdown", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    baseline = _load(Path(args.baseline))
    condition = _load(Path(args.condition))
    missing_baseline = sorted(set(condition) - set(baseline))
    missing_condition = sorted(set(baseline) - set(condition))
    if missing_baseline or missing_condition:
        print(
            json.dumps(
                {
                    "error": "prediction ID sets differ",
                    "missing_in_baseline": missing_baseline[:20],
                    "missing_in_condition": missing_condition[:20],
                },
                indent=2,
            ),
            file=sys.stderr,
        )
        return 2
    ids = sorted(baseline)
    baseline_values = [_metric(baseline[item]) for item in ids]
    condition_values = [_metric(condition[item]) for item in ids]
    task = baseline[ids[0]].get("task")
    payload: dict[str, Any] = {
        "created_at": datetime.now(tz=UTC).isoformat(),
        "baseline": str(Path(args.baseline).resolve()),
        "condition": str(Path(args.condition).resolve()),
        "examples": len(ids),
        "task": task,
        "baseline_mean": round(sum(baseline_values) / len(ids), 6),
        "condition_mean": round(sum(condition_values) / len(ids), 6),
        "difference": round(sum(condition_values) / len(ids) - sum(baseline_values) / len(ids), 6),
        "bootstrap": paired_bootstrap_difference(
            baseline_values,
            condition_values,
            seed=args.seed,
            resamples=args.resamples,
        ),
    }
    if task in {"mcq", "classification"}:
        payload["mcnemar"] = mcnemar_test(
            [bool(value) for value in baseline_values],
            [bool(value) for value in condition_values],
        ).to_dict()
        payload["holm_adjusted_p"] = holm_bonferroni([payload["mcnemar"]["p_value"]])[0]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_json(out, payload)
    if args.markdown:
        out.with_suffix(".md").write_text(
            "\n".join(
                [
                    "# Paired comparison",
                    "",
                    f"- Baseline: `{args.baseline}`",
                    f"- Condition: `{args.condition}`",
                    f"- Examples: {payload['examples']}",
                    f"- Baseline mean: {payload['baseline_mean']}",
                    f"- Condition mean: {payload['condition_mean']}",
                    f"- Difference: {payload['difference']}",
                    f"- Paired bootstrap 95% CI: "
                    f"[{payload['bootstrap']['ci95_lower']}, {payload['bootstrap']['ci95_upper']}]",
                    (
                        f"- McNemar exact p: {payload['mcnemar']['p_value']}"
                        if "mcnemar" in payload
                        else "- McNemar: not applicable"
                    ),
                    "",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
