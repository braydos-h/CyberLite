# Paired comparison

- Baseline: `results/baseline/e0-heldout-factual/predictions.jsonl`
- Condition: `results/e1-lora/factual/predictions.jsonl`
- Examples: 55

| Task | n | Baseline | Condition | Difference | 95% CI |
|---|---:|---:|---:|---:|---:|
| generation | 35 | 0.272575 | 0.319708 | 0.047133 | [0.016824, 0.075878] |
| mcq | 20 | 0.45 | 0.5 | 0.05 | [-0.1, 0.2] |

