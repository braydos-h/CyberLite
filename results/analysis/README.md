# Paired analysis artifacts

Every file here is produced by `scripts/compare_predictions.py` from two
`predictions.jsonl` files. The script matches IDs and refuses mismatched sets.
McNemar's exact test is used for MCQ/classification correctness; generation and
completion use a paired percentile bootstrap over token F1.

| File | Comparison | n | Result |
|---|---|---:|---|
| `e1-vs-e0-seceval.json` | E0 instruct vs E1 LoRA, full SecEval | 2,182 | +10.63 pp, 95% CI [8.94, 12.37], McNemar p < 1e-30 |
| `e1-vs-e0-factual.json` | E0 vs E1, held-out factual subset | 20 | +0.031 token F1, 95% CI [-0.014, 0.076] |
| `e1-vs-e0-vulnerability.json` | E0 vs E1, held-out vulnerability subset | 19 generation, 1 MCQ | +0.021 token F1, 95% CI [-0.005, 0.048]; MCQ n=1 not informative |
| `e1-vs-e0-logs_ir.json` | E0 vs E1, held-out logs/IR subset | 20 | +0.073 token F1, 95% CI [0.037, 0.112] |
| `e3-vs-e0-seceval.json` | E0 vs E3 distilled pilot, full SecEval | 2,182 | +3.94 pp, 95% CI [2.84, 5.09], McNemar p < 1e-10 |
| `e3-vs-e1-seceval.json` | E1 vs E3 distilled pilot, full SecEval | 2,182 | −6.69 pp, 95% CI [−8.34, −5.04], McNemar p < 1e-10 |

## Reproduction

```bash
python scripts/compare_predictions.py \
  --baseline results/baseline/e0-instruct-seceval/predictions.jsonl \
  --condition results/e1-lora/seceval/predictions.jsonl \
  --out results/analysis/e1-vs-e0-seceval.json --markdown
```

## Limitations

- SecEval predictions remain local under CC BY-NC-SA 4.0; the comparison JSON
  records the aggregate only.
- Held-out comparisons use a fixed 20-item prefix, not the full 55-item suite.
- Token F1 is lexical; the unsupported-token proxy is not a factual judge.
- These are exploratory comparisons, not externally pre-registered results.
