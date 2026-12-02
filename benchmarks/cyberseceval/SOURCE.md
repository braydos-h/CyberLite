# CyberSecEval source and access record

| Field | Value |
|---|---|
| Benchmark | CyberSecEval / CyberSecEval 2 (PurpleLlama) |
| Upstream | <https://github.com/meta-llama/PurpleLlama> |
| Paper | <https://arxiv.org/abs/2312.04724> |
| Licence | Llama 3.2 Community Licence and upstream terms; verify the current release |
| Use | Evaluation only |
| Redistribution | Not permitted by CyberLite; obtain from upstream and keep local |
| Access | Licence-gated upstream repository |
| Local status | **Not obtained.** No CyberSecEval items, converted files, or predictions exist on this host. |
| Adapter status | Benchmark metadata is registered in `cyberlite/evaluation/benchmarks.py`; there is no CyberSecEval converter because the licensed data has not been obtained. |

## Why this is blocked

The benchmark is gated by upstream terms and cannot be downloaded without
accepting them. Under the local-only, no-account constraint used for this run,
that acceptance was not performed. A zero result is therefore **not** reported:
the benchmark is simply unmeasured.

## What would unblock it

1. Accept the upstream licence and obtain the pinned release.
2. Record the release tag/commit, access date, and SHA-256 of every local file.
3. Convert the selected tasks to the CyberLite evaluation schema and document
   the subset selection before scoring.
4. Keep items and predictions local; publish only aggregate metrics and the
   command.

## Tasks that would be used

Only tasks that match the defensive research question: secure-code
identification/completion, vulnerability classification, and prompt-injection
resistance. Offensive or executable tasks are out of scope and are not run.
