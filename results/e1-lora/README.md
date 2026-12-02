# E1 LoRA — exploratory CPU run

**This is not a research-ready result.** The run is `exploratory-local`
(`research_claim=false`): it is fp32 on CPU, uses a bounded training subset, and
was executed while human review and external pre-registration were still
missing. It is reported because the measurement is real and reproducible.

## Identity

| Field | Value |
|---|---|
| Experiment | `e1-lora-cpu-r16-2026-12-02` |
| Config | `configs/exploratory-lora.yaml` |
| Config SHA-256 | `fcaf906b990813d0023cd6e4ef4e2f02370a67a5c45e59cbc2aa5a4f41bb3c36` |
| Effective config SHA-256 | `d4563ae4d274564d3333ddfa5371b73d04eaebde06a690ee9d02452b81b965bd` |
| Model | `Qwen/Qwen3.5-0.8B`, revision `2fc06364715b967f1860aea9cf38778875588b17` |
| Data | `cyberlite-syn-2.0.0-c7a2b7f426ce-rev1-balanced-f13f867d` |
| Manifest SHA-256 | `2f7eb71b5edf8b4d2718b408a916507ab5e15d24ae71e8412b04c6e6934b9bb2` |
| Adapter SHA-256 | `7753c46c86d824ff036f97bf212fab0c8b241240f39a2a4fc20ca7522c0fd76b` |
| Adapter location | `runs/e1-lora/` (local; not committed) |
| Hardware | Intel i5-9500T, 6 cores, 15.4 GiB RAM, no GPU |
| Software | Python 3.12.3, PyTorch 2.15.0+cpu, Transformers 5.24.1, PEFT 0.22.0 |
| Training commit | `1377752` plus the exploratory-gate changes merged in PR #19 (`dirty=true` in metadata) |

## Training

| Item | Value |
|---|---|
| LoRA | r=16, alpha=32, dropout=0.05, 12 target-module types |
| Precision / device | fp32 / CPU (not bf16) |
| Epochs / steps | 1 / 86 optimizer steps (effective batch 8) |
| Retained examples | 683 train / 29 validation at 384 tokens (817 + 35 dropped as over-length) |
| Supervised tokens | 110,891 |
| Train loss | 3.01 → 1.51 |
| Validation loss | 1.56 → 1.43 |
| Wall time | 6,589 s (1 h 50 m) |
| Peak process RSS | 7.19 GiB |
| Peak VRAM | 0 GB (no GPU) |
| Trainable parameters | 10,822,656 / 863,808,576 (1.25%) |

## SecEval (primary external benchmark)

Full 2,182-item evaluation-only set, official SecEval chat protocol, seed 42,
temperature 0, exact-set-match scoring. Predictions remain local under
CC BY-NC-SA 4.0; only the summary is committed.

| Subset | E0 instruct | E1 LoRA | Difference |
|---|---:|---:|---:|
| Overall (n=2,182) | 0.3465 [0.3273, 0.3650] | 0.4528 [0.4317, 0.4739] | **+10.6 pp** |
| Single-answer (n=1,257) | 0.5911 [0.5617, 0.6189] | 0.6945 [0.6691, 0.7200] | +10.3 pp |
| Multi-answer (n=925) | 0.0141 [0.0076, 0.0227] | 0.1243 [0.1027, 0.1459] | +11.0 pp |

Paired analysis (`results/analysis/e1-vs-e0-seceval.json`): +0.1063, paired
bootstrap 95% CI [0.0894, 0.1237]; McNemar exact p < 1e-30 (312
baseline-wrong/condition-correct vs 80 baseline-correct/condition-wrong).

Topic breakdown:

| Topic | n | E0 | E1 |
|---|---:|---:|---:|
| Application security | 807 | 0.326 | 0.435 |
| Cryptography | 14 | 0.143 | 0.214 |
| Memory safety | 48 | 0.208 | 0.354 |
| Network security | 228 | 0.289 | 0.421 |
| Penetration testing | 473 | 0.412 | 0.541 |
| Software security | 232 | 0.332 | 0.418 |
| System security | 1,062 | 0.318 | 0.430 |
| Vulnerability | 334 | 0.338 | 0.455 |
| Web security | 771 | 0.393 | 0.502 |

## Held-out generation (full 55-item suites)

The held-out suites are project-authored and evaluation-only. All 55 items per
suite are scored; the vulnerability suite has 54 generation items and 1 MCQ.
Token F1 is lexical, not a factual judge.

| Suite | n | E0 token F1 | E1 token F1 | Paired difference [95% CI] |
|---|---:|---:|---:|---:|
| Factual/knowledge | 35 generation (+20 MCQ) | 0.2726 | 0.3197 | **+0.0471 [0.0168, 0.0759]** |
| Vulnerability/secure code | 54 generation (+1 MCQ) | 0.2622 | 0.3148 | **+0.0525 [0.0326, 0.0721]** |
| Logs/IR/grounded QA | 55 generation | 0.2569 | 0.3289 | **+0.0719 [0.0488, 0.0940]** |

All three paired intervals exclude zero. The factual suite's 20 MCQ items move
from 0.45 to 0.50 (paired difference +0.05, CI [-0.10, 0.20]). The vulnerability
suite's single MCQ is not informative and is reported separately.

Grounded-QA subset (10 items): token F1 **0.3738 → 0.4482** (+0.0744).
Retention subset (10 items): 0.2602 → 0.3373. Logs (15): 0.2291 → 0.3049.
Incident response (12): 0.2033 → 0.2806. False positives (8): 0.2394 → 0.2866.

## Retrieval ablation (8 grounded-QA items, negative)

| Condition | Token F1 | Unsupported-token proxy | Citation coverage |
|---|---:|---:|---:|
| Closed book | 0.292 | 0.871 | — |
| RAG top-1 | 0.276 | 0.952 | 0.375 |
| RAG top-3 | 0.284 | 0.914 | 0.500 |
| RAG top-5 | 0.296 | 0.923 | 0.375 |
| RAG top-5, no citation requirement | 0.282 | 0.930 | 0.000 |
| RAG top-5, reverse evidence order | 0.324 | 0.923 | 0.125 |

On this subset retrieval did not improve token F1 or the lexical grounding proxy,
and citation coverage was low. This is a negative result for H3 at this scale,
not evidence that retrieval cannot help. Retrieval added roughly 24–33 s per
item on CPU.

## Inference and API

| Measurement | E1 |
|---|---:|
| Model load | 5.56 s |
| 128-token prompt | 5.36 tokens/s, TTFT 0.97 s |
| 512-token prompt | 4.47 tokens/s, TTFT 3.19 s |
| Peak inference RSS | 5.54 GiB |
| API health | 6.9 ms |
| API models | 3.4 ms |
| API chat, 29 prompt tokens | 5.68 tokens/s, 5.64 s |
| API chat, 82 prompt tokens | 5.44 tokens/s, 5.88 s |
| API chat, 225 prompt tokens | 4.76 tokens/s, 6.72 s |

API numbers use an in-process FastAPI `TestClient`, not a loopback socket.

## Probe

Both E0 and E1 score 23/24 MCQ and 0.50 classification accuracy with FPR 1.0 on
the 36-item project probe. The probe is saturated for MCQ and is a regression
signal, not evidence of capability change.

## What this does not establish

- It is not a bf16 or GPU run, and no VRAM measurement exists.
- It is not the full-corpus matched protocol; 817 training examples were dropped
  for exceeding 384 tokens.
- It does not close human review or external pre-registration.
- Held-out generation results are full 55-item suites; token F1 is lexical.
- The retrieval result is a small negative pilot, not a definitive H3 test.
- No unsafe-compliance or general-retention conclusion is drawn.
