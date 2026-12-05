# Dolly context-free experimental v1

This is a research-only candidate derived from the pinned Databricks Dolly 15k source. It contains context-free instruction categories only. The source reports CC BY-SA 3.0 and explicit LLM training intent, but attribution, share-alike, privacy, factual quality, semantic contamination and human review remain unresolved. It is blocked from training. See `docs/reports/dolly15k-candidate-review.md` and `docs/reviews/dolly15k-source-rights-ai.md`.

The build accepted 6,863 automatically screened records from 10,544 selected source entries, quarantining 3,681 (3,660 quality flags and 21 duplicates). The accepted count is a heuristic outcome, not a technical-quality measure. The report is text-free and preserves the source revision and input hash.

Rebuild with `python scripts/prepare_dataset.py --config configs/dataset_dolly_context_free_v1.yaml --offline` after placing the hash-verified source file in `data/raw/dolly15k_candidate/databricks-dolly-15k.jsonl`.
