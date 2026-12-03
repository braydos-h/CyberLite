# CyberLite v0.1.2 research preview

**Release date:** 2026-12-02

This is a **research-preview** release. It contains tested code, frozen dataset
and evaluation manifests, executed experiment records, one exploratory E1 LoRA
result, a GGUF quantisation study, and a completed paper build. It does **not**
contain model weights, adapters, or raw datasets, and it is **not** a
research-ready or production-ready model release.

## Verified results

| Measurement | Value |
|---|---|
| SecEval E0 instruct, full 2,182 items | **0.3465** (95% CI 0.3273–0.3650) |
| SecEval E1 LoRA, full 2,182 items | **0.4528** (95% CI 0.4317–0.4739) |
| E1 − E0 | **+10.63 pp** (paired 95% CI 8.94–12.37; McNemar p < 1e-30) |
| E1 single-answer / multi-answer | 0.6945 / 0.1243 |
| E1 held-out token F1, full 55 items | factual 0.320, vulnerability 0.315, logs/IR 0.329 (all CIs exclude zero) |
| E2 held-out token F1 | factual 0.335, vulnerability 0.308, logs/IR 0.318 |
| Rank / sequence ablations | rank 16 best; rank 8 −2.8 pp, rank 32 −4.4 pp; sequence 256 −1.2 pp (CI includes zero) |
| Quantisation gate | Q8_0 passes (0.958 vs 0.958); Q4_K_M fails (0.792, 82.7%); enforced in CI |
| E1 training | 86 steps, 683 examples, 1 h 50 m, 7.19 GiB RSS, 0 GB VRAM |
| E2 QLoRA training | 86 steps, 683 examples, 1 h 29 m, 5.33 GiB RSS |
| E2 QLoRA SecEval | **0.4349** (96.1% of E1; H2 retention component fails) |
| E1 CPU inference | 5.36 / 4.47 tok/s at 128 / 512-token prompts; 5.54 GiB RSS |
| GGUF Q8_0 | probe 23/24; 29.6 gen tok/s; 775 MB |
| GGUF Q4_K_M | probe **19/24**; 42.2 gen tok/s; 510 MB |
| E3 distillation pilot | full SecEval **0.3859**; held-out F1 0.301/0.280/0.279; below E1 |
| Grounded-QA RAG (n=10) | closed-book F1 0.448 vs top-5 0.441; reverse 0.456; citation coverage 20%; H3 not met |

**The E1, E2, and E3 runs are exploratory** (`research_claim=false`): fp32 CPU,
bounded subsets, no human review, no external pre-registration. They must not be
cited as research-ready results.

## What is included

- Source, tests, CI, configs, and scripts.
- Frozen dataset manifests and evaluation metadata (no raw text).
- E0/E1/E3 result summaries and redistributable predictions.
- Paired analysis JSON/Markdown.
- GGUF quality/throughput records and hashes.
- Paper sources and a CI-built PDF.
- Execution ledger, decisions, blockers, and final report.
- A reproducibility archive with a SHA-256 manifest.

## What is not included

- Model weights, adapters, merged checkpoints, or GGUF files.
- Raw or processed training corpora.
- SecEval items or per-item predictions (evaluation-only licence).
- Credentials, caches, virtualenvs, or host browser state.

## Reproduce

```bash
python -m pip install -e ".[dev]"
pytest -m "not integration"
python scripts/train.py --config configs/exploratory-lora.yaml --preflight
python scripts/evaluate.py --dataset data/evaluation/baseline_probe_v1.jsonl --dry-run
python scripts/build_release_archive.py --out dist --version 0.1.0
```

Full training and evaluation require the local datasets described in
`docs/reproducibility.md`; they are not redistributed.

## Known blockers

- No CUDA device; no VRAM or GPU measurement.
- QLoRA training works on CPU, but 4-bit CPU inference is impractical and H2's
  general-retention component fails.
- bf16 CPU training is blocked by throughput: 118 s per forward/backward implies
  ~21 h for the matched 86-step run.
- Human quality/safety review is incomplete.
- The protocol is not externally pre-registered.
- CyberSecEval remains licence-gated and unmeasured.
- The E1/E3 adapters are not released.
- The RAG pilot is negative and small.
- E3 is a pilot, not a matched-compute distillation study.

## Integrity

The release archive manifest records the Git commit, every included file's
SHA-256, and the excluded categories. The paper PDF is built by CI from the
committed sources.
