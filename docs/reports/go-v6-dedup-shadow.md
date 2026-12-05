# Sequential shadow deduplication of the Go v6 pilot

A separate AI agent replayed four hypothetical, source-aware deduplication
rules against the pinned v6 source and its original adapter at commit
`8278509`. Each rule builds its **own** retained-record set and SimHash index
in source order; later comparisons therefore use the anchors that rule would
actually retain. This is not a rebucketing of frozen pairs. No records were
restored, exported, reviewed as training examples, or added to any dataset.

The replay verified the frozen source archive, effective config, registry,
quarantine and all six benchmark-file hashes and reconstructed all 2,013
original near-duplicate decisions. Benchmark files were used by the existing
automatic exact-identifier screen without displaying their contents. After the
same early screen and quality filtering, 4,838 records reached deduplication.

| Policy | Near removals | Exact removals | Retained before later gates |
|---|---:|---:|---:|
| Frozen full-record SimHash | 2,013 | 0 | 2,825 |
| SimHash plus description Jaccard ≥ 0.75 | 169 | 0 | 4,669 |
| SimHash plus description Jaccard ≥ 0.90 | 76 | 0 | 4,762 |
| SimHash plus description Jaccard = 1.00 | 68 | 0 | 4,770 |
| SimHash plus shared alias or description Jaccard ≥ 0.90 | 76 | 0 | 4,762 |

Description Jaccard compares case-insensitive word **sets** from the original
source `details`; 1.00 means equal sets, not necessarily identical text. Each
rule requires the same ≤3-bit full-record SimHash condition as the frozen
pipeline before applying its proposed confirmation rule. The alias-or-0.90
run found no alias-confirmed removals in its sequential comparison path.

The numbers are **pre-split shadow counts**, not accepted corpus size or a
false-positive rate. Later benchmark, cross-split, cross-source, privacy,
technical, license and review gates were not replayed as promotion decisions.
Changing retained anchors can also change later split composition and
contamination outcomes. High description overlap or a shared alias does not
establish that training examples are interchangeable; low overlap does not
prove distinct vulnerabilities. The thresholds are candidate hypotheses, not
optimized settings or approval to replace the frozen deduplication method.

The machine-readable [count report](go-v6-dedup-shadow.json) binds the source,
manifest, effective config, registry and quarantine hashes. The source archive
SHA-256 is `9964aa4f8950fd01b0835b21aa29d6ce16075aa13219afbb9d92197177474d93`;
the manifest SHA-256 is
`d1e268d6b37cbdcb68ca792c3c095e8ed0036d62afeeb21c4392d71fa6dee927`.
The report reproduced byte-for-byte in a second run. Focused tests cover the
case where retaining a candidate changes the anchor used for a later decision.

Reproduction requires the pinned archive, v6 quarantine and the same six
evaluation files to be present locally. The v6 adapter was subsequently changed,
so run the shadow script using an isolated worktree at the original commit:

```bash
task_repo=$(git rev-parse --show-toplevel)
git worktree add --detach /tmp/cyberlite-v6-shadow-8278509 8278509
cp "$task_repo/scripts/shadow_go_vulndb_dedup.py" /tmp/cyberlite-v6-shadow-8278509/scripts/
cd /tmp/cyberlite-v6-shadow-8278509
"$task_repo/.venv/bin/python" scripts/shadow_go_vulndb_dedup.py \
  --config configs/dataset_go_vulndb_v6.yaml \
  --manifest data/manifests/go-vulndb-experimental-v6/manifest.json \
  --archive "$task_repo/data/raw/golang-vulndb-research/source.tar.gz" \
  --quarantine "$task_repo/data/processed/go-vulndb-experimental-v6/quarantine.jsonl" \
  --eval-dir "$task_repo/data/evaluation" --out /tmp/go-v6-dedup-shadow.json
```

This is AI-assisted research, not human review. An independently sampled,
source-grounded adjudication and full rerun of dataset integrity gates are
needed before deciding whether any source-aware rule is useful.
