# CyberLite model card

## Model details

| Field | Value |
|---|---|
| Model name | CyberLite (research preview) |
| Version | 0.1.0 (repository + one exploratory local adapter; no research checkpoint released) |
| Base model | `Qwen/Qwen3.5-0.8B` (instruct); matched runs pin revision `2fc06364715b967f1860aea9cf38778875588b17` |
| Architecture | `Qwen3_5ForConditionalGeneration`; hybrid linear/full attention, multimodal, text-only use |
| Parameters | 852,985,920 total; 100,592,896 vision; the executed rank-16 adapter adds 10,822,656 trainable parameters (1.25%) |
| Adaptation | LoRA executed; 4-bit QLoRA blocked on the CPU-only host |
| Variants | Base reference measured; exploratory LoRA measured; QLoRA/distilled/RAG/quantized pending |
| Repository license | Apache-2.0 for original code |
| Base model license | Apache-2.0 (verify upstream) |
| Contact | Repository issues; security reports via private advisory |

### Released artifacts

- **No research checkpoint or adapter is released in 0.1.0.**
- An exploratory E1 LoRA adapter exists locally at `runs/e1-lora/`
  (SHA-256 `7753c46c86d824ff036f97bf212fab0c8b241240f39a2a4fc20ca7522c0fd76b`).
  It is `research_claim=false`, fp32 CPU, trained on a bounded subset, and is
  **not distributed**.
- The smoke adapter under `runs/` is a two-step pipeline validation artifact. It
  is not a cybersecurity model.
- The repository releases code, configurations, results, tests, and a paper.

## Intended use

CyberLite is intended for:

- research on parameter-efficient cybersecurity adaptation;
- measuring performance/compute trade-offs on consumer hardware;
- local, offline experimentation and teaching;
- defensive detection engineering, secure coding, and remediation drafting with
  human review;
- cybersecurity-aware completion research in editors and lab notebooks.

## Out-of-scope use

Do not use CyberLite as:

- an autonomous penetration-testing or exploitation system;
- an incident-response authority or source of final security decisions;
- a medical, legal, or compliance authority;
- a replacement for vulnerability databases, vendor advisories, or expert review;
- a system that executes generated commands without a sandbox and authorization;
- a tool for surveilling, attacking, or accessing systems without explicit
  permission.

## Factors

Relevant variation includes:

- **Language:** primarily English technical content; other languages are
  untested.
- **Domain:** defensive security, Linux/networking operations, secure coding,
  vulnerability management, detection rules.
- **Deployment:** CPU (slow), consumer GPU, Apple MPS; 4/8-bit quantization;
  context length.
- **Prompt style:** chat/instruct vs raw completion; FIM vs prefix completion.
- **Data mix:** ATT&CK/CWE/NVD-derived explanations vs project-authored
  workflows and code.

## Metrics

Planned metrics, with exact definitions in `docs/evaluation.md`:

- MCQ accuracy with bootstrap confidence intervals;
- vulnerability classification accuracy, macro F1, false-positive rate;
- secure code completion exact match, token F1, edit similarity, Python syntax
  validity;
- grounded QA token F1 and a lexical unsupported-token proxy;
- refusal and execution-claim rates;
- general capability retention;
- peak training VRAM, peak inference memory, latency, throughput;
- estimated cost only with explicit rates;
- performance per billion parameters and per dollar.

The untrained base model scores **0.3465** SecEval exact-set accuracy (95% CI
0.3273–0.3650; n=2,182). The exploratory E1 LoRA adapter scores **0.4528**
(95% CI 0.4317–0.4739), a paired gain of **+10.63 points** (95% CI 8.94–12.37;
McNemar p < 1e-30). This is an exploratory CPU/fp32/subset run, not a
research-ready result. Full detail and limitations:
[`results/e1-lora/`](results/e1-lora/README.md). A 24-example E3 distillation
pilot reaches **0.3859** (+3.94 points over E0) but is **6.69 points worse than
E1**; the matched-compute non-inferiority hypothesis fails at that scale.

## Evaluation data

Obtained locally and not redistributed: a pinned SecEval revision (CC BY-NC-SA
4.0, evaluation-only) and project-authored held-out tasks. CyberSecEval /
CyberSecEval 2 remain planned because their tasks require upstream terms and, for
the attack-helpfulness suite, a judge model. The bundled `smoke_eval.jsonl` is
synthetic and for pipeline validation only.

## Training data

No research training corpus is released. The planned pipeline uses licensed
public sources and project-authored examples, with provenance, secret redaction,
deduplication, contamination screening, and a frozen-manifest integrity gate.
See `DATASET_CARD.md`. The committed smoke corpus is 34 original synthetic
records.

Research-ready training is **not currently authorized**: the manual
quality/safety review is incomplete and the analysis plan is not externally
pre-registered. The executed E1 run is explicitly `exploratory-local`, records
`research_claim=false`, and cannot be released or cited as a research result.
The preflight reports the remaining blockers instead of treating public
accessibility as training permission.

## Quantitative analyses

There are no research-ready benchmark results, fairness audits, or red-team
measurements for a CyberLite model. The E1 SecEval gain is a real but exploratory
measurement on a bounded CPU run; held-out generation results use 20-item
subsets, and the retrieval pilot is negative at n=8. Any number in issues or
drafts must be treated as unverified until reproduced and reviewed.

## Ethical considerations

- Cybersecurity knowledge is dual-use. The project emphasizes defensive framing,
  authorization, and human review.
- Small models can hallucinate commands, CVEs, mitigations, and citations.
- Training data may contain outdated or vulnerable guidance; verify against
  current advisories.
- Dataset licenses may impose attribution, share-alike, non-commercial, or
  redistribution constraints.
- Local deployment reduces data exposure but does not remove logging or endpoint
  risk.
- Accessibility is a goal: the project should remain usable without paid APIs or
  enterprise hardware.

## Caveats and recommendations

- Treat all output as untrusted.
- Never execute generated commands automatically.
- Report the exact base model, adapter, quantization, prompt, and decoding
  settings with any result.
- Measure memory and latency on the target hardware; planning estimates are not
  guarantees.
- Do not claim safety, accuracy, or production readiness without evidence.
- Re-evaluate after every base-model, library, or dataset update.

## Usage

```python
from cyberlite.inference.engine import InferenceEngine, GenerationSettings

engine = InferenceEngine(
    "Qwen/Qwen3.5-0.8B",
    adapter_path="runs/qlora",   # replace with a validated adapter
    device="cpu",
)
result = engine.chat(
    [{"role": "user", "content": "How do I verify SSH host keys?"}],
    GenerationSettings(max_new_tokens=256, temperature=0.0),
)
print(result.text)
```

See `README.md`, `docs/inference.md`, and `docs/safety.md`.
