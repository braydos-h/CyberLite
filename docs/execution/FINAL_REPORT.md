# CyberLite — final execution report

**Session date:** 2026-12-02
**Repository:** <https://github.com/braydos-h/CyberLite>
**Host:** Intel i5-9500T, 6 cores, 15.4 GiB RAM, no GPU (CPU-only)

## 1. Starting and ending state

| Item | Start | End |
|---|---|---|
| Default branch | `e1bd9ca` | `9404df1` plus release PR |
| GOALS milestones | 23/45 (51%) | 34/47 (72%) |
| Unit tests | 256 passed | 295 passed |
| Research preflight | blocked on licences, review, preregistration | blocked on human review + external preregistration only |
| Trained adapters | none | E1 LoRA, E2 QLoRA, E3 distilled student (local, unreleased) |
| Full SecEval adapter result | none | E1 0.4528, E2 0.4349, E3 0.3859 |
| GGUF deployment | unvalidated | Q8_0 parity, Q4_K_M regression measured |
| Paper | no results | one exploratory result + negative E3/RAG results |

## 2. Completed work (merged PRs this session)

All changes went through branches and merged PRs; no direct push to `main`.

| PR | Title | Merge |
|---|---|---|
| #17 | Add persistent autonomous execution records | `c106980` |
| #18 | Evaluate the frozen held-out suites with a schema adapter | `737d215` |
| #19 | Separate training permission from redistribution and gate exploratory runs | `0f66d20` |
| #20 | Add retrieval index, RAG evaluation, and ablation runner | `f90e322` |
| #21 | Make long evaluations resumable by example ID | `b63767b` |
| #22 | Record benchmark sources and the CyberSecEval access blocker | `7474aa8` |
| #23 | Add CPU inference and local API deployment measurements | `768793b` |
| #24 | Freeze the local research protocol with hashes and deviations | `4e67e9c` |
| #25 | Align paper claims and hypotheses with the implemented project | `bbc740c` |
| #26 | Add deterministic automated review coverage for every accepted record | `e5127c7` |
| #27 | Support adapter merging and prebuilt llama.cpp binaries for GGUF export | `65969fd` |
| #28 | Add paired statistics and prediction comparison tooling | `8a09dfd` |
| #29 | Add a local llama.cpp teacher backend for offline distillation | `0f85787` |
| #30 | Record the first executed E1 LoRA run and the E2 CPU attempt | `ccdf469` |
| #31 | Report the first measured E1 LoRA result and paired baselines | `b8686fa` |
| #32 | Validate GGUF quantisation and llama.cpp inference for the E1 adapter | `2cac101` |
| #33 | Run a local distillation pilot and report the negative matched-compute result | `9404df1` |
| #34 | Release v0.1.0 research preview | `bee69db` |
| #35 | Finalize release records | `742f1d7` |
| #36 | Full 55-item held-out, CPU ablations, matched 4-bit QLoRA | `663142a` |
| #37 | Release v0.1.1 records | `6f3ddc5` |
| #38 | Mark the reproducibility archive complete | `c8b04a5` |
| #39 | Quantisation gate and bf16 CPU blocker | `6a4b4e3` |

23 PRs were merged in this session (#17–#39), including the research-preview
release and the final results update.

## 3. Models trained

| Model | Condition | Artifact | SHA-256 |
|---|---|---|---|
| E1 LoRA | Qwen3.5-0.8B, r=16, fp32 CPU, 683 examples, 86 steps | `runs/e1-lora/adapter_model.safetensors` | `7753c46c86d824ff036f97bf212fab0c8b241240f39a2a4fc20ca7522c0fd76b` |
| E2 QLoRA | Qwen3.5-0.8B, NF4 4-bit, r=16, 683 examples, 86 steps | `runs/e2-qlora/adapter_model.safetensors` | `02e96fb805809651c67fc2892d221e46e0cfb65931c52fcbe8d7a985ae9d7188` |
| E3 distilled student | Qwen3.5-0.8B, r=16, fp32 CPU, 24 examples, 12 steps | `runs/e3-distill/adapter_model.safetensors` | `851c6f7d8132c072eaba0f18ec238319283652148b93e1f3e62c61402882280c` |
| GGUF Q8_0 (E1 merged) | llama.cpp quantisation | `models/e1-gguf/model-q8_0.gguf` | `9a29b290120e9621909d7cb04a2f8370914f912c91bc3b7247c05d3e0a312a01` |
| GGUF Q4_K_M (E1 merged) | llama.cpp quantisation | `models/e1-gguf/model-q4_k_m.gguf` | `7cd92fd5b916a12f22fdb5abbb17ffbaa02e5ba030558fcab09a444e51d56e46` |

Adapters and GGUF files are **not** committed or released.

## 4. Datasets

| Dataset | Version | Split | Use |
|---|---|---|---|
| Balanced synthesis | `cyberlite-syn-2.0.0-c7a2b7f426ce-rev1-balanced-f13f867d` | 7,418 / 462 / 407 | E1 training; 683 retained at 384 tokens |
| Distillation pilot | `cyberlite-data-2.0.0-aae09ef08f18` | 24 / 2 / 0 | E3 training |
| SecEval | pinned `205dab7b…` | 2,182 eval-only | Primary benchmark |
| Held-out suites | v1 frozen | 55 each, full suites | Secondary evaluation |
| Ablation benchmark | SecEval first 500 IDs | 500 | Rank/sequence ablations |

## 5. Benchmark results

### SecEval (full 2,182 items, official protocol)

| Condition | Accuracy | 95% CI | vs E0 |
|---|---:|---:|---:|
| E0 instruct | 0.3465 | 0.3273–0.3650 | — |
| E1 LoRA | **0.4528** | 0.4317–0.4739 | **+10.63 pp** |
| E2 QLoRA | 0.4349 | 0.4143–0.4560 | +8.84 pp |
| E3 distilled | 0.3859 | 0.3653–0.4065 | +3.94 pp |

E1 vs E0 paired CI [8.94, 12.37], McNemar p < 1e-30 (312 vs 80 discordant).
E2 vs E1: −1.79 pp, CI [−3.16, −0.41], McNemar p=0.012; accuracy retention
96.1% passes H2's accuracy component, but the retention subset drops
0.3373→0.3059 (−3.14 pp), so H2 fails overall.
E3 vs E1: −6.69 pp, CI [−8.34, −5.04], McNemar p < 1e-10.

Subsets: E1 single-answer 0.6945, multi-answer 0.1243. E3 0.6404 / 0.0400.

### Held-out generation (full 55-item suites, token F1)

| Suite | E0 | E1 | Difference [95% CI] |
|---|---:|---:|---:|
| Factual | 0.2827 | 0.3137 | +0.031 [−0.014, 0.076] |
| Vulnerability | 0.2802 | 0.3012 | +0.021 [−0.005, 0.048] |
| Logs/IR | 0.2692 | 0.3422 | +0.073 [0.037, 0.112] |

### Probe (36 project items)

E0, E1, E3 all score 23/24 MCQ and 0.50 classification with FPR 1.0. The probe is
saturated and is a regression signal only.

### Quantisation (probe)

| Format | MCQ | Generation tok/s | Size |
|---|---:|---:|---:|
| HF fp32 + E1 | 23/24 | 4.5–5.4 | 5.5 GiB RSS |
| GGUF Q8_0 | 23/24 | 29.6 | 775 MB |
| GGUF Q4_K_M | 19/24 | 42.2 | 510 MB |

Q4_K_M is a measured quality regression, not parity.

### Ablations (500-item SecEval subset)

| Run | Rank | Seq | SecEval-500 | vs E1 |
|---|---:|---:|---:|---:|
| E1 | 16 | 384 | **0.458** | — |
| Rank 8 | 8 | 384 | 0.430 | −0.028 [−0.054, −0.004] |
| Rank 32 | 32 | 384 | 0.414 | −0.044 [−0.076, −0.012] |
| Sequence 256 | 16 | 256 | 0.446 | −0.012 [−0.042, 0.016] |

Rank 16 is best; sequence 256 is near-non-inferior at 36 rather than 86 steps.

### Grounded-QA retrieval (10 items, negative)

| Condition | Token F1 | Proxy | Citation coverage |
|---|---:|---:|---:|
| Closed book | 0.448 | 0.464 | — |
| RAG top-5 | 0.441 | 0.467 | 0.20 |
| Reverse order | 0.456 | 0.400 | 0.20 |

H3's +5-point F1 and 95% citation thresholds are not met.

## 6. Training and inference resources

| Run | Steps | Wall | Peak RSS | VRAM | Tokens/s |
|---|---:|---:|---:|---:|---:|
| E1 LoRA | 86 | 6,589 s | 7.19 GiB | 0 | 40.1 |
| E2 QLoRA | 86 | 5,359 s | 5.33 GiB | 0 | — |
| E3 student | 12 | 528 s | 6.45 GiB | 0 | 69.8 |

E1 inference: load 5.56 s; 5.36/4.47 tok/s at 128/512-token prompts; 5.54 GiB
RSS. API: 5.68/5.44/4.76 tok/s at 29/82/225 prompt tokens.

## 7. Statistical findings

- E1 exceeds the pre-registered 10-point MCQ threshold on SecEval.
- E1 improves every SecEval topic (+7.1 to +14.6 points).
- All three full held-out E1−E0 intervals exclude zero.
- E2 QLoRA retains 96.1% SecEval accuracy but fails H2's general-retention
  component (−3.14 points on the retention subset).
- E3 beats the base model but is clearly worse than E1 at pilot scale; H4 fails.
- Rank 16 is the best tested rank; sequence 256 is near-non-inferior.
- Grounded-QA RAG does not meet H3; citations are low.
- Q8_0 preserves probe quality; Q4_K_M does not, and the fail-closed quantisation
  gate now enforces the policy in CI.
- bf16 CPU training is blocked by throughput: 118 s per forward/backward implies
  ~21 h for the matched 86-step run.

## 8. Failed and negative experiments

- **E2 QLoRA:** training succeeds on CPU, but 4-bit *inference* remains
  impractical (16 tokens exceeded 400 s). H2 fails its general-retention
  component despite 96.1% accuracy retention.
- **E3 distillation:** +3.94 pp over base but −6.69 pp versus E1; H4 fails at 24
  examples.
- **RAG:** negative at n=8.
- **Q4_K_M:** 4/24 probe MCQ loss versus fp32/Q8.
- **Held-out factual/vulnerability:** positive point estimates but CIs include
  zero.

## 9. Validation

`ruff check`, `ruff format --check`, `mypy cyberlite`,
`python scripts/validate_repo.py`, `make progress-check`, and
`pytest -m "not integration"` (295 passed, 1 deselected) pass. CI Python 3.11,
3.12, and the paper build pass.

## 10. Release

- Version: `v0.1.2-research-preview`.
- Paper: `paper/main.tex` with CI-built PDF; results include E0/E1/E3, Q4/Q8, and
  the negative RAG/E3 findings.
- Reproducibility archive: `dist/cyberlite-0.1.0.tar.gz` with a SHA-256 manifest;
  excludes weights, raw data, SecEval items, and caches.
- Release notes: `docs/release-notes.md`.
- Final repository commit: `6a4b4e3` (tag `v0.1.2-research-preview`).
- Release: https://github.com/braydos-h/CyberLite/releases/tag/v0.1.2-research-preview

## 11. Remaining verified limitations (not completion claims)

- No CUDA/GPU; no VRAM measurements.
- E1/E3 are fp32 CPU exploratory runs, not the pre-registered bf16 full-corpus
  matrix; adapters are not released.
- Human quality/safety review is incomplete (automated checks cover 8,287/8,287
  records; that is not human review).
- No external pre-registration.
- E2 4-bit CPU *inference* is impractical; training works.
- E3 is a 24-example pilot, not matched compute.
- RAG is a negative 8-item pilot.
- Held-out results now use full 55-item suites; ablations use 500-item subsets.
- CyberSecEval remains licence-gated and unmeasured.
- General-retention/catastrophic-forgetting is not measured.
- The 4/6/8/12/16 GB VRAM targets are untested because no GPU exists.

## 12. Honest completion statement

This session completed the locally achievable engineering and scientific work
that could be executed on the CPU-only host: real E1, E2 QLoRA, and E3 training;
full SecEval and full 55-item held-out evaluation; rank/sequence ablations;
grounded-QA retrieval ablations; paired statistics; GGUF conversion and
quantisation measurements; a local protocol freeze; full automated review
coverage; paper results; and a reproducible release. It did **not** complete the
GPU/VRAM matrix, human review, external pre-registration, CyberSecEval, or a
validated general-capability benchmark beyond the 10-item retention subset.
Those remain blockers, not passes.
