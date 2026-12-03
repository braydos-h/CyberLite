# E2 — CPU 4-bit QLoRA

**Status:** executed and evaluated. This is an experimental CPU bitsandbytes run,
not a CUDA/VRAM result.

## Identity

| Field | Value |
|---|---|
| Config | `configs/exploratory-qlora-cpu.yaml` |
| Base | `Qwen/Qwen3.5-0.8B`, revision `2fc06364715b967f1860aea9cf38778875588b17` |
| Data | `cyberlite-syn-2.0.0-c7a2b7f426ce-rev1-balanced-f13f867d` (683 retained examples at 384 tokens) |
| Quantisation | bitsandbytes NF4 4-bit, double quantisation, float32 compute |
| LoRA | r=16, alpha=32, dropout=0.05 |
| Steps | 86, 1 epoch, effective batch 8 |
| Duration | 5,359 s (1 h 29 m) |
| Peak RSS | 5.33 GiB |
| Peak VRAM | 0 GB (no GPU) |
| Trainable | 10,822,656 (1.91% of the 4-bit-loaded 566 M parameter graph) |
| Train loss | 1.69 |
| Validation loss | 1.465 |
| Run mode | `exploratory-local`, `research_claim=false` |

## Evaluation

Adapter evaluation uses the standard full-precision base plus the QLoRA adapter,
so the numbers isolate the trained adapter rather than 4-bit inference kernels.
4-bit CPU *inference* was separately found impractical (16 tokens did not finish
within 400 s).

| Metric | E1 LoRA (fp32) | E2 QLoRA (4-bit train) | Difference |
|---|---:|---:|---:|
| SecEval overall | **0.4528** | **0.4349** | −0.0179 |
| SecEval single-answer | 0.6945 | 0.6977 | +0.0032 |
| SecEval multi-answer | 0.1243 | 0.0778 | −0.0465 |
| Probe MCQ | 23/24 | 22/24 | −1 item |
| Probe classification | 0.50 | 0.50 | 0 |

Paired SecEval comparison: −0.0179, 95% CI [−0.0316, −0.0041], McNemar
p = 0.0122. **Accuracy retention is 96.1%, above the pre-registered 95% H2
threshold**, but QLoRA is statistically lower than fp32 LoRA. The loss is
concentrated in multi-answer items.

Full 55-item held-out generation:

| Suite | E1 token F1 | E2 token F1 | E2 − E1 [95% CI] |
|---|---:|---:|---:|
| Factual | 0.3197 | 0.3347 | +0.0150 [−0.0086, 0.0399] |
| Vulnerability | 0.3148 | 0.3084 | −0.0064 [−0.0220, 0.0091] |
| Logs/IR | 0.3289 | 0.3179 | −0.0109 [−0.0283, 0.0075] |

All three held-out intervals include zero: QLoRA is statistically
indistinguishable from E1 on generation, despite the small SecEval MCQ drop.

**H2 verdict:** the accuracy-retention component passes (96.1% ≥ 95%), but the
general-retention component fails: on the 10-item retention subset, token F1
falls from **0.3373** (E1) to **0.3059** (E2), a **3.14-point drop** against the
pre-registered ≤2-point limit. H2 is therefore not fully met.

## Why this matters

- It is a genuine 4-bit QLoRA training run on a CPU-only host, not a full-precision
  LoRA relabelled as QLoRA.
- It shows quantized training can be viable even when quantized CPU *inference*
  is not; the two paths use different kernels.
- It does not establish CUDA/VRAM behaviour, and the adapter is not released.

## Reproduction

```bash
python scripts/train.py --config configs/exploratory-qlora-cpu.yaml --force
python scripts/evaluate.py --dataset data/evaluation/seceval_v1.jsonl \
  --adapter runs/e2-qlora --protocol seceval --device cpu --dtype float32 \
  --out results/e2-qlora/seceval --max-new-tokens 5 --seed 42 --resume
```

## Limitations

- CPU bitsandbytes is experimental; checkpoint reload and 4-bit inference parity
  are not validated.
- No GPU/VRAM measurement.
- Exploratory: no human review or external pre-registration.
- The 500-item ablation subsets are not used here; E2 uses the full 2,182 items.
