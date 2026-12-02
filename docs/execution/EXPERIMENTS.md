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
| E1 | LoRA (CPU fp32 in this environment) | Executed; evaluation in progress | `runs/e1-lora/`, `results/e1-lora/` | 86 optimizer steps, 683 retained training examples, 1,108,891 supervised tokens, 6,589 s training, 7.19 GiB peak RSS, 10.8 M trainable parameters, train loss 3.01→1.51, eval loss 1.56→1.43. Labeled exploratory (`research_claim=false`). |
| E2 | 4-bit QLoRA-equivalent | Attempted; not viable on CPU | `docs/execution/EXPERIMENTS.md` | bitsandbytes 0.50.2 loads the model in 4-bit on CPU (~25 s), but 16-token generation exceeded 400 s and timed out. No 4-bit training or CUDA claim is made. |
| E3 | Offline distillation | Infrastructure ready | `runs/e3-distill/` | llama.cpp teacher backend and 40-prompt corpus added; teacher/student runs pending. |
| E4 | RAG / retrieval ablations | Infrastructure ready | `results/e4-rag/` | 439-fact BM25 index and ablation runner added; model run pending. |
| E5 | Quantisation parity | Infrastructure ready | `results/e5-quant/` | Adapter merge + GGUF conversion path added; conversion/parity pending. |
| E6 | CPU-only deployment | Partially measured | `results/baseline/e0-instruct-probe/inference_benchmark.json` | E0 128/512-token prompts measured. Adapter load, API, and context scaling pending. |
| E7 | Larger-model control | Not run | — | RAM/licence would permit a 4B GGUF control, but it would delay E0–E6; documented as optional. |

## Executed runs

### E1 — CPU LoRA (exploratory)

| Field | Value |
|---|---|
| experiment_id | `e1-lora-cpu-r16-2026-12-02` |
| condition | LoRA r=16, alpha=32, dropout=0.05, 12 target-module types |
| model | `Qwen/Qwen3.5-0.8B`, revision `2fc06364715b967f1860aea9cf38778875588b17` |
| precision / device | fp32 / CPU (no bf16 claim) |
| data | `cyberlite-syn-2.0.0-c7a2b7f426ce-rev1-balanced-f13f867d`; manifest `2f7eb71b5edf8b4d2718b408a916507ab5e15d24ae71e8412b04c6e6934b9bb2` |
| retained examples | 683 train / 29 validation (817 train and 35 validation dropped for exceeding 384 tokens) |
| tokens | 182,773 processed; 110,891 supervised |
| steps | 86 optimizer steps, 1 epoch, effective batch 8 |
| duration | 6,589 s (1 h 50 m) |
| memory | 7.19 GiB peak process RSS; 0 GB VRAM (no GPU) |
| throughput | 40.1 approximate tokens/s including optimizer steps |
| loss | train 3.01 → 1.51; eval 1.56 → 1.43 |
| trainable parameters | 10,822,656 (1.25% of 863,808,576 loaded parameters; vision tower frozen) |
| run mode | `exploratory-local`, `research_claim=false` |
| training commit | `1377752` plus the exploratory-gate changes later merged in PR #19; metadata records `dirty=true` |
| artifacts | `runs/e1-lora/` (local), `results/e1-lora/` (selected summaries) |
| limitations | Not bf16; bounded subset; no human review; no external pre-registration; revision-resolution metadata is null even though the pinned cache snapshot was used |

Probe result after training: MCQ 23/24 (0.958, identical to E0), classification
0.50 with FPR 1.0 (identical to E0). The probe is saturated for MCQ and is a
regression signal, not evidence of capability change. SecEval and held-out
results are recorded when the evaluation run completes.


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
