# SecEval source and access record

| Field | Value |
|---|---|
| Benchmark | SecEval |
| Upstream | `XuanwuAI/SecEval` on Hugging Face |
| Homepage | <https://xuanwuai.github.io/SecEval> |
| Licence | CC BY-NC-SA 4.0 |
| Use | Evaluation only; non-commercial |
| Redistribution | Not permitted. Items and predictions stay local. |
| Pinned revision | `205dab7b0888a06f4b53ca7d9c7093e1326683e1` |
| Access date | 2026-11-25 |
| Upstream `questions.json` SHA-256 | `194c3a511104be422a678675a71d44315d0c0392b040745155aeebc321e692e0` |
| Converted JSONL SHA-256 | `6ae74b2c9c45d1024f99453be00ae82d00567f0b5f1ffa1cc4109a2fa4ef1c03` |
| Converted items | 2,182 of 2,189 (7 empty answer keys dropped) |
| Protocol | `--protocol seceval`: official instruction, one worked example, `A: ... B: ...` choices, 5 new tokens, temperature 0, exact set match |
| Local path | `data/evaluation/seceval_v1.jsonl` (Git-ignored) |
| Snapshot | `results/baseline/e0-instruct-seceval/summary.json` (summary only; no items or predictions committed) |

## Pre-registered role

SecEval is the primary external benchmark in `docs/preregistration.md`. The
project-authored probe and the three held-out suites are secondary and are not
substitutes for an external benchmark.

## Reproduction

```bash
python scripts/prepare_benchmarks.py --download --force
python scripts/evaluate.py \
  --dataset data/evaluation/seceval_v1.jsonl \
  --out results/evaluation/e1-seceval \
  --device cpu --protocol seceval --group-by topics \
  --seed 42 --temperature 0 --max-new-tokens 5
```

## Constraints

- Never train on SecEval items.
- Never commit the converted items or per-item predictions.
- Report the pinned revision, access date, licence, and the exact command with
  any result.
