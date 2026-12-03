# E4 — full grounded-QA retrieval ablation

Ten grounded-QA items from the frozen `cyberlite_eval_logs_ir_v1` suite, E1
LoRA adapter, 128 new tokens, greedy decoding, seed 42. The retrieved index is
the 439-fact project-authored BM25 corpus.

| Condition | Token F1 | Unsupported-token proxy | Citation coverage | Mean retrieved |
|---|---:|---:|---:|---:|
| Closed book | **0.448** | 0.464 | — | 0 |
| RAG top-1 | 0.397 | 0.526 | 0.20 | 1.0 |
| RAG top-3 | 0.429 | 0.505 | 0.20 | 3.0 |
| RAG top-5 | 0.441 | 0.467 | 0.20 | 3.9 |
| RAG top-5, no citation requirement | 0.427 | 0.498 | 0.00 | 3.9 |
| RAG top-5, reverse evidence order | **0.456** | **0.400** | 0.20 | 4.0 |

## Interpretation

- H3 requires +5 token-F1 points and a ≥10% relative proxy reduction with
  citations on ≥95% of factual answers. **No condition meets the H3 threshold.**
- Top-5 retrieval is essentially neutral on F1 (0.441 vs 0.448) and does not
  improve the proxy; reverse ordering gives a small F1/proxy improvement but
  citation coverage is only 20%.
- Retrieval adds roughly 20–29 s per item on CPU.
- This is a negative grounding result at n=10 with the current small index, not
  proof that retrieval cannot help.

## Reproduction

```bash
python - <<'PY'
import json
rows=[json.loads(l) for l in open('data/evaluation/cyberlite_eval_logs_ir_v1.jsonl') if l.strip()]
rows=[r for r in rows if r.get('suite')=='grounded-qa']
with open('data/processed/grounded_qa_v1.jsonl','w') as h:
    for r in rows: h.write(json.dumps(r,ensure_ascii=False)+'\n')
PY
python scripts/rag_ablation.py \
  --dataset data/processed/grounded_qa_v1.jsonl \
  --adapter runs/e1-lora \
  --index data/processed/retrieval-index \
  --limit 10 --max-new-tokens 128 \
  --out results/e4-rag-grounded
```

Citations are lexical `[S#]` markers, not factual-support judgments. The
unsupported-token proxy is lexical, not a hallucination rate.
