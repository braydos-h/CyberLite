# Execution records

This directory is the persistent operating memory for autonomous completion of
CyberLite. It exists so that a later session can resume without re-discovering
state or repeating finished work.

Start with:

1. [`STATE.md`](STATE.md) — where the project is right now.
2. [`MASTER_PLAN.md`](MASTER_PLAN.md) — dependency-ordered plan and hardware
   envelope.
3. [`TASKS.md`](TASKS.md) — every outstanding task, acceptance criteria, and
   evidence.
4. [`EXPERIMENTS.md`](EXPERIMENTS.md) — the E0–E7 matrix and its real status.
5. [`BLOCKERS.md`](BLOCKERS.md) — what cannot be closed on this host and why.
6. [`DECISIONS.md`](DECISIONS.md) — technical decisions and rationale.
7. [`PR_LEDGER.md`](PR_LEDGER.md) — every branch/PR, merge commit, and result.

Rules:

- A task is **Verified complete** only when its evidence is committed or
  published and the mandatory checks pass.
- A run that was not executed is never recorded as a result. Negative and
  partial runs are recorded as such.
- Large artifacts (weights, adapters, raw datasets, predictions under
  restricted licences, logs) stay outside Git. The records point to local paths,
  hashes, and commands.
- Update `STATE.md` and `TASKS.md` after every merged pull request.
