# Dolly context-free experimental v2

Hash-bound, split-preserving derivative of `dolly-context-free-experimental-v1`. This is an isolated research artifact, not an approved training collection. It inherits no human review, source-license clearance, benchmark coverage or technical-accuracy determination. Bulk source, splits and quarantine remain outside Git.

The parent screening report is in `data/manifests/dolly-context-free-experimental-v1/`. Rebuild the parent with `python scripts/prepare_dataset.py --config configs/dataset_dolly_context_free_v1.yaml --offline`, then derive this view with `python scripts/quarantine_cross_split_minhash.py --splits-dir data/processed/dolly-context-free-experimental-v1 --manifest data/manifests/dolly-context-free-experimental-v1/manifest.json --out-dir data/processed/dolly-context-free-experimental-v2 --max-pairs 2000000`.
