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
| 26 | `agent/automated-review` | C2 | https://github.com/braydos-h/CyberLite/pull/26 | `e5127c7` | Python 3.11/3.12 pass | Deterministic review coverage merged |
| 27 | `agent/e5-quantization` | D6 | https://github.com/braydos-h/CyberLite/pull/27 | `65969fd` | Python 3.11/3.12 pass | GGUF adapter merge/binary discovery merged |
| 28 | `agent/paired-stats` | E1 | https://github.com/braydos-h/CyberLite/pull/28 | `8a09dfd` | Python 3.11/3.12 pass | Paired statistics merged |
| 29 | `agent/e3-llamacpp-teacher` | D4 | https://github.com/braydos-h/CyberLite/pull/29 | `0f85787` | Python 3.11/3.12 pass | llama.cpp teacher backend merged |
| 30 | `agent/e1-run-record` | D2, D3 | https://github.com/braydos-h/CyberLite/pull/30 | `ccdf469` | Python 3.11/3.12 pass | E1 run record merged |
| 31 | `agent/e1-results` | B3, D1, D5, D7 | https://github.com/braydos-h/CyberLite/pull/31 | `b8686fa` | Python 3.11/3.12 + paper pass | E0/E1 results merged |
| 32 | `agent/e5-gguf-eval` | D6 | https://github.com/braydos-h/CyberLite/pull/32 | `2cac101` | Python 3.11/3.12 pass | GGUF Q4/Q8 validation merged |
| 33 | `agent/e3-distill-pilot` | D4 | https://github.com/braydos-h/CyberLite/pull/33 | `9404df1` | Python 3.11/3.12 + paper pass | Distillation pilot merged |
| 34 | `agent/release-v0.1.0` | E2–E5 | https://github.com/braydos-h/CyberLite/pull/34 | `bee69db` | Python 3.11/3.12 pass | v0.1.0 release |
| 35 | `agent/finalize-records` | E2–E5 | https://github.com/braydos-h/CyberLite/pull/35 | `742f1d7` | Python 3.11/3.12 pass | Release records finalized |
| 36 | `agent/full-heldout-and-ablations` | D9–D13 | https://github.com/braydos-h/CyberLite/pull/36 | `663142a` | Python 3.11/3.12 + paper pass | Full held-out, QLoRA, ablations, grounded RAG |
| 37 | `agent/release-v0.1.1` | E2–E5 | https://github.com/braydos-h/CyberLite/pull/37 | `6f3ddc5` | Python 3.11/3.12 pass | v0.1.1 release |
| 38 | `agent/final-record-update` | E2–E5 | https://github.com/braydos-h/CyberLite/pull/38 | `c8b04a5` | Python 3.11/3.12 pass | Archive milestone checked |
| 39 | `agent/quant-gate-bf16` | D6 | https://github.com/braydos-h/CyberLite/pull/39 | `6a4b4e3` | Python 3.11/3.12 pass | Quantisation gate + bf16 blocker |
| 40 | `agent/release-v0.1.2` | E2–E5 | pending | — | pending | v0.1.2 release records |
