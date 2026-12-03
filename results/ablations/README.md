# LoRA rank and sequence-length ablations

All runs use the E1 data version, seed 42, fp32 CPU, the same 1,500-record
training cap, and one epoch. SecEval is scored on the first 500 items in dataset
order; E1 is compared on exactly the same 500 IDs. The probe is the 36-item
project probe and is saturated for MCQ.

| Run | Rank | Seq | Trainable | Steps | SecEval-500 | vs E1 [95% CI] | Probe MCQ |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 (reference) | 16 | 384 | 10.8 M | 86 | **0.458** | — | 0.958 |
| `ablation-lora-r8` | 8 | 384 | 5.4 M | 86 | 0.430 | −0.028 [−0.054, −0.004] | 0.958 |
| `ablation-lora-r32` | 32 | 384 | 21.6 M | 86 | 0.414 | −0.044 [−0.076, −0.012] | 0.917 |
| `ablation-seq256` | 16 | 256 | 10.8 M | 36 | 0.446 | −0.012 [−0.042, 0.016] | 0.958 |

## Findings

- **Rank 16 is the best tested rank.** Rank 8 underfits and rank 32 is worse on
  this budget; both paired intervals exclude zero. More rank is not free.
- **Sequence length 256 is nearly non-inferior**: −1.2 points with an interval
  including zero, using 36 rather than 86 steps. It is a useful efficiency
  setting, not a quality improvement.
- Probe MCQ is unchanged for r8/seq256 and drops by one item for r32.

## Artifacts

- `results/ablation-lora-r8/`, `results/ablation-lora-r32/`,
  `results/ablation-seq256/` — probe and SecEval-500 summaries; SecEval
  predictions stay local under the evaluation-only licence.
- `results/analysis/e1-vs-*-seceval500.json` — paired comparisons.

## Limitations

- 500-item SecEval subsets, not the full 2,182-item set.
- The r8/r32 runs use the same step count as r16; a longer schedule could change
  the ranking.
- No GPU/VRAM measurement; all runs are CPU fp32.
- Exploratory (`research_claim=false`), no human review or external
  pre-registration.
