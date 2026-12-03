# Blockers

Only genuine external or hardware blockers belong here. A blocker must state
what was attempted, what evidence exists, and what would unblock it.

| ID | Blocker | Impact | Attempts / evidence | Unblock condition | Status |
|---|---|---|---|---|---|
| BL-1 | No CUDA device on the host (`torch.cuda.is_available() == False`, no `nvidia-smi`) | Cannot measure VRAM or run bitsandbytes 4/8-bit GPU paths; cannot make CUDA training claims | Hardware detected 2026-12-02; CPU-only profile recorded in `MASTER_PLAN.md` | A CUDA-capable GPU or an authorised cloud/rented GPU (out of scope under the local-only constraint) | Open |
| BL-2 | QLoRA via bitsandbytes requires CUDA in this pipeline | E2 cannot be a bitsandbytes 4-bit run on CPU | `cyberlite/training/model.py` raises for non-CUDA quantisation; `cyberlite/inference/quantization.py` documents the same | A supported CPU 4-bit training path (torchao/quanto/QAT) or a documented negative engineering result | Investigating |
| BL-3 | Human quality/safety review of the corpus is not complete | Research preflight remains blocked; no human-review claim may be made | `pilot-v2` review sample is 200 records; accepted-record review is sampled; no human reviewer available to an agent | A qualified human reviewer completes the rubric and signs the ledger | Open (external) |
| BL-4 | Formal external pre-registration is unavailable under the local-only constraint | The protocol can be frozen locally but is not an OSF/Zenodo/arXiv registration | `docs/preregistration.md` already labels the draft as not externally registered | An independent registration platform account and submission | Open (external) |
| BL-5 | CyberSecEval is licence-gated and not locally available | That benchmark cannot be measured; a zero must not be reported | `benchmarks/cyberseceval/README.md`; no local file | Accept upstream terms and obtain the licensed data | Open (access) |
| BL-6 | SecEval is evaluation-only (CC BY-NC-SA 4.0) | Predictions/items cannot be redistributed | `benchmarks/seceval/README.md`; predictions kept local | Upstream terms change or a redistributable replacement benchmark is licensed | Open (licence) |
| BL-8 | bf16 CPU training is not viable at matched scale | Matched bf16 LoRA cannot finish in a practical session | One forward/backward at 384 tokens took **118 s** in bf16; the trainer needs 8 microbatches per optimizer step, implying ~16 min/step and ~21 h for 86 steps. fp32 was ~7.5 s/microbatch and 60 s/step. | A supported bf16 accelerator or a reduced, explicitly unmatched run | Open |
| BL-7 | Wall-clock budget for full research-scale CPU training | A full 6,351-record, 1,024-token epoch is estimated in days on 6 CPU cores; not all matrix cells may finish in one session | Measured 10.45 s/step at 256 tokens (smoke); scaling is recorded per run | More compute or a reduced, explicitly labelled exploratory matrix | Open (resource) |

## Rules

- Never convert a blocker into a pass by weakening a test or redefining the
  milestone.
- Never describe CPU, quantised, or constrained-memory runs as the blocked GPU
  condition.
- Continue independent work while a blocker is open.
