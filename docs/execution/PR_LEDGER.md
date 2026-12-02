# Pull-request ledger

Every meaningful change is integrated through a PR. Record the branch, PR URL,
merge commit, required checks, and the evidence produced. Nothing is marked
merged until the merge commit is verified on `main`.

| # | Branch | Task IDs | PR | Merge commit | Checks | Outcome |
|---|---|---|---|---|---|---|
| 17 | `agent/execution-plan` | A1–A4 | https://github.com/braydos-h/CyberLite/pull/17 | `c106980` | Python 3.11/3.12 pass | Persistent execution records merged |
| 18 | `agent/eval-heldout-adapter` | B1 | https://github.com/braydos-h/CyberLite/pull/18 | `737d215` | Python 3.11/3.12 pass | Held-out schema adapter merged |
| 19 | `agent/exploratory-training-gate` | C1, C5 | https://github.com/braydos-h/CyberLite/pull/19 | `0f66d20` | Python 3.11/3.12 pass | Licensing split, runtime gate, exploratory mode, CPU preflight fixes merged |
| 20 | `agent/e4-rag-evaluation` | D5 | https://github.com/braydos-h/CyberLite/pull/20 | `f90e322` | Python 3.11/3.12 pass | Retrieval index, RAG evaluation, ablation runner merged |
| 21 | `agent/eval-resume` | B2 | https://github.com/braydos-h/CyberLite/pull/21 | `0f66d20` | Python 3.11/3.12 pass | Resumable evaluation merged |
| 22 | `agent/benchmark-source-record` | B4 | https://github.com/braydos-h/CyberLite/pull/22 | `737d215` | Python 3.11/3.12 pass | Benchmark source and access records merged |
| 23 | `agent/e6-cpu-benchmark` | D7 | https://github.com/braydos-h/CyberLite/pull/23 | `768793b` | Python 3.11/3.12 pass | CPU/API deployment measurement tooling merged |
| 24 | `agent/freeze-protocol` | C3, C4 | https://github.com/braydos-h/CyberLite/pull/24 | `b5f9c2b` | Python 3.11/3.12 pass | Local protocol freeze merged |
| 25 | `agent/paper-claims` | E3 | https://github.com/braydos-h/CyberLite/pull/25 | `8f8a7c1` | Python 3.11/3.12 pass | Paper claims and hypotheses aligned |
| 26 | `agent/automated-review` | C2 | pending | — | pending | Deterministic review coverage for all accepted records |
