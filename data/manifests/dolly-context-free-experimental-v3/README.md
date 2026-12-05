# Dolly context-free experimental v3

This is a reproducible refresh of the context-free research pilot using record-level pinned source and terms URLs plus an explicit transformation label. The response and prompt text and split counts match v1; serialized metadata and hashes differ. The dataset remains research-only, has no human review, and is blocked from training. See `docs/reports/dolly15k-candidate-review.md` and `docs/reviews/dolly15k-v2-sample-ai.md`.

Rebuild with `python scripts/prepare_dataset.py --config configs/dataset_dolly_context_free_v3.yaml --offline` after verifying the raw input hash.
