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
    grouped: dict[str, list[str]] = {}
    for identifier in ids:
        grouped.setdefault(str(baseline[identifier].get("task")), []).append(identifier)

    def compare_group(group_ids: list[str]) -> dict[str, Any]:
        baseline_values = [_metric(baseline[item]) for item in group_ids]
        condition_values = [_metric(condition[item]) for item in group_ids]
        task = str(baseline[group_ids[0]].get("task"))
        result: dict[str, Any] = {
            "examples": len(group_ids),
            "task": task,
            "baseline_mean": round(sum(baseline_values) / len(group_ids), 6),
            "condition_mean": round(sum(condition_values) / len(group_ids), 6),
            "difference": round(
                sum(condition_values) / len(group_ids) - sum(baseline_values) / len(group_ids),
                6,
            ),
            "bootstrap": paired_bootstrap_difference(
                baseline_values,
                condition_values,
                seed=args.seed,
                resamples=args.resamples,
            ),
        }
        if task in {"mcq", "classification"}:
            result["mcnemar"] = mcnemar_test(
                [bool(value) for value in baseline_values],
                [bool(value) for value in condition_values],
            ).to_dict()
            result["holm_adjusted_p"] = holm_bonferroni([result["mcnemar"]["p_value"]])[0]
        return result

    per_task = {task: compare_group(group_ids) for task, group_ids in sorted(grouped.items())}
    payload: dict[str, Any] = {
        "created_at": datetime.now(tz=UTC).isoformat(),
        "baseline": str(Path(args.baseline).resolve()),
        "condition": str(Path(args.condition).resolve()),
        "examples": len(ids),
        "tasks": per_task,
    }
    if len(per_task) == 1:
        only = next(iter(per_task.values()))
        payload.update(only)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_json(out, payload)
    if args.markdown:
        lines = [
            "# Paired comparison",
            "",
            f"- Baseline: `{args.baseline}`",
            f"- Condition: `{args.condition}`",
            f"- Examples: {payload['examples']}",
            "",
            "| Task | n | Baseline | Condition | Difference | 95% CI |",
            "|---|---:|---:|---:|---:|---:|",
        ]
        for task, row in per_task.items():
            lines.append(
                f"| {task} | {row['examples']} | {row['baseline_mean']} | "
                f"{row['condition_mean']} | {row['difference']} | "
                f"[{row['bootstrap']['ci95_lower']}, {row['bootstrap']['ci95_upper']}] |"
            )
        lines.append("")
        out.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
