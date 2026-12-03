# Project state

Last updated: 2026-12-02 (initial autonomous execution session)

## Snapshot

| Item | Value |
|---|---|
| Default branch | `main` at `e1bd9ca` (merge of PR #16, dataset expansion) |
| Working branch | `agent/release-v0.1.1` |
| Upstream | `https://github.com/braydos-h/CyberLite` |
| Repository permission | ADMIN, default branch unprotected, no rulesets |
| Open PRs / issues | none at session start |
| Progress block | 33/47 milestones (70%) |
| Tests | 256 passed, 1 deselected (`not integration`) |
| Lint/format/mypy/repo validation | pass at session start |
| Research preflight | **blocked**: unresolved licences, human review pending, external pre-registration absent |
| Hardware | CPU-only: 6-core i5-9500T, 15 GiB RAM, no NVIDIA GPU |
| Pinned model | `Qwen/Qwen3.5-0.8B` revision `2fc06364715b967f1860aea9cf38778875588b17` (cached locally) |

## Verified capabilities at session start

- Licensed, versioned pilot corpus (`pilot-v2`, 7,188 accepted records) with
  manifests, quality/contamination/licence reports, and fail-closed training
  integration gates.
- Deterministic synthesis expansion (15,590 accepted records) with reviews,
  dedup, contamination screens, and mixture tooling; independent review is
  sampled, not complete.
- LoRA/QLoRA training pipeline with checkpoint resumption and fingerprint
  verification; CPU smoke run validated end to end.
- Inference engine, streaming, OpenAI-compatible API, BM25 retrieval, RAG.
- Evaluation harness with bootstrap intervals and multi-select MCQ scoring;
  SecEval adapter and a measured E0 SecEval baseline.
- Paper scaffold, model card, dataset card, website, CI, and reproducibility
  documentation.
- E0 CPU inference snapshot: 5.79–6.63 tok/s and 1.12–2.59 s TTFT on the probe.

## Open gaps identified at session start

1. The three frozen `cyberlite_eval_*` held-out files use a different schema from
   the evaluation harness, so the model cannot yet be scored on them (B1).
2. Research preflight fails on unresolved licences, human review, and external
   pre-registration (C1–C5).
3. No trained adapter, QLoRA checkpoint, distilled student, RAG ablation,
   quantisation parity study, or CPU deployment profile exists (D2–D7).
4. Paper results and most GOALS checkboxes remain pending (E1–E5).
5. No benchmark access record for CyberSecEval (B4).
6. CPU-only host: no CUDA measurements are possible; QLoRA-via-bitsandbytes is
   unavailable and must be replaced or reported as blocked.

## Immediate queue

1. Commit and merge the E1/E0 results, analysis, paper table, and model card.
2. Attempt E5 GGUF conversion of the merged E1 adapter and measure CPU parity.
3. Run a small E3 teacher corpus and student comparison if time permits.
4. Replace remaining paper placeholders or mark explicit limitations.
5. Build the reproducibility archive and release notes.
6. Final report with all merged PRs, hashes, results, and blockers.

## Measured headline

Full SecEval exact-set accuracy: E0 instruct **0.3465** (95% CI 0.3273–0.3650)
to E1 LoRA **0.4528** (95% CI 0.4317–0.4739), +10.63 pp, paired CI
8.94–12.37, McNemar p < 1e-30. E1 is exploratory (fp32 CPU, bounded subset,
`research_claim=false`) and its adapter is not released.

## Release

- Tag `v0.1.1-research-preview` at `663142a` (supersedes v0.1.0).
- GitHub release: https://github.com/braydos-h/CyberLite/releases/tag/v0.1.1-research-preview
- Assets: reproducibility archive, SHA-256 manifest, CI-built paper PDF.
- Final report: `docs/execution/FINAL_REPORT.md`.

## Resume notes

- Use `/home/bh/qwen-cyber/.venv/bin/activate`; `python` is not on the bare PATH.
- Run long jobs with output under `logs/` (git-ignored) and checkpoints under
  `runs/` (git-ignored).
- The smoke run (`python scripts/train.py --config configs/smoke.yaml --smoke
  --force`) completes in ~37 s wall, ~26.5 s optimisation at 256 tokens.
- Do not trust an old progress percentage; reconcile against `GOALS.md` and this
  ledger.
