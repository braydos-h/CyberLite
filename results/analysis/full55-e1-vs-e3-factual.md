# Paired comparison

- Baseline: `results/e1-lora/factual/predictions.jsonl`
- Condition: `results/e3-distill/factual/predictions.jsonl`
- Examples: 55

| Task | n | Baseline | Condition | Difference | 95% CI |
|---|---:|---:|---:|---:|---:|
| generation | 35 | 0.319708 | 0.301016 | -0.018692 | [-0.04614, 0.009423] |
| mcq | 20 | 0.5 | 0.5 | 0.0 | [-0.15, 0.15] |

