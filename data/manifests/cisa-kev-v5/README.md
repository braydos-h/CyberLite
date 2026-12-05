# CISA KEV v5 MinHash-isolated view

This is a new derivative of the frozen CISA KEV v3 splits, not a training
release. It contains 1,236 records: 1,107 train, 69 validation and 60 test.
One training group was quarantined after a cross-split MinHash match; validation
and test are byte-identical to v3. The ignored local `quarantine.jsonl` retains
the removed record. The text-free manifest records its hash and count.

An independent combined diagnostic against the NIST v2 splits found no
cross-split exact, SimHash, CVE-ID or bounded MinHash matches after removal;
11 MinHash-near pairs remain within splits. The candidate cap was not hit.
A separate check against six locally available benchmark JSONL files found zero
CVE-ID and 13-gram matches. See `docs/reports/cisa-v5-nist-overlap-v1.json` and
`docs/reports/cisa-kev-v5-benchmark-check.json`. These lexical checks are not
semantic independence, and CyberSecEval and the historical master were absent.
No human review, full technical review or training approval is claimed.

Rebuild from verified v3 files and its manifest into an empty directory:

```bash
python scripts/quarantine_cross_split_minhash.py \
  --splits-dir data/processed/cisa-kev-v3 \
  --manifest data/manifests/cisa-kev-v3/manifest.json \
  --out-dir data/processed/cisa-kev-v5 --max-pairs 2000000
```

A rebuild to a separate temporary directory reproduced all split and quarantine
hashes and the content-addressed dataset version. The output manifest does not
inherit benchmark, licence, privacy or human-review approval from the parent;
those gates must be run before any training.

The same deterministic profile tool produced 256-record smoke and 1,000-record
development training subsets from this parent, retaining its validation and
test files. Text-free profile manifests are in `data/manifests/cisa-kev-v5-profiles/`.
They remain single-source engineering artifacts and require all training gates.
