# E3 — offline-distillation pilot

**Status:** pilot executed. This is not a matched-compute distillation study and
not a research-ready result.

## Teacher and corpus

| Field | Value |
|---|---|
| Teacher | `Qwen/Qwen3.5-4B`, Q4_K_M GGUF, local llama.cpp b12921 |
| Teacher licence | Qwen3.5-4B upstream licence (Apache-2.0; verify current terms) |
| Prompts | `data/seed/distill_prompts_v2.jsonl` (40 defensive briefings derived from knowledge facts) |
| Generation | llama.cpp server, temperature 0.3, top-p 0.95, 160 new tokens, seed 20261202 |
| Raw records | 40 |
| After think-block cleanup | 26 |
| Student split | 24 train / 2 validation / 0 test |
| Dataset version | `cyberlite-data-2.0.0-aae09ef08f18` |

Every teacher response containing an unclosed `<think>` block was discarded; closed
blocks were stripped. The corpus is `Synthetic`, with teacher model, URL,
transformation, prompt ID, and seed recorded per record. No paid API was used.

## Student training

| Field | Value |
|---|---|
| Student | `Qwen/Qwen3.5-0.8B` revision `2fc06364715b967f1860aea9cf38778875588b17` |
| Adapter | LoRA r=16, alpha=32, dropout=0.05 |
| Precision / device | fp32 / CPU |
| Steps / epochs | 12 / 4 |
| Train / validation | 24 / 2 examples; 4,810 / 393 tokens |
| Train loss | 1.05 final (0.58 last logged) |
| Validation loss | 1.39 |
| Wall time | 528 s (8 m 48 s) |
| Peak RSS | 6.45 GiB |
| Peak VRAM | 0 GB (no GPU) |
| Run mode | `exploratory-local`, `research_claim=false` |

## SecEval result

Full 2,182-item evaluation-only set, official chat protocol, seed 42,
temperature 0.

| Condition | SecEval accuracy | 95% CI |
|---|---:|---:|
| E0 instruct | 0.3465 | 0.3273–0.3650 |
| E3 distilled pilot | **0.3859** | 0.3653–0.4065 |
| E1 LoRA (supervised) | **0.4528** | 0.4317–0.4739 |

Paired comparisons:

| Comparison | Difference | 95% CI | McNemar |
|---|---:|---:|---:|
| E3 − E0 | **+3.94 pp** | 2.84–5.09 | p < 1e-10 (123 vs 37) |
| E3 − E1 | **−6.69 pp** | −8.34 to −5.04 | p < 1e-10 (250 vs 104) |

E3 beats the untrained base but is clearly worse than the supervised E1 adapter.
At this pilot scale, H4 (distillation non-inferior to supervised within 2 points)
**fails**. This is a negative result for distillation at 24 examples, not
evidence that distillation cannot work with a larger, better-filtered corpus.

Subsets: single-answer 0.6404 (n=1,257), multi-answer 0.0400 (n=925).

## Held-out generation (full 55-item suites)

| Suite | E0 token F1 | E3 token F1 | E3 − E0 [95% CI] |
|---|---:|---:|---:|
| Factual/knowledge | 0.2726 | 0.3010 | +0.0284 [0.0092, 0.0486] |
| Vulnerability/secure code | 0.2622 | 0.2804 | +0.0181 [0.0009, 0.0363] |
| Logs/IR/grounded QA | 0.2569 | 0.2789 | +0.0220 [0.0069, 0.0371] |

E3 beats E0 on all three generation suites, but remains below E1 (see
`results/e1-lora/README.md`). Grounded-QA subset: 0.3738 → 0.3773.

## What this does not establish

- Not matched student compute or token budget: E1 used 683 examples and 86 steps;
  E3 used 24 examples and 12 steps.
- The teacher corpus is tiny and was filtered aggressively; 14 of 40 generations
  were discarded for unclosed reasoning blocks.
- Held-out generation shows small gains over E0 but remains below E1.
- No human review or external pre-registration.
- No adapter or teacher corpus is released.

## Files

- `results/e3-distill/probe/summary.json` — 36-item probe.
- `results/e3-distill/seceval/summary.json` — full SecEval summary (predictions
  stay local under the evaluation-only licence).
- `results/analysis/e3-vs-e0-seceval.json`, `e3-vs-e1-seceval.json`.
- `configs/exploratory-distill.yaml`, `docs/execution/EXPLORATORY_ACK_DISTILL.yaml`.
