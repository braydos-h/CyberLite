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
| E1 | LoRA (CPU fp32 in this environment) | Executed and evaluated | `runs/e1-lora/`, `results/e1-lora/` | 86 steps, 683 retained examples, 110,891 supervised tokens, 6,589 s, 7.19 GiB RSS, 10.8 M trainable, train loss 3.01→1.51. SecEval 0.4528 vs 0.3465 (+10.63 pp, 95% CI 8.94–12.37, McNemar p < 1e-30). Held-out 20-item F1 0.314/0.301/0.342. Exploratory, not released. |
| E2 | 4-bit QLoRA | **Executed and evaluated** | `runs/e2-qlora/`, `results/e2-qlora/` | bitsandbytes 0.50.2 CPU NF4 4-bit LoRA: 86 steps, 683 examples, 5,359 s, 5.33 GiB RSS, train loss 1.69, eval 1.465. Full SecEval **0.4349** (96.1% of E1; paired −1.79 pp, CI −3.16 to −0.41). Held-out generation statistically indistinguishable. Retention subset 0.3373→0.3059 (−3.14 pp), so H2 fails overall. No CUDA/VRAM claim. |
| E3 | Offline distillation | Pilot executed | `runs/e3-distill/` | Qwen3.5-4B Q4_K_M teacher generated 40 briefings; 26 survived think-block cleanup; 24/2/0 student split; 12 steps, 528 s, 6.45 GiB RSS; probe 23/24 MCQ. Full SecEval pending. Not matched compute. |
| E4 | RAG / retrieval ablations | Pilot executed (n=8, negative) | `results/e1-lora/rag/` | Closed-book F1 0.292 vs top-5 0.296; proxy 0.871 vs 0.923; citation coverage 0.375. Negative at this scale, not a definitive H3 test. |
| E5 | Quantisation parity | Infrastructure ready | `results/e5-quant/` | Adapter merge + GGUF conversion path added; conversion/parity pending. |
| E6 | CPU-only deployment | Measured on this host | `results/e1-lora/inference_benchmark.json`, `results/e1-lora/api_benchmark.json` | Load 5.56 s; 5.36/4.47 tok/s at 128/512-token prompts; 5.54 GiB peak RSS; API 5.68/5.44/4.76 tok/s at 29/82/225 prompt tokens. One host only. |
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
| limitations | Not bf16 (bf16 CPU probe implies ~21 h for the matched run; BL-8); bounded subset; no human review or external pre-registration; revision-resolution metadata is null even though the pinned cache snapshot was used |

**Evaluation headline.** Full SecEval exact-set accuracy is **0.4528** (95% CI
0.4317–0.4739) versus **0.3465** for E0 (95% CI 0.3273–0.3650): +10.63 points,
paired CI 8.94–12.37, McNemar p < 1e-30 (312 vs 80 discordant items). The
single-answer split is 0.591→0.695 and multi-answer 0.014→0.124.

Full 55-item held-out generation token F1: factual 0.2726→0.3197 (+0.0471,
95% CI 0.0168–0.0759), vulnerability 0.2622→0.3148 (+0.0525, 0.0326–0.0721),
logs/IR 0.2569→0.3289 (+0.0719, 0.0488–0.0940). All three intervals exclude
zero. E3 reaches 0.3010 / 0.2804 / 0.2789.
Probe MCQ and classification are unchanged (23/24; 0.50; FPR 1.0). The retrieval
pilot is negative at n=8. Full detail: `results/e1-lora/README.md`.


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
