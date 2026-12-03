# Task ledger

Status vocabulary: `Pending`, `In progress`, `Validating`, `Awaiting merge`,
`Verified complete`, `Blocked` (external prerequisite), `N/A` (documented
justification).

Every task lists the goal/roadmap item it advances, its dependencies, the
acceptance criteria, and the evidence that closes it. Evidence must exist in the
repository or be referenced by hash and local path; a plan is not evidence.

## Phase A — Control plane and audit

| ID | Task | Milestone | Depends | Acceptance | Evidence | Status |
|---|---|---|---|---|---|---|
| A1 | Create persistent execution records | G6 / Phase 5 | — | Master plan, tasks, state, experiments, blockers, decisions, PR ledger exist and are internally consistent | `docs/execution/*` | Verified complete |
| A2 | Record host capability and software versions | G2 / Phase 2 | — | CPU, RAM, GPU absence, torch/transformers versions, disk, and model revision measured on the host | `docs/execution/MASTER_PLAN.md`, `docs/hardware.md` | Verified complete |
| A3 | Complete gap audit vs GOALS/roadmap/paper | all | A1 | Every unchecked milestone and placeholder mapped to a task with file references | `docs/execution/TASKS.md`, `docs/execution/STATE.md` | Verified complete |
| A4 | Establish validation baseline | all | — | `ruff`, `ruff format --check`, `mypy`, unit tests, repo validation, progress check recorded | 256 tests pass; 23/45 milestones; see `STATE.md` | Verified complete |

## Phase B — Evaluation integrity

| ID | Task | Milestone | Depends | Acceptance | Evidence | Status |
|---|---|---|---|---|---|---|
| B1 | Adapt the frozen `cyberlite_eval_*` held-out schema to the evaluation harness | G3 | A4 | `scripts/evaluate.py --dataset data/evaluation/cyberlite_eval_*.jsonl` validates and scores MCQ and generation items; no dataset mutation; tests cover choice-id mapping, answer sets, evidence/logs, and generation references | `cyberlite/evaluation/harness.py`, `tests/test_heldout_eval.py`, dry-run output | Verified complete |
| B2 | Make evaluation resumable and output deterministic | G3 | B1 | Interrupted runs resume without re-scoring completed IDs; output directory and summary schema stable; tests | code + tests | Validating |
| B3 | Produce E0 held-out baseline measurements | G3 / Phase 2 | B1 | Full 55-item factual, vulnerability, and logs/IR suites plus 36-item probe scored; raw predictions, summary, CI, hardware, hashes preserved | `results/baseline/e0-*` | Validating |
| B4 | Benchmark access and licence ledger | G3 / Phase 2 | A3 | SecEval revision/licence/hash recorded; CyberSecEval access blocker documented with evidence; no restricted redistribution | `benchmarks/*/SOURCE.md`, `docs/evaluation.md` | Validating |

## Phase C — Data foundation and research gate

| ID | Task | Milestone | Depends | Acceptance | Evidence | Status |
|---|---|---|---|---|---|---|
| C1 | Licensing decision separating local training from redistribution | G1 | A3 | Every observed licence has a documented training decision, evidence URL, and release constraint; unresolved redistribution questions no longer masquerade as training prohibitions; fail-closed release gate remains | `docs/execution/DECISIONS.md`, `docs/dataset.md`, `data/manifests/.../license_report.*`, code + tests | Validating |
| C2 | Expand automated/AI review coverage and report residual human-review need | G1 | C1 | All accepted records receive deterministic checks; a stratified sample receives independent reviewer passes; human review is never claimed; quarantine reasons recorded | review report + ledger | Validating |
| C3 | Freeze the training dataset version and hashes for the run | G1 / G2 | C1, C2 | Manifest version, split counts, SHA-256, token statistics, contamination report, and config references agree | `data/manifests/...`, configs | Validating |
| C4 | Freeze the research protocol locally | G6 / Phase 5 | C3 | Dataset/eval versions, model revision, prompts, decoding, seeds, matrix, analysis rules, and hashes recorded; external registration limitation explicit | `docs/preregistration.md`, `docs/execution/EXPERIMENTS.md` | Validating |
| C5 | Explicit exploratory-training acknowledgement | G2 | C1, C2, C4 | A clearly labelled path allows local exploratory training while the research-release gate stays blocked; metadata records `research_claim=false`; no silent bypass | config + preflight code + tests | Validating |

## Phase D — Training and experiments

| ID | Task | Milestone | Depends | Acceptance | Evidence | Status |
|---|---|---|---|---|---|---|
| D1 | Verify E0 base/instruct reference | G2/G3 | B3 | E0 SecEval + held-out + probe + throughput reproduced or reconciled from raw predictions | `results/baseline/*` | Validating |
| D2 | Train E1 LoRA on CPU at the frozen data version | G2 | C3, C5 | Real adapter checkpoint, effective config, loss curve, step time, RAM, duration; inference works | `runs/e1-lora/`, `results/e1-lora/` | Validating |
| D3 | Attempt and document E2 4-bit QLoRA-equivalent | G2 | C5 | A genuine 4-bit local path is attempted (bitsandbytes CPU, torchao int4, GGUF/QAT); if unsupported, the exact failure and alternative are recorded; no mislabelling | `docs/execution/EXPERIMENTS.md`, run logs | Validating |
| D4 | E3 offline distillation with a licensed local teacher | G5 | C5, D2 | Teacher provenance/licence, prompts, generation config, corpus filter, student training, matched-compute comparison | `runs/e3-*`, results | Validating |
| D5 | E4 retrieval ablations | G5 | D2 or E0 | BM25 corpus, top-k/citation/ordering ablations, grounding metrics, untrusted-instruction tests | `results/e4-rag/` | Validating |
| D6 | E5 quantisation parity | G4 | D2 | fp32/fp16/int8/4-bit/GGUF where supported; quality, memory, latency; thresholds enforced; unsupported cells labelled | `results/e5-quant/` | Validating |
| D7 | E6 CPU deployment profile | G4 | D2 | load time, TTFT, prefill, generation tok/s, RSS, storage, context scaling, API latency, offline check | `results/e6-cpu/` | Validating |
| D9 | Run full 55-item held-out E0/E1/E3 evaluations | G3 | D2, D4 | All three suites at n=55 for E0, E1, E3; paired comparisons and updated results | `results/*/factual|vulnerability|logs_ir`, `results/analysis/full55-*` | Verified complete |
| D10 | Run LoRA rank and sequence-length ablations | G2 | D2 | Matched r=8/r=32 and seq=256 runs on the E1 data; probe and 500-item SecEval comparison | `runs/ablation-*`, `results/ablation-*` | Verified complete |
| D11 | Run full grounded-QA evidence-order/citation ablation | G5 | D5 | All 10 grounded-QA items, closed-book/top-k/citation/order conditions | `results/e4-rag-grounded/` | Verified complete |
| D12 | Probe CPU 4-bit QLoRA training | G2 | C5 | One real bnb 4-bit LoRA optimizer step on CPU, or a timed-out/error record | `results/e2-qlora-cpu/probe.json` | Verified complete |
| D13 | Train a matched CPU 4-bit QLoRA checkpoint | G2 | D12 | Same data/steps as E1; full SecEval and H2 retention comparison | `runs/e2-qlora/`, `results/e2-qlora/` | In progress |
| D8 | E7 optional larger-model control | G6 | D1–D7 | Only if licensing and RAM allow; must not delay primary matrix; otherwise documented N/A | decision record | Pending |

## Phase E — Analysis, paper, release

| ID | Task | Milestone | Depends | Acceptance | Evidence | Status |
|---|---|---|---|---|---|---|
| E1 | Statistical analysis from committed artifacts | G3 | D2–D7 | Bootstrap CIs, paired tests, effect sizes, multiplicity, failed-run reporting; reproducible script | `results/analysis/` | Validating |
| E2 | Generate result tables and figures | G6 | E1 | Tables/figures generated from artifacts, no hand-typed numbers | `results/tables/`, `paper/figures/` | Pending |
| E3 | Complete the paper | G6 | E2 | Every placeholder replaced by a measurement or explicit limitation; PDF builds locally | `paper/main.pdf` | Pending |
| E4 | Update cards, README, docs, website | G6 | E3 | Claims match measurements; limitations and blocked items explicit | docs + web | Pending |
| E5 | Reproducibility archive and release | G6 | E3, E4 | Clean-install validation, manifest/checkpoint inventory with hashes, tag and release notes | archive + release | Pending |

## Continuously maintained

| ID | Task | Acceptance | Status |
|---|---|---|---|
| X1 | Keep `STATE.md` current after every merge | Branch, commit, queue, environment match reality | In progress |
| X2 | Keep `PR_LEDGER.md` current | Every PR has URL, merge commit, checks, outcome | In progress |
| X3 | Never commit weights, bulk data, restricted items, credentials | `git status`, `.gitignore`, review | In progress |
| X4 | Keep progress block and changelog fresh | `make progress-check` passes; entry under Unreleased | In progress |
