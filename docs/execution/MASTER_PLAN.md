# Master plan

## Mission

Complete CyberLite — a sub-billion-parameter defensive-security language model
research project — through implementation, local training, evaluation,
documentation, and a reproducible research release, without cloud GPUs, paid
APIs, or fabricated results.

North-star question: can `Qwen/Qwen3.5-0.8B` be post-trained into a useful
defensive-security assistant using LoRA, QLoRA, offline distillation, retrieval,
and quantisation while remaining practical on consumer hardware?

## Host envelope (measured 2026-12-02)

| Resource | Value |
|---|---|
| OS / kernel | Ubuntu, Linux 6.8.0-151-generic, x86_64 |
| CPU | Intel Core i5-9500T, 6 physical cores, 1 thread/core, 2.2 GHz base / 3.7 GHz max |
| SIMD | AVX2, FMA, F16C; no AVX-512 |
| RAM / swap | 15 GiB / 4 GiB |
| Accelerator | none; `nvidia-smi` absent, `torch.cuda.is_available() == False` |
| PyTorch | 2.15.0+cpu, 6 threads |
| Transformers / PEFT / Accelerate | 5.24.1 / 0.22.0 / 1.16.0 |
| Disk | 466 GB volume, ~346 GB free |
| Model cache | `Qwen/Qwen3.5-0.8B` at pinned revision `2fc06364715b967f1860aea9cf38778875588b17` |
| Optional backends | bitsandbytes 0.50.2, torchao 0.18.0 (installed, CPU only) |

Consequences:

- **No CUDA, no VRAM measurement.** CUDA memory targets (4/6/8/12/16 GB) can only
  be reported as constrained-budget tests or documented as unavailable. They are
  never reported as physical GPU measurements.
- **bf16 training is not assumed.** The training loader deliberately uses fp32 on
  CPU. Any reduced-precision CPU run must be labelled by its real dtype.
- **QLoRA via bitsandbytes is not available** in this pipeline on CPU. E2 must
  either use a genuinely different local 4-bit path (e.g. torchao/int4
  weight-only inference or a llama.cpp GGUF student) or be reported as blocked
  for training with the attempted alternatives documented.
- **Throughput is the constraint.** A 2-step, 256-token CPU smoke run took 26.5 s
  of optimisation (10.45 s/step). Full-length runs are budgeted from measured
  step time, not guessed.

## Execution phases

The plan is dependency-ordered. Phases may overlap only when they do not contend
for the same CPU/disk resource or corrupt a measurement.

### Phase A — Control plane and audit

- A1 persistent execution records (this directory)
- A2 host capability report and reproducibility snapshot
- A3 gap audit against GOALS/roadmap/paper
- A4 validation baseline (lint, format, mypy, tests, repo validation, progress)

### Phase B — Evaluation integrity (unblocks all science)

- B1 held-out schema adapter so `scripts/evaluate.py` can score the three frozen
  `cyberlite_eval_*` sets, not just benchmark-schema files
- B2 resumable evaluation and deterministic output directories
- B3 baseline E0 scoring on every held-out suite + probe + SecEval
- B4 benchmark access/licence ledger (CyberSecEval, SecEval)

### Phase C — Data foundation and research gate

- C1 license decision: separate *local training use* from *redistribution*
  obligations, with evidence and explicit release constraints
- C2 full automated/AI review coverage for accepted records; human review remains
  a labelled external requirement
- C3 frozen dataset version and manifest for the training run
- C4 frozen research protocol (local commitment; external registration recorded
  as unavailable)
- C5 exploratory-training acknowledgement path that never claims research
  readiness

### Phase D — Training matrix

- D1 E0 baseline verification (already partly measured)
- D2 E1 fp32/CPU LoRA (real run; record step time, loss, RAM, duration)
- D3 E2 4-bit student path (torchao/int4 or GGUF; if training is impossible,
  document the attempt and the negative engineering result)
- D4 E3 offline distillation with a licensed local teacher
- D5 E4 retrieval and RAG ablations (no training required)
- D6 E5 quantisation parity (fp32/fp16/int8/4-bit/GGUF where genuinely supported)
- D7 E6 CPU deployment profile (latency, TTFT, RSS, context scaling, API)
- D8 E7 optional larger-model control only if it fits and does not delay D1–D7

### Phase E — Analysis, paper, release

- E1 statistics: bootstrap CIs, paired tests, multiplicity, failed runs
- E2 results tables and figures generated from committed artifacts
- E3 paper placeholders replaced with measurements or explicit limitations
- E4 model card, dataset card, README, website, reproducibility archive
- E5 clean-install validation, tag, release notes

## Pull-request discipline

Every change goes through a task branch and a PR, including documentation-only
work. Each PR records objective, task/milestone, commands run, test results,
evidence, limitations, reproducibility, and an acceptance checklist. Required
checks are never disabled. The execution ledger is updated after each merge.

## Resume protocol

1. Read `STATE.md` and `PR_LEDGER.md`.
2. `git fetch origin && git checkout main && git pull --ff-only`.
3. Compare `git log --oneline -10` with the ledger; reconcile any drift.
4. Pick the first `Pending` task whose dependencies are satisfied.
5. Run the full validation gate before opening a PR.
6. Update all execution records in the same PR as the work.
