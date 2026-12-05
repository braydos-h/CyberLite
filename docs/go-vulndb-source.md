# Go vulnerability experimental collections

These datasets are **research-only** and blocked by source name in the training
license gate. They are not merged into the historical balanced master, approved
for training, or approved for redistribution. The pinned Go database's
`data/LICENSE` states CC BY 4.0 and its `data/NOTICES` names upstream CVE and
GitHub advisory sources. An independent AI provenance assessment identified
unresolved attribution, upstream notice, privacy and evidence questions; see
`docs/reviews/go-vulndb-v5-license-provenance-ai.md`. That assessment is not
human or legal review. Bulk source, split and quarantine files stay outside Git.

The v3 initial build normalized 4,865 non-withdrawn entries from 4,885 source
entries, retained 4,538 after automated screens and quarantined 327: 292
SimHash-near, 26 PII-pattern matches, eight cross-split CVE groups and one
benchmark-CVE match. These numbers are not all technical-quality judgments.
Independent AI review of eight v5 training records found all presented a source
placeholder as an actual modification date; all eight need revision. V1–v5
are withheld. Their original hashes and reports are preserved; v1 and v2 license
reports also overstate source-specific permission. See
`docs/reviews/go-vulndb-v5-sample-ai.md`.

V6 corrects the timestamp wording, retains a pinned per-entry source permalink,
and suppresses a separate summary when it already occurs in the description.
Its automated pipeline retained 2,822 records and quarantined 2,043, including
2,013 SimHash-near pairs. An independent audit reproduced all 2,013 decisions:
1,534 pairs had source-description word-set Jaccard below 0.25, and no pair
shared an alias. This suggests substantial over-filtering but is not an
adjudicated false-positive rate; no records were restored. See
`docs/reports/go-v6-dedup-audit.md`.

A separate sequential shadow comparison applied candidate description-Jaccard
confirmations while replaying each policy's own retained anchors. At the same
SimHash threshold, description Jaccard >=0.75 retained 169 near-pair removals,
>=0.90 retained 76, and exact word-set equality retained 68, compared with
2,013 in the frozen rule. The alias-or-0.90 rule also retained 76. These are
pre-split hypotheses, not adjudicated false positives, accepted corpus sizes,
or grounds to restore records. See
`docs/reports/go-v6-dedup-shadow.md` for inputs and reproduction.

In an independent AI convenience review of eight v6 training records, all were
recommended for further revision or source review. The reviewer found that the
wrapper should say **structured** affected-package ranges are omitted, because
the source prose can itself mention a release. V6 and descendants remain
withheld. See `docs/reviews/go-vulndb-v6-sample-ai.md`.

V7 applies bounded cross-split MinHash to v6 and quarantines zero records. V8
then quarantines two Go records whose CVE identifiers occur in the CISA v6
reference. The result contains 2,820 automatically screened records: 2,531
train, 131 validation and 158 test. The v8 train canonical text measures
351,329 tokens with the pinned Qwen tokenizer, excluding training templates and
packing. This is not added to historical master totals or presented as an
approved balanced mixture.

The v8-only MinHash check found one same-split pair and zero cross-split pairs;
it examined 709,174 candidates below the 2,000,000 cap. The combined v8, CISA
v6 and NIST v2 exact/SimHash/CVE screen found no cross-split findings and no
exact duplicates among 4,774 supplied records. Combined MinHash reported 12
same-split pairs and no cross-source or cross-split pair, with 902,559
candidates and no cap hit. A separate six-file benchmark
check found no CVE-ID or 13-gram matches. These checks are lexical or approximate;
the historical master and CyberSecEval are unavailable. They do not establish
semantic independence, factual correctness, privacy, or training readiness.

## Reproduction in new paths

Run these commands from a separate checkout of commit `8278509`, whose adapter
created v6; later commits change the wording and produce a different dataset.
Acquire the pinned archive and evaluation inputs as described in
`docs/reports/go-vulndb-candidate-review.md`. Do not use `--force` on the frozen
paths. With the cached archive and the six checked evaluation files available:

```bash
python scripts/prepare_dataset.py --config configs/dataset_go_vulndb_v6.yaml \
  --offline --out /tmp/cyberlite-go-v6-rebuild \
  --manifest-dir /tmp/cyberlite-go-v6-manifest
python scripts/quarantine_cross_split_minhash.py \
  --splits-dir /tmp/cyberlite-go-v6-rebuild \
  --manifest data/manifests/go-vulndb-experimental-v6/manifest.json \
  --out-dir /tmp/cyberlite-go-v7-rebuild --max-pairs 2000000
python scripts/quarantine_reference_cves.py \
  --splits-dir /tmp/cyberlite-go-v7-rebuild \
  --manifest data/manifests/go-vulndb-experimental-v7/manifest.json \
  --reference-dir data/processed/cisa-kev-v6 \
  --reference-manifest data/manifests/cisa-kev-v6/manifest.json \
  --out-dir /tmp/cyberlite-go-v8-rebuild
```

An offline rebuild in separate paths reproduced all v6, v7 and v8 split and
quarantine hashes; v7 and v8 derivative version fingerprints also matched.
The original v6 preparation report used an estimated tokenizer length; the
separate v8 measurement uses the actual cached tokenizer. No model was trained.
