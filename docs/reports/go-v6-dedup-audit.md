# Go v6 SimHash deduplication audit

An independent AI agent reconstructed the Go v6 pilot's early benchmark-ID
screen, quality filtering and exact/SimHash decisions from the hash-verified
source archive, effective configuration, registry, six local benchmark files,
and quarantine file. All 2,013 near-duplicate decisions matched the frozen
quarantine exactly; zero exact duplicates were reported. The audit emits only
counts and similarity statistics, and no source or benchmark content. It does
not inspect or use held-out examples as generation seeds.

The source description comparison uses case-insensitive word-set Jaccard on
the original `details` fields, excluding prompts, adapter boilerplate and
identifiers. Among the 2,013 near-duplicate pairs:

| Source-description similarity | Pairs |
|---|---:|
| Less than 0.25 | 1,534 |
| 0.25 to less than 0.50 | 197 |
| 0.50 to less than 0.75 | 204 |
| 0.75 to 1.00 | 78 |

The median description similarity was 0.1579; the 10th and 90th percentiles
were 0.0541 and 0.6349. The original descriptions were exactly identical in
27 pairs. In 2,012 pairs both entries had aliases, and no pair shared an alias.
These figures indicate a substantial risk that the full-record SimHash screen
over-filters distinct source material. They are **not a measured false-positive
rate**: different wording or absent shared aliases does not prove two records
describe different vulnerabilities, while identical wording does not by itself
prove that examples are interchangeable. No records were restored or reclassified.

The machine-readable [count report](go-v6-dedup-audit.json) records source,
manifest, effective-config, registry and quarantine hashes. Source revision is
`d8a8b1ad05e834fdd40b66c80c618ec7a557ba53`; the archive SHA-256 is
`9964aa4f8950fd01b0835b21aa29d6ce16075aa13219afbb9d92197177474d93`.
All six benchmark files must match the hashes in the supplied manifest; the
SecEval file is evaluation-only and remains uncommitted. This analysis cannot
cover unavailable benchmarks or establish semantic or cross-source isolation.

Reproduce from a separate checkout of commit `8278509` (later adapter changes
alter the source text) with the exact frozen inputs present locally:

```bash
python scripts/audit_go_vulndb_dedup.py \
  --config configs/dataset_go_vulndb_v6.yaml \
  --manifest data/manifests/go-vulndb-experimental-v6/manifest.json \
  --archive data/raw/golang-vulndb-research/source.tar.gz \
  --quarantine data/processed/go-vulndb-experimental-v6/quarantine.jsonl \
  --eval-dir data/evaluation --out /tmp/go-v6-dedup-audit.json
```

The current v6 view remains research-only and unapproved for training.
Further work should review representative, independently selected source pairs
and design source-aware deduplication before building a new version. It must
repeat privacy, benchmark, cross-source, cross-split and licensing gates.
