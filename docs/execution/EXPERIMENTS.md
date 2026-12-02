# Experiment matrix

This file records what was actually executed, on which host, with which
artifacts. Planned rows are explicitly marked. No planned row is ever reported
as a result.

## Frozen references

| Reference | Value |
|---|---|
| Student model | `Qwen/Qwen3.5-0.8B` |
| Revision | `2fc06364715b967f1860aea9cf38778875588b17` |
| Data version (current pilot) | `cyberlite-data-2.0.0-04b01b437805` |
| Primary benchmark | SecEval (external, evaluation-only, CC BY-NC-SA 4.0) |
| Held-out suites | `cyberlite_eval_factual_v1`, `cyberlite_eval_vulnerability_v1`, `cyberlite_eval_logs_ir_v1` (55 items each) |
| Probe | `baseline_probe_v1` (36 items; regression signal only) |
| Seeds | 42 unless a run records otherwise |
| Decoding | greedy / temperature 0.0 unless a run records otherwise |
| Hardware | CPU-only i5-9500T, 6 threads, 15 GiB RAM |

## Status board

| ID | Condition | Status | Artifact | Notes |
|---|---|---|---|---|
| E0 | Base/instruct reference | Partially measured | `results/baseline/e0-instruct-seceval/`, `results/baseline/e0-instruct-probe/`, `results/baseline/e0-instruct-smoke/` | SecEval 2,182 items and 36-item probe exist. Held-out suites not yet scored (B1/B3). |
| E1 | LoRA (CPU fp32 in this environment) | Pending | `runs/e1-lora/` | Not started. CPU only; bf16 is not claimed. |
| E2 | 4-bit QLoRA-equivalent | Pending / at risk | — | bitsandbytes 4-bit loading is CUDA-only in this pipeline. Alternatives: torchao int4 weight-only, GGUF student, or documented blocker. |
| E3 | Offline distillation | Pending | `runs/e3-distill/` | Teacher must be licensed, local, and RAM-compatible. `Qwen/Qwen3.5-4B` is the configured candidate; a quantised GGUF teacher is the likely path. |
| E4 | RAG / retrieval ablations | Pending | `results/e4-rag/` | No training required; can run against E0 and E1. |
| E5 | Quantisation parity | Pending | `results/e5-quant/` | fp32, fp16, int8, 4-bit, GGUF where each is genuinely supported on CPU. |
| E6 | CPU-only deployment | Partially measured | `results/baseline/e0-instruct-probe/inference_benchmark.json` | 128/512-token prompts at 64 new tokens. Full context scaling and API profile pending. |
| E7 | Larger-model control | Pending / optional | — | Only if RAM/licence permit; must not delay E0–E6. |

## Run record template

Every executed run must add a row here and a JSON summary under `results/`:

| Field | Requirement |
|---|---|
| experiment_id | Stable ID (`e1-lora-cpu-r16-2026-12-02`) |
| model / adapter | ID, revision, checkpoint path, SHA-256 |
| dataset | Version, SHA-256, split counts |
| git commit | Commit used for the run |
| hardware / software | CPU model, RAM, torch/transformers/peft versions |
| seed | Integer |
| prompt / decoding | Template, max tokens, temperature, top-p |
| metrics | Accuracy/F1/loss with n, invalid count, 95% CI |
| resources | Wall time, step time, peak RSS, disk bytes |
| artifacts | Summary, predictions (if redistributable), log path |
| limitations | What the run does not establish |
