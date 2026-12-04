# CISA KEV v6 cross-split MinHash view

This content-addressed derivative of CISA KEV v3 contains 1,236 records:
1,107 train, 69 validation and 60 test. A train group was quarantined after one
train/validation near match; the ignored local `quarantine.jsonl` retains the
record. Validation and test are unchanged. This is an exploratory source view,
not an approved training release.

Version 6 uses `cross-split-five-shingle-minhash-v2`, which compares only across
splits and prioritizes test over validation over train. It examined 35,209
cross-split candidates without reaching the 2,000,000 cap. The previous v5
method considered 193,452 candidate pairs including within-split comparisons.
Both methods removed the same one record: all three split files and the local
quarantine file are byte-identical. The version differs because the new
screening method is included in its content-and-method fingerprint.

An independent combined diagnostic with NIST v2 checked 1,954 records and found
no cross-split exact, SimHash, CVE-ID or MinHash matches. It found 11 same-split
MinHash-near pairs; the full diagnostic's candidate cap was not reached. The
six available benchmark files produced no CVE-ID or 13-gram matches. See
`docs/reports/cisa-v6-nist-overlap-v1.json` and
`docs/reports/cisa-kev-v6-benchmark-check.json`. CyberSecEval, the historical
master and semantic overlap remain unchecked. The 1,107 train records contain
240,653 measured Qwen canonical-text tokens, excluding formatting and packing.
A literal source-field check matched all 1,107 records, but is not technical
review. No human review or training approval is claimed.

Rebuild to a new empty output directory from the verified v3 parent:

```bash
python scripts/quarantine_cross_split_minhash.py \
  --splits-dir data/processed/cisa-kev-v3 \
  --manifest data/manifests/cisa-kev-v3/manifest.json \
  --out-dir data/processed/cisa-kev-v6 --max-pairs 2000000
```

A separate rebuild reproduced the split and quarantine hashes and the version.
The new manifest does not inherit parent benchmark, license, privacy, technical
or human-review approval. Source-specific 256-record smoke and 1,000-record
development profiles are listed under `data/manifests/cisa-kev-v6-profiles/`;
they are not balanced master datasets and do not bypass research gates.

All nine records in the v3 AI review sample are present in v6 train with the
same content hashes. The existing v3 ledger recommended revision for each as
standalone advice. This hash correspondence does not apply decisions to v6 or
satisfy the separate dataset-level, privacy or human-review gates.
