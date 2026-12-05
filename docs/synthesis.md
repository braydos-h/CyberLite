# Synthetic dataset expansion

The synthesis pipeline turns small, committed knowledge packs and the frozen
pilot training split into a much larger, task-diverse training corpus. It is
deterministic, offline, and auditable. It does not call a model at build time.

## What is committed and what is not

| Artifact | Location | Git |
|---|---|---|
| Curated knowledge packs | `data/synthesis/knowledge/*.json` | yes |
| Detection-rule teaching library | `data/synthesis/seeds/detection_rules.json` | yes |
| Held-out evaluation sets (authored separately) | `data/synthesis/eval_authored/*.jsonl` | yes |
| Bulk splits, preferences, quarantine | `data/processed/synthesis-*` | no |
| Manifests and text-free reports | `data/manifests/synthesis-*` | yes |
| Review ledgers | `data/manifests/synthesis-*/reviews/*.json` | yes |
| Full review batches | `data/processed/synthesis-*/review/` | no |

## Knowledge packs

A pack is one JSON object with `schema_version`, `domain`, `display_name`,
`author`, and `facts`. Each fact carries an authored `fact`, optional
`details`, `pitfalls`, `commands`, `configs`, `code`, `logs`, `mcqs`,
`misconceptions`, and at least one primary `reference`. The schema is
`data/synthesis/knowledge/_schema.json`; the loader re-validates it without a
third-party JSON Schema dependency.

Packs are authored in original prose. They may cite primary sources but must not
paste third-party text. IDs are globally unique across packs; a duplicate is a
hard build failure.

## Build stages

```bash
# Calibration: 500 accepted records, used to measure rejection rates first.
python scripts/synthesize_dataset.py --config configs/synthesis/calibration.yaml --force

# Production: 25,000 target, merges the frozen pilot into a new group-aware split.
python scripts/synthesize_dataset.py --config configs/synthesis/production.yaml --force
```

The stage target is a ceiling for accepted records, not a promise. The build
reports `generated_candidates`, `considered_candidates`, `accepted_records`,
`rejected_records`, `deferred_for_target`, and the acceptance rate separately.
If the validated pool is smaller than the target, the actual count is reported;
the target is never padded with unvalidated records.

Every split is written to `data/processed/synthesis-<stage>/` and every report
to `data/manifests/synthesis-<stage>/`. A build is resumable in the sense that
the packs, pilot, seed, split seed, and configuration fully determine the
content; rerunning with the same inputs reproduces the same record IDs.

## Generation paths

1. **Curated fact composition.** Each fact yields one explanation, up to two
   MCQs, a misconception correction, a preference pair, log interpretation,
   multi-turn triage, command explanation, configuration analysis and
   completion, secure code review, remediation, FIM, structured JSON, error
   diagnosis, and a cross-fact comparison. The number of views per fact is
   bounded so one fact cannot flood the corpus.
2. **Source-grounded derivation.** The frozen pilot train split is used as
   evidence for new task views: NVD triage, CWE explanation, CPE applicability,
   CVSS counterfactual, uncertainty, structured extraction; ATT&CK matching and
   detection; CWE matching, mitigation, and review questions; supported-claim
   MCQs for OWASP/RFC/man-page sections. Only the pilot **train** split is used.
   Validation, test, and evaluation files are never generation seeds.
3. **Detection-rule interpretation.** A small authored Sigma-style library
   yields interpretation, tuning, and blind-spot records.

Derived records keep their upstream `source`, `license`, `url`, `group`, and
upstream identifier. Synthetic records are labelled `license: Synthetic` and
`origin: curated-synthetic`. No record claims human review.

## Screening and splitting

The build applies, in order:

1. licence allowlist;
2. heuristic quality gates (length, repetition, boilerplate, link density,
   secrets, PII, missing provenance);
3. exact-hash and 64-bit SimHash deduplication (Hamming threshold 3);
4. word-shingle MinHash/LSH near-duplicate detection (approximate, lexical);
5. 13-gram contamination screening against every local evaluation JSONL, with
   group quarantine;
6. deterministic group-aware 90/5/5 splitting (`split_seed` is separate from
   the data seed so pilot-derived groups distribute across splits);
7. exact and SimHash cross-split leakage checks;
8. token-length analysis with the real Qwen tokenizer where available.

A record whose group is touched by a benchmark hit is quarantined with its whole
group. A cross-split leak removes the later record and records the finding.

## Review and quarantine

`scripts/sample_reviews.py` writes deterministic stratified batches. Independent
reviewers write ledgers in the schema in `cyberlite/data/review.py`. Then:

```bash
python scripts/apply_reviews.py \
  --splits-dir data/processed/synthesis-production \
  --manifest-dir data/manifests/synthesis-production \
  --apply
```

Accepted records receive `review_status: ai-independently-reviewed` plus the
review scores and reviewer names. Revision and quarantine decisions are removed
to `review_quarantine.jsonl`; they do not re-enter training until re-reviewed.
The script never invents a review and never marks a record human-reviewed.

## Mixture and export

`configs/synthesis/mix.yaml` declares caps, minimums, and a two-phase
curriculum. `scripts/plan_mixture.py` compares a built corpus to the policy and
writes a machine-readable plan. `scripts/export_dataset.py` writes per-kind,
per-family, and per-domain views plus validated preference pairs; the canonical
JSONL schema remains the source of truth.

## Evaluation isolation

Held-out sets live in `data/synthesis/eval_authored/` (authored by agents
isolated from the training knowledge packs) and are validated by
`scripts/validate_evaluation.py`. They are never consumed by the training
builder. The build screens training records against them, so a later evaluation
authoring pass can detect lexical overlap but cannot prove semantic
independence.

## Honest limitations

Review application recomputes the hash of each record's current text; a stored
metadata hash alone does not establish that a review matches. Known author
self-acceptances are excluded, while negative self-reviews can quarantine a
record. Other reviewer independence remains asserted provenance, not proven.
The review report summarizes applicable reviews; stale and known self-review
records are counted or flagged separately. This legacy text hash does not bind
message roles, source, license or other metadata; changes to those fields need
separate review even when the text hash is unchanged.

- The knowledge packs and reviews are AI-authored. AI review is not human
  review, and same-model-family reviewers can share blind spots.
- MinHash is a lexical approximation, not embedding-based semantic similarity.
- The contamination screen is 13-gram lexical; paraphrase and translation are
  not detected. CyberSecEval is not locally available.
- Extractive source-derived records inherit upstream licences and may not be
  redistributable.
- Token counts are a length signal, not a difficulty or quality measure.
- The build never executes generated code or commands. Syntax checks are
  parse-only and do not prove security.

### Training mixture inspection

Run the planner on the training split separately, writing to a new report path
rather than overwriting a frozen report:

```bash
python scripts/plan_mixture.py --splits-dir data/processed/synthesis-production-balanced \
  --split train --config configs/synthesis/mix.yaml --out /tmp/cyberlite-train-mix.json
```

The report includes source, domain and task-family shares by record count and
by the recorded `token_count`. Token shares exclude records with missing or
invalid counts; inspect `token_coverage` before interpreting them. Counts may
be tokenizer estimates and do not account for chat-template or packing overhead.
These statistics describe the selected split; they do not establish quality or
prove an optimal mixture.

For a training-only export, select the train split explicitly:

```bash
python scripts/export_dataset.py --splits-dir data/processed/synthesis-production-balanced \
  --out-dir data/processed/synthesis-production-train-export --split train
```

The legacy default combines all available splits and is for inspection, not
training. A split-specific export rejects records whose embedded split disagrees
with the selected file. Preference pairs are omitted from split-specific
exports because the preference file does not establish their split lineage.
Split-specific exports require an empty output directory, even with `--force`,
so stale files from a previous combined export cannot enter a training run.

Balanced builds now write `manifest.json` and `balanced_manifest.json` inside
the selected `--out-dir`; older configurations pointing to frozen manifests
remain historical and must be updated to the new path for a new build. All
three input splits must exist, and embedded split labels must match their files.
The input and output directories cannot overlap. `--force` replaces only the
known output files and rejects unexpected files or non-regular entries. Pass
`--source-manifest PATH` to bind the build to a source manifest whose split
hashes match the inputs. The new manifest describes the selection and does not
inherit previous screening or review claims; run the applicable integrity,
contamination, and review gates before training.

For a separately versioned, input-hash-bound token report, cache the exact
Qwen tokenizer revision through the Hugging Face Hub, then run:

```bash
python scripts/measure_dataset_tokens.py \
  --input data/processed/cisa-kev-v2/train.jsonl \
  --out /tmp/cisa-kev-v2-train-tokens.json \
  --revision 2fc06364715b967f1860aea9cf38778875588b17
```

The script loads only a matching local snapshot and refuses a heuristic fallback
or an existing output. Counts cover canonical record text; they exclude training
templates and packing and do not indicate model quality.

The synthesis MinHash candidate limit defaults to 5,000 and is configurable
with `--semantic-max-pairs` or `semantic_max_pairs` in the build YAML. Reaching
the cap now fails the build instead of reporting a partial pass as complete.
A higher limit requires additional memory and CPU; a completed LSH pass is still
approximate and cannot establish semantic independence. Use a new dataset
version and paths after changing the limit or pipeline.

Research preflight and training integrity also run a cross-split MinHash/LSH
screen at 0.80 five-word-shingle Jaccard. Any cross-split match or candidate
cap hit blocks verification; smoke runs remain harness-only. The candidate cap
is configured by `data.minhash_max_pairs` (default 2,000,000). A higher cap
can substantially increase CPU and memory use, and even an unsaturated LSH
screen can miss paraphrases and conceptual overlap. A flagged dataset must be
revised or quarantined as a new version; do not rewrite historical manifests.
