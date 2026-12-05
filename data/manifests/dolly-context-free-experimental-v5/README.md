# Dolly context-free experimental v5

MinHash-isolated derivative of Dolly v3 bound to the current v3 manifest hash. This supersedes the uncommitted v4 staging artifact whose parent manifest hash predates the v3 provenance metadata. It contains the same split text as v3; the bounded cross-split screen compared one candidate pair, removed zero records, and did not hit its cap. Quality, license, and benchmark checks are inherited from v3 because the split bytes are unchanged; they are not training approval. See the v3 `quality_report.json`, `license_report.json`, and `contamination_report.json`, plus `docs/reports/dolly15k-candidate-review.md`.

Rebuild v3 into a new directory, then run:

```bash
python scripts/quarantine_cross_split_minhash.py \
  --splits-dir /tmp/cyberlite-dolly-v3-rebuild \
  --manifest data/manifests/dolly-context-free-experimental-v3/manifest.json \
  --out-dir /tmp/cyberlite-dolly-v5-rebuild --max-pairs 2000000
```
