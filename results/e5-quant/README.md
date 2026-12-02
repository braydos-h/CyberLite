# E5 — GGUF quantisation and llama.cpp validation

**Status:** executed on the CPU-only host. The Qwen3.5-0.8B E1 adapter was
merged, converted to GGUF, quantised, and evaluated. No GPU measurement exists.

## Artifacts

| Artifact | Size | SHA-256 | Local path |
|---|---:|---|---|
| Merged HF checkpoint | — | — | `models/e1-gguf/merged/` |
| GGUF f16 | 1.5 GB | `68b1dbe9e838a57b67161be684b5293a29cec0a9422ebb43e81d4c571b5a3f89` | `models/e1-gguf/model-f16.gguf` |
| GGUF Q8_0 | 775 MB | `9a29b290120e9621909d7cb04a2f8370914f912c91bc3b7247c05d3e0a312a01` | `models/e1-gguf/model-q8_0.gguf` |
| GGUF Q4_K_M | 510 MB | `7cd92fd5b916a12f22fdb5abbb17ffbaa02e5ba030558fcab09a444e51d56e46` | `models/e1-gguf/model-q4_k_m.gguf` |

No GGUF file is committed. The adapter is the exploratory E1 adapter
(`runs/e1-lora/`, adapter SHA-256
`7753c46c86d824ff036f97bf212fab0c8b241240f39a2a4fc20ca7522c0fd76b`).

## Conversion

```bash
python scripts/quantize.py \
  --model Qwen/Qwen3.5-0.8B \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --merge-adapter runs/e1-lora \
  --backend gguf \
  --llama-cpp-dir /tmp/opencode/llama.cpp/llama.cpp-b12921 \
  --llama-cpp-bin /tmp/opencode/llama.cpp/llama-b12921 \
  --quant-type Q4_K_M \
  --output models/e1-gguf
```

llama.cpp build `08dc1cea9` (`b12921`), CPU backend
`libggml-cpu-haswell.so`. Conversion and quantisation succeeded; f16 conversion
was repeated directly to produce Q8_0.

## Probe parity

The 36-item project probe (24 MCQ + 12 classification) is a regression signal,
not a benchmark. Inference uses the llama.cpp server chat template with reasoning
disabled (`-rea off`), seed 42, temperature 0.

| Condition | MCQ accuracy | Classification | Invalid rate | Peak/format |
|---|---:|---:|---:|---|
| HF fp32 + E1 adapter | 0.958 (23/24) | 0.50 (FPR 1.0) | 0.0 | 5.5 GiB RSS |
| GGUF Q8_0 | 0.958 (23/24) | 0.50 (FPR 1.0) | 0.0 | 775 MB file |
| GGUF Q4_K_M | **0.792 (19/24)** | 0.50 (FPR 1.0) | 0.0 | 510 MB file |

Q8_0 preserves the probe result; Q4_K_M loses 4 of 24 MCQ items. This is a real
quantisation regression at 4 bits and is exactly why the deployment gate must
measure quality rather than assume parity.

## llama.cpp throughput (CPU, 6 threads)

`llama-bench -p 128 -n 64 -r 2 -t 6`, build `b12921`:

| Format | Model size | Prefill (tok/s) | Generation (tok/s) |
|---|---:|---:|---:|
| Q4_K_M | 523.7 MB | 274.3 | 42.2 |
| Q8_0 | 800.9 MB | 217.7 | 29.6 |

For comparison, the HF fp32 + adapter path measured 4.47–5.36 generation tok/s
and 5.54 GiB peak RSS. GGUF Q4 is roughly 8× faster for generation on this host.

## What this establishes

- Qwen3.5-0.8B GGUF conversion and llama.cpp inference work for this checkpoint.
- Q8_0 is a viable quality-preserving deployment format on this probe.
- Q4_K_M is much faster and smaller but fails probe parity; it must not be
  claimed quality-neutral.
- The probe is small and project-authored; a full benchmark comparison is still
  required before any deployment recommendation.

## Commands

```bash
# Q4_K_M and Q8_0 conversion (adapter merged first)
python /tmp/opencode/llama.cpp/llama.cpp-b12921/convert_hf_to_gguf.py \
  models/e1-gguf/merged --outfile models/e1-gguf/model-f16.gguf --outtype f16
/tmp/opencode/llama.cpp/llama-b12921/llama-quantize \
  models/e1-gguf/model-f16.gguf models/e1-gguf/model-q8_0.gguf Q8_0

# Probe evaluation through the llama.cpp server adapter
python scripts/evaluate.py \
  --dataset data/evaluation/baseline_probe_v1.jsonl \
  --llamacpp-model models/e1-gguf/model-q8_0.gguf \
  --llamacpp-bin /tmp/opencode/llama.cpp/llama-b12921 \
  --llamacpp-port 18085 --out results/e5-quant/gguf-q8-probe \
  --max-new-tokens 32 --seed 42

# Throughput
/tmp/opencode/llama.cpp/llama-b12921/llama-bench \
  -m models/e1-gguf/model-q4_k_m.gguf -m models/e1-gguf/model-q8_0.gguf \
  -p 128 -n 64 -r 2 -t 6 -o json
```

## Limitations

- CPU-only; no VRAM, CUDA, or GPU latency measurement.
- One probe, 36 items; no full SecEval parity run for Q4/Q8 yet.
- The llama.cpp chat template differs from the HF tokenizer template; the Q8
  parity result suggests it is close enough on this probe, but this must be
  checked on the full benchmark before a research claim.
- No release of the GGUF files or adapter.
