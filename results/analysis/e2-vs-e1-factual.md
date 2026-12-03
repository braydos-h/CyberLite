# Paired comparison

- Baseline: `results/e1-lora/factual/predictions.jsonl`
- Condition: `results/e2-qlora/factual/predictions.jsonl`
- Examples: 55

| Task | n | Baseline | Condition | Difference | 95% CI |
|---|---:|---:|---:|---:|---:|
| generation | 35 | 0.319708 | 0.334705 | 0.014997 | [-0.008566, 0.039942] |
| mcq | 20 | 0.5 | 0.45 | -0.05 | [-0.15, 0.0] |

