# KEV v2 near-duplicate audit

Reproduce after the pinned KEV v2 build with:

```bash
python scripts/audit_kev_dedup.py > /tmp/cisa-kev-v2-dedup-audit.json
```

The audit verifies the catalog SHA-256 and reconstructs the frozen sequence of
normalization, cleaning, quality checks and exact/SimHash deduplication. It
requires every duplicate record ID and reason to agree with the local quarantine
file, but does not publish those IDs. The resulting aggregate and deterministic
20-pair sample are in `cisa-kev-v2-dedup-audit.json`.

All 565 near-duplicate decisions were reproduced. Comparing source descriptions
alone, 400 of the 565 pairs have word-set Jaccard similarity below 0.25; the
median is 0.1739. Only 29 descriptions are byte-identical; 363 pairs name
different vendors, 444 different products, and 129 differ in ransomware-use
status. These independent field differences are strong evidence that the gate is
removing distinct catalog facts, although they do not prove every pair is
semantically unrelated or quantify a human-adjudicated false-positive rate.
Shared generated prompt and caveat text can overwhelm the short descriptions in
full-record SimHash and is a plausible contributor, not a separately measured
causal attribution.

A deterministic sample of 20 decisions, evenly spaced through source order,
contained 14 different-vendor pairs, 17 different-product pairs, five differing
ransomware-use statuses, 16 description Jaccard scores below 0.25, and two
byte-identical descriptions. The exported sample contains only similarity and
field-equality indicators, not CVE identifiers or benchmark membership.

Do not restore these records into v2 or lower its threshold. The next experiment
should compare description-only matching and CVE-aware grouping, audit a blinded
sample for true semantic duplication, and publish a new dataset version only
after independent review and held-out identifier and cross-source leakage
screens. These measurements do not establish the total number of valid records
that can safely be recovered.
