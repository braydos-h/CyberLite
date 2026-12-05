# Dolly 15k candidate: count-only assessment

The pinned [Databricks Dolly 15k dataset card](https://huggingface.co/datasets/databricks/databricks-dolly-15k/blob/bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a/README.md)
describes instruction data intended for language-model training under CC BY-SA
3.0. It says employees authored the prompts and responses and were instructed
not to use generative AI. These are publisher-reported creation conditions, not
evidence of independent human technical review. The candidate remains
quarantined; no training records have been exported or approved.

The downloaded JSONL is pinned to revision
`bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a`; its SHA-256 is
`2df9083338b4abd6bceb5635764dab5d833b393b55759dffb0959b6fcbf794ec`
and its measured size is 13,085,339 bytes. It contains 15,011 JSON records.
The file has no final newline, so a newline count alone undercounts by one.

The publisher states that 4,467 records in three task categories include
Wikipedia passages. The data has no dedicated article URL or revision field;
the card credits Wikipedia contributors generally. Applicable attribution,
share-alike, downstream model and redistribution obligations require a
source-specific decision, including the embedded material. Removing context
does not automatically resolve rights or factual dependence. See the separate
[independent AI source review](../reviews/dolly15k-source-rights-ai.md), which
is not legal advice or human approval.

The [count-only diagnostic](dolly15k-candidate-counts-v2.json) found 16
normalized exact duplicate records, 75 later records repeating a normalized
response, seven email-pattern records and no secret-pattern matches. Response
repetition is counted separately from full-record duplication because distinct
instructions can share a useful answer. These heuristics can produce false
positives and miss private
information or credentials. The default automated quality screen accepted
9,454 records; 5,547 were flagged for short responses, among other overlapping
reasons. These are screening results, not expert reviews; a short answer can be
useful, and a passing answer can be wrong. No source text was written by the
diagnostic. It found no CVE-ID or 13-gram matches in the six available
benchmark files. This does not cover CyberSecEval, semantic overlap, prompt
injection or the historical training corpus.

## Isolated context-free pilot

The source adapter selected five categories with an empty context field and
produced 10,544 candidate records. The preparation pipeline retained 6,863
(6,174 train, 333 validation, 356 test) and quarantined 3,681: 3,660 quality
flags and 21 duplicate decisions. The 3,660 quality flags included 3,647
short responses, seven PII-pattern matches, four low-information responses,
one repeated-line case and one short prompt. Reasons can overlap. These are
heuristic decisions, not expert quality labels. The separate bounded MinHash
derivative removed no records: it compared one candidate pair across splits
without hitting its cap. The derivative's train text measures 857,277 Qwen
tokens, excluding template and packing overhead.

A separate AI agent reviewed eight evenly spaced v2 train records. It
recommended quarantine for two examples with material errors and revision for
the remaining six, citing additional factual inaccuracies, missing context,
and overconfident advice. The source card's claim of employee authorship does
not imply technical review. This convenience sample is small and
non-representative, but it is direct evidence that automated screening is
insufficient. See `docs/reviews/dolly15k-v2-sample-ai.md`; no decision was
applied to the corpus and no human review occurred. V3 adds pinned source and
terms links to records; split text and counts remain unchanged. V5 applies a
bounded cross-split MinHash check to the current v3 manifest: it examined one
candidate pair, removed zero records and did not hit its two-million-pair cap.
Its split files are byte-identical to v3. The uncommitted v4 staging output was
not kept as a published version because its parent manifest hash referred to
an earlier v3 metadata snapshot.

Combined exact/SimHash/CVE screening of the Dolly v2, Go v8, CISA v6 and NIST v2
views found no cross-split findings and no global exact or SimHash duplicates
among 11,637 supplied records. A separate Dolly benchmark screen found no
CVE-ID or 13-gram matches in six available local evaluation files. These
lexical checks do not cover semantic overlap, unavailable benchmarks or the
historical master. A new response-level audit found two repeated answers within
train and four SimHash-near response pairs in the v5 view. It found no exact
cross-split response repeats and one train/test SimHash candidate. Independent
AI triage classified that candidate as a false positive: the prompts are
unrelated, response token-set Jaccard is 0.041769, and the short test answer is
incomplete. This pair-level review did not verify the long response or other
records. These response-level signals are not part of the earlier record-level
checks. The pair review was performed against v4 split files and applies to v5
because both versions have byte-identical split hashes. Dolly remained under
the source-specific CC BY-SA 3.0 restriction and did not pass the training
gate. V5 train text measures 857,277
Qwen tokens, excluding templates and packing.

To reproduce with the pinned file and the same locally available benchmark
files, without exporting records:

```bash
python scripts/audit_dolly_candidate.py \
  --source data/raw/dolly15k-research/source.jsonl \
  --sha256 2df9083338b4abd6bceb5635764dab5d833b393b55759dffb0959b6fcbf794ec \
  --eval-dir data/evaluation --out /tmp/dolly15k-candidate-counts.json
```

For the context-free build and cross-split derivative, use empty output paths:

```bash
python scripts/prepare_dataset.py \
  --config configs/dataset_dolly_context_free_v3.yaml --offline \
  --out /tmp/cyberlite-dolly-v3-rebuild \
  --manifest-dir /tmp/cyberlite-dolly-v3-manifest
python scripts/quarantine_cross_split_minhash.py \
  --splits-dir /tmp/cyberlite-dolly-v3-rebuild \
  --manifest data/manifests/dolly-context-free-experimental-v3/manifest.json \
  --out-dir /tmp/cyberlite-dolly-v5-rebuild --max-pairs 2000000
```

Before considering integration, resolve source rights and attribution; assess
privacy, answer correctness and reference-dependent examples; deduplicate and
screen the full candidate against all available held-out and training corpora;
and obtain appropriate independent and human review. The diagnostic does not
replace those steps.
