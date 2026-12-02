# Decision log

Substantial technical and scientific decisions, with context and consequence.
Routine choices are not logged.

## D-001 — Local-only compute, no cloud or paid APIs

**Date:** 2026-12-02
**Decision:** All training, evaluation, and benchmarking run on the host. No
cloud GPU, paid model API, or hardware purchase.
**Reason:** Explicit project constraint; reproducibility and cost honesty.
**Consequence:** No CUDA claims. E2/E5/E7 may be partially blocked. Throughput is
measured, not estimated.

## D-002 — Report the real dtype on CPU

**Date:** 2026-12-02
**Decision:** CPU training uses fp32 because the loader forces it; no run is
labelled bf16 unless bf16 kernels actually executed.
**Reason:** Precision mislabelling invalidates the comparison.
**Consequence:** E1 is an fp32 CPU LoRA run in this environment, not the
pre-registered bf16 condition. The deviation is recorded.

## D-003 — Held-out evaluation schema gets a first-class adapter

**Date:** 2026-12-02
**Decision:** Extend the evaluation harness to read the frozen
`cyberlite_eval_*.jsonl` schema (suite/task_family/choices-as-objects/logs)
instead of rewriting the frozen files.
**Reason:** Rewriting frozen evaluation data would break hashes and comparability;
the harness must meet the data where it is.
**Consequence:** B1 becomes a prerequisite for all held-out scoring.

## D-004 — Distinguish local training use from redistribution

**Date:** 2026-12-02 (implemented in `agent/exploratory-training-gate`)
**Decision:** The licence gate should decide two separate questions: (a) is
local research training permitted, and (b) may derived text or weights be
redistributed? A "no" on (b) does not automatically mean "no" on (a).
**Reason:** The current gate conflates unsettled redistribution questions with
training prohibitions, blocking all research without improving release safety.
**Consequence:** Training may proceed under explicit no-redistribution terms;
the release gate stays fail-closed. No legal advice is claimed.

## D-005 — Exploratory runs are labelled, never promoted

**Date:** 2026-12-02 (implemented in `agent/exploratory-training-gate`)
**Decision:** Add an explicit acknowledgement for local exploratory training
when human review or external pre-registration is unavailable. Such runs record
`research_claim=false` and are reported separately from research-ready results.
**Reason:** The project must make progress without pretending a human review
happened or that a local freeze is external registration.
**Consequence:** The research gate is not weakened; exploratory evidence is
clearly bounded.

## D-006 — Teacher choice for E3

**Date:** 2026-12-02 (proposed)
**Decision:** Prefer a locally runnable, permissively licensed teacher
(`Qwen/Qwen3.5-4B` base or a quantised GGUF build) over the 0.8B student as its
own teacher.
**Reason:** Self-distillation would not test the teacher-data hypothesis.
**Consequence:** If the 4B model cannot run within 15 GiB RAM, E3 is reported as
blocked or run at a smaller, explicitly labelled scale.

## D-007 — No fabricated hardware classes

**Date:** 2026-12-02
**Decision:** 4/6/8/12/16 GB VRAM targets are reported only as planning
estimates or constrained-memory tests on this host. They are never called GPU
measurements.
**Reason:** The host has no GPU.
**Consequence:** H5 is reported as untested or as a CPU-deployment analogue,
with the limitation stated.
