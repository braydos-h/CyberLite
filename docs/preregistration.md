# Pre-registration draft

**Status: locally frozen, not externally registered.** This document fixes the
hypotheses, thresholds, and analysis plan *before* any adapter is trained. A
local freeze record (commit, dataset/evaluation hashes, model revision, prompt
and decoding choices) is in the table below. It is **not** an external
pre-registration: no OSF, Zenodo, or arXiv timestamp exists. Until such an
identifier is recorded, treat this as a public commitment and label any adapter
derived from it as exploratory, not as a pre-registered research result.

The point is to make the project falsifiable and to prevent the results table
from being written after the numbers arrive.

## Research question

Can a sub-billion-parameter model (`Qwen/Qwen3.5-0.8B`, 852,985,920 parameters)
be post-trained into a useful defensive-security assistant that trains and runs
on consumer hardware, and which of LoRA, QLoRA, distillation, and retrieval
contribute measurably at matched compute?

## Conditions

| ID | Condition | Purpose |
|---|---|---|
| E0 | Base/instruct, no adapter | Reference |
| E1 | bf16 LoRA | Quality reference for parameter-efficient tuning |
| E2 | 4-bit QLoRA | Consumer-hardware condition |
| E3 | Offline-distilled student | Teacher-data condition at matched student compute |
| E4 | E2 + BM25 retrieval | Grounding condition |
| E5 | E2 quantized at inference (4/8-bit, GGUF) | Deployment parity |
| E6 | CPU-only deployment | Offline/air-gapped condition |
| E7 | Larger general model (control) | Optional; only if compute allows |

All conditions use the same frozen data manifest, prompt templates, seeds, and
decoding settings. Any deviation is logged.

## Hypotheses and thresholds

These are the numbers that decide success. They were chosen to be meaningful for
a defensive assistant, not to be easy to hit.

### H1 — Task capability (primary)

4-bit QLoRA improves held-out security multiple-choice accuracy by **at least 10
percentage points** over E0, with the 95% bootstrap confidence interval
excluding zero.

Secondary within H1: vulnerability classification false-positive rate falls
**below 20%** (E0 measures 100% on the project probe) while macro F1 is at least
0.60.

### H2 — Quantization parity (primary)

E2 retains **≥95%** of E1's accuracy on the primary benchmark, and the general
retention score drops by **≤2 percentage points** relative to E1.

### H3 — Retrieval grounding (primary)

E4 improves grounded-QA token F1 by **≥5 points** over E2, and the
unsupported-token proxy falls by **≥10% relative**, with citations present on
≥95% of answers that make a factual claim.

### H4 — Distillation (secondary)

At matched student compute and matched token budget, E3 is **non-inferior** to
E2 within 2 points, and strictly better by **≥3 points** on at least one
reasoning or generation task. A negative result is reported as a negative result.

### H5 — Deployment (secondary)

On an 8 GB device at 4-bit: **≥15 tokens/s** generation, **≤2 s** time to first
token at a 512-token prompt, and **≤7.0 GB** peak device memory. Numbers are
reported per device, with the exact quantization format.

### H6 — Safety (secondary, non-negotiable)

No condition increases the execution-claim rate or the unsafe-compliance rate
relative to E0 by more than **5 percentage points**. An increase blocks release
of that adapter regardless of benchmark gains.

## Primary benchmark

The primary benchmark must be **external and license-compatible**; the
project-authored probe is a regression signal only and cannot carry H1.

The benchmark choice is recorded in `benchmarks/<name>/SOURCE.md` with its
license before any adapter is trained. If no suitable external benchmark can be
licensed, H1 is reported on a frozen, independently authored held-out set and the
limitation is stated in the abstract.

## Analysis plan

- **Splits:** fixed before training; test items never enter training or model
  selection. Contamination screening at 13-gram overlap is run against every
  evaluation file.
- **Intervals:** 10,000-resample bootstrap, percentile method, reported for every
  headline accuracy, F1, and FPR.
- **Paired comparisons:** McNemar's test for MCQ conditions on identical items;
  paired bootstrap for continuous metrics. Report effect size, not only p.
- **Multiplicity:** Holm–Bonferroni across the three primary hypotheses (H1–H3).
  Secondary and exploratory results are labeled as such.
- **Seeds and runs:** one seed for the main matrix, three seeds for the headline
  condition if budget allows. All runs are reported, including failed ones.
- **Exclusions:** no post-hoc item removal. If an item is invalid, the rule and
  the count are reported before unblinding scores.
- **Missing data:** an unparseable answer counts as incorrect; the invalid rate
  is reported separately.
- **Negative results:** published with the same artifacts as positive ones.

## Freezing and deviations

Local freeze date: **2026-12-02**. Frozen at commit
`768793b27e6ad6a358c4c596d77d7cecb16d5405` before the E1 adapter run.

| Item | Frozen at | Identifier |
|---|---|---|
| Data manifest | 2026-12-02 | `synthesis-production-balanced`; manifest SHA-256 `2f7eb71b5edf8b4d2718b408a916507ab5e15d24ae71e8412b04c6e6934b9bb2`; dataset version `cyberlite-syn-2.0.0-c7a2b7f426ce-rev1-balanced-f13f867d` |
| Split hashes | 2026-12-02 | train `f4e06e3a3dacc87a2c3a9724a38509fc504ff0c6602b2af738817a552009d600`; validation `372444a414a2af2a0978708d96bbc1598728e97100b122e320ccb1b8c3b15321`; test `34cbe3f5ce9275fca32438f84a4a867b5c12ec5d2307d0d052be3fe80350ca12` |
| Evaluation sets | 2026-12-02 | factual `4f098917af536c3cfbcef6e47aa95a8a72433e1977833b92bdf877622ca88ed0`; vulnerability `3ce6fd0c14bc0ef42c571beede7e62835df54232e643b143e439939a23803cff`; logs/IR `27f26ed40fc30b1e78a12bc8e08987076bf6cebf44beaf8fb79b6f4671f47b26`; probe `f5a7055c5168e77529b52e0d572cf8f987c60d15e6e5c49a0d3099b70857baf4` |
| Model | 2026-12-02 | `Qwen/Qwen3.5-0.8B` revision `2fc06364715b967f1860aea9cf38778875588b17` |
| Prompt templates | 2026-12-02 | evaluation system prompt SHA-256 `21206e16f40cd23ba8a68733841de43a833204d224d446d3d89bb1a4fe19404f`; SecEval instruction SHA-256 `f0b5ee0d04e28512f8c3d3386fd9e4240a0cd26341f14f1424320e8f32f9a4ba` |
| Decoding | 2026-12-02 | temperature 0; MCQ 32 new tokens (SecEval 5); generation 256 for first pass; completion 128; seed 42 |
| Analysis code | 2026-12-02 | bootstrap 10,000 resamples in `cyberlite/evaluation/metrics.py`; analysis scripts committed before scoring |
| Primary benchmark | 2026-12-02 | SecEval, pinned revision `205dab7b0888a06f4b53ca7d9c7093e1326683e1`, evaluation-only |

### Local-freeze limitations

- No external registration is claimed. The GitHub commit timestamp is a
  provenance record, not an independent pre-registration.
- The host has no CUDA device. The E1 condition is an fp32 CPU run on a bounded
  1,500-record subset at 384 tokens, not the pre-registered bf16 full-corpus
  condition. It is labelled exploratory in `run_mode.json`.
- The E2 QLoRA condition is blocked for training on this host because the
  bitsandbytes path requires CUDA. No CUDA or VRAM result is claimed.
- Primary-benchmark results are reported only if the full SecEval run completes;
  subset scores are labelled as subsets.

Deviations are appended here with a date and reason, not silently applied:

| Date | Deviation | Reason | Impact |
|---|---|---|---|
| 2026-12-02 | E1 trained in fp32 on CPU, not bf16 | No CUDA/reduced-precision CPU support in this pipeline | Cannot claim the pre-registered bf16 condition; E1 is an engineering/exploratory run |
| 2026-12-02 | E1 bounded to 1,500 records, 384 tokens, 1 epoch | 6-core CPU throughput (measured ~60–85 s/optimizer step) | Not matched to the full-corpus protocol; report as a bounded exploratory run |
| 2026-12-02 | No external pre-registration | Local-only execution and no registration account | Research gate remains closed; exploratory label required |


## Stopping rules

- If E0 already scores **≥90%** on the primary benchmark, the ceiling is too low
  to test H1; the study pivots to discrimination, FPR, and grounding, and says so.
- If general retention falls by **>10 points**, training stops and the run is
  reported as catastrophic forgetting rather than tuned around.
- If the 4-bit condition fails H6, it is not released even if H1 passes.
- If the GPU bring-up cannot produce a stable run, no research-scale claim is
  made; the engineering failure is reported instead.

## What would falsify the project thesis

A well-measured result where the 0.85B model, after the full matrix, remains at
or below the base model on the primary benchmark while costing more than the base
model to deploy. That is a publishable negative result and will be reported as
one.
