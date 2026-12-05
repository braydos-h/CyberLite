# Dataset expansion checkpoint

Status: in progress, 2026-12-05. Current branch: `codex/dataset-expansion-next`.
The original expansion branch began at `1f1f353`; its PR was merged separately.

## Baseline and constraints

The frozen `synthesis-production-balanced` manifest reports 8,287 records
(7,418 train, 462 validation, 407 test); 4 independently AI-reviewed, 8,260
automated-screened, 23 pending human review. NVD accounts for 3,431 records.
The manifest reports zero cross-split findings and zero benchmark matches under
its lexical checks; this does not establish semantic isolation. The historical
production token report covers 15,590 records, not the balanced selection.
At the initial checkpoint the historical processed corpus and its source cache
were absent; historical counts are not new measurements. No NVIDIA GPU is visible. No human review is evidenced.

## Plan

1. Inspect repository, frozen evidence, source policy, and execution constraints.
2. Review candidate licences and implement suitable reproducible integrations.
3. Improve quality and mixture reporting, with focused regression tests.
4. Build only when inputs, source licences, and isolation checks permit; report
   accepted, rejected, review, token and concentration counts honestly.
5. Run repository checks, update documentation, checkpoint changes, prepare PR.

## Active work

The earlier source and quality agents have reached their usage limit; further
independent agent review is unavailable in this session. Historical manifests
and research gates must remain intact.

## Reproduction and continuation

- Historical pilot recipe: `python scripts/prepare_dataset.py --config configs/dataset_pilot.yaml --force`.
  It can download data and writes historical paths; use a new config and paths
  for any new build. NVD API data is time-varying; historical cached input and
  checksums are needed for exact reproduction.
- Research readiness: `python scripts/train.py --config configs/lora_synthesis.yaml --preflight`.
- Required checks are listed in `AGENTS.md`.

## Remaining blockers

No evidence yet supports the 100,000-record target, 25 source integrations,
human review, matched training, or semantic benchmark decontamination. Dataset
access, licensing, review capacity, and available compute constrain progress.

## Checkpoint: implemented and measured

- The Go Authors' BSD-3-Clause security best-practices page is pinned and
  integrated as a standalone pilot (`configs/dataset_go_security_v1.yaml`).
  Its initial build has 2 accepted records, 0 rejected and 5 sections excluded
  before screening. Both are in train; they are not merged with the baseline.
  SecEval and CyberSecEval were unavailable; estimated character-based token
  total is 523. See `docs/go-security-source.md` and its versioned reports.
- Mixture reporting can isolate the training split and reports record and token
  shares with coverage for missing token counts. Token counts are not guaranteed
  to include formatting or packing overhead.
- Preflight on `configs/lora_synthesis.yaml` failed: all three registered split
  files are absent; human review and external preregistration remain pending.
  No training was run.

## Next work

Restore verified historical cached inputs, acquire the evaluation-only SecEval
file under its terms, perform cross-corpus deduplication and benchmark screening,
review the pilot's source claims, and obtain actual human review before using it
for training. Investigate and curate additional independent sources; do not
inflate counts with repeated transformations. Design new versioned collections
and profiles only when enough independently grounded material passes review.

An independent discovery pass recorded 19 repository leads in
`docs/reports/source-triage-2026-12-03.md`. These are not approved sources;
file-level licensing and measured quality remain open. Source screening now
covers all record text fields and fixes overlapping secret redaction; historical
reports were not retroactively altered. The Go pilot was rebuilt offline with
these changes and retained 2 records, with no pipeline rejections.

Final local checks: Ruff lint and format passed; mypy passed (57 source files);
`pytest -m 'not integration'` passed 306 tests (1 deselected, 2 warnings);
`validate_repo.py` and `make progress-check` passed. These validate the current
implementation, not the technical correctness of the source extracts.

## Continuation: new source and integrity work

PR #41 was merged externally. Continuation branch: `codex/dataset-expansion-next`
from `dbfc983`. The pinned SecEval file was reacquired locally and verified
against the frozen converted SHA-256; its content remains evaluation-only and
Git-ignored. CyberSecEval and the historical processed master remain absent.
The pinned Qwen tokenizer was cached without model weights.

- Kubernetes RBAC v1 yielded 14 automatically screened records, all in test.
  Independent AI review found an omitted CSR permission, a Secret-printing
  example, and claims requiring qualification. No records are promoted to
  training. See `docs/reports/kubernetes-rbac-independent-ai-review.md`.
- Go v1's two train records were independently AI-reviewed; both need revision
  or quarantine. See `docs/reports/go-security-independent-ai-review.md`.
- CISA KEV v2 is a separate snapshot: 1,810 input, 1,241 automatically screened
  records (1,112 train, 69 validation, 60 test), 565 near-duplicate removals
  and 4 identifier-overlap removals. Counts are source-specific, not added to
  the historical master. AI review covers 10 train samples and a literal field
  check; no human review. Near-duplicate false positives and cross-source
  overlap remain open. See `docs/reports/cisa-kev-v2-independent-ai-review.md`.
- The exact CVE identifier screen caught overlaps missed by 13-gram screening;
  it remains a limited lexical check, not evidence of semantic independence.
- Actual pinned Qwen tokenization of KEV v2 train yields 241,779 canonical-text
  tokens; this excludes training-template and packing overhead. Reports bind to
  input SHA-256. Source extraction and rights require further review.
- Twelve additional GitHub source leads were recorded as **unapproved** in
  `docs/reports/additional-source-leads-2026-12-03.md`; aggregate metadata does
  not establish file-level terms or quality.
- Balanced exports no longer overwrite a frozen historical manifest. Training
  exports can select `--split train`; split-specific output must be empty and
  omits preferences lacking split lineage. Neither action certifies readiness.

Do not train the KEV v1 intermediate or the documentation pilots. Keep the
v2 snapshot separate until full benchmark, cross-source, technical, privacy,
and licence review is completed. Repeat checks against unavailable benchmarks
when access is provided; do not adjust historical manifests.

Follow-up: a reproducible audit reconstructed all 565 KEV near-duplicate
rejections. 400 description pairs had word-set Jaccard below 0.25 and 444
pairs named different products; this is evidence of lost distinct facts, not a
human-adjudicated false-positive rate. No records have been restored. See
`docs/reports/cisa-kev-v2-dedup-analysis.md`. Standalone source-specific smoke
(256 train) and development (1,000 train) profiles preserve parent holdouts;
they are unbalanced and not approved training datasets.

A Rust by Example error-handling pilot exposed a Markdown bug that removed
inline generic type arguments. Version 2 preserves them; both two-record
versions remain withheld pending technical and source review. See
`docs/rust-result-source.md`. Exact CVE checks now also detect cross-split
identifier leakage and remove entire affected groups, preserving held-out
splits before train; lexical and identifier screens remain incomplete for
conceptual overlap.

Validation at this checkpoint: Ruff lint and format passed; mypy passed for 58
source files; 340 non-integration tests passed (one deselected; two dependency
warnings); repository validation and progress check passed. Additional changes
underway require another final run.

CVE screening moved before quality and deduplication after the v2 snapshot.
This can change selected records, and that intermediate pipeline state was not
committed: v2 and its profiles cannot be assumed reproducible from the current
code. Preserve their historical reports and build a fresh v3 against the
finalized pipeline and registry; do not overwrite v2 evidence.

## Latest checkpoint

- CISA KEV v3, built after early CVE screening and with explicit source-derived
  generation metadata: 1,237 automatically screened records (1,108 train,
  69 validation, 60 test), 563 near-duplicate removals, six held-out CVE
  matches and four cross-split identifier removals. Train canonical text measured
  240,857 Qwen tokens. Independent v3 review and cross-corpus checks remain open.
- NIST SP 800-53 guidance v2 corrects v1 control labels and contains 718
  automatically screened records (634 train, 45 validation, 39 test), with 12
  near-duplicate removals and nine absolute-claim warnings. Train canonical text
  measured 113,377 Qwen tokens. Independent review remains open.
- OpenSSF Scorecard v2 independent AI review recommended revision for 19 of
  20 records; v4 retains some links but has a partially quarantined topic and
  remains withheld. The isolated documentation pilots are not added to the
  historical master and are not evidence of overall coverage.
- The independent reviewers hit their usage limit before reviewing the current
  CISA and NIST versions. Actual human review, historical-corpus recovery,
  CyberSecEval access and cross-source leakage checks remain open. No model
  training or matched evaluation was performed in this continuation.
- Current checks: Ruff lint and format, mypy (58 source files), repository
  validation and progress-check passed; 349 non-integration tests passed,
  one was deselected and two dependency warnings were emitted.

After commit `59ddf2b`, offline rebuilds of KEV v3 and NIST guidance v2 to
separate temporary output and report directories reproduced the exact SHA-256
of each train, validation, test and quarantine file. This verifies the cached
inputs, evaluation files, registry and current pipeline together on this host;
it does not establish that the historical v2 KEV or baseline master can be
reproduced, or that the data is ready for training. Commands:

```bash
python scripts/prepare_dataset.py --config configs/dataset_cisa_kev_v3.yaml --offline \
  --out /tmp/cyberlite-rebuild-kev-v3 --manifest-dir /tmp/cyberlite-rebuild-kev-v3-report
python scripts/prepare_dataset.py --config configs/dataset_nist_guidance_v2.yaml --offline \
  --out /tmp/cyberlite-rebuild-nist-v2 --manifest-dir /tmp/cyberlite-rebuild-nist-v2-report
sha256sum data/processed/cisa-kev-v3/{train,validation,test,quarantine}.jsonl \
  /tmp/cyberlite-rebuild-kev-v3/{train,validation,test,quarantine}.jsonl
sha256sum data/processed/nist-guidance-v2/{train,validation,test,quarantine}.jsonl \
  /tmp/cyberlite-rebuild-nist-v2/{train,validation,test,quarantine}.jsonl
```

A separate combined diagnostic over the six CISA v3 and NIST v2 splits
checked 1,955 records. It found zero duplicate IDs, exact duplicates, SimHash
near duplicates, cross-split exact/SimHash findings, or cross-split CVE matches
under the implemented checks. This does not include the missing historical
master and is not a semantic or training-readiness determination. Input hashes,
counts, and limitations are in `docs/reports/cisa-nist-overlap-v1.json`.
Reproduce into a new report path with:

```bash
python scripts/check_corpus_overlap.py --splits-dir data/processed/cisa-kev-v3 \
  --splits-dir data/processed/nist-guidance-v2 --out /tmp/cisa-nist-overlap.json
```

An automated field-presence comparison against the pinned raw catalogs found all
selected fields present in 1,108 of 1,108 KEV v3 training records and all
selected NIST guidance text and published labels present in 634 of 634 NIST v2
training records, after NFKC and whitespace normalization. This is not an
independent AI or human review and does not establish truth, completeness,
privacy, licensing or semantic independence. Input hashes and exact counts are
in `docs/reports/cisa-kev-v3-field-check.json` and
`docs/reports/nist-guidance-v2-field-check.json`. Reproduce using
`scripts/check_pilot_fidelity.py --help`; only training splits are read.

General-retention research: downloaded the pinned OASST1 train and validation
parquets into ignored local raw storage and verified both hashes. The 84,437
train messages are **not accepted records**. Metadata includes deleted,
negative/unknown review and PII-labeled entries; 48 normalized exact-text
hashes overlap the upstream evaluation-only validation file despite disjoint
tree IDs. Source rights, privacy, benchmark contamination and independent
review remain open. The dataset is quarantined; no examples were exported to
training. See `docs/reports/oasst1-candidate-review.md` and its count-only audit.
The quarantined OASST1 metadata audit also counts 19,957 English parent-child
pairs whose two messages are positively reviewed, not deleted, and have four
selected upstream labels assessed at zero. This is only a preliminary metadata
filter: pairs may share trees, the labels are incomplete, and none is approved
or exported. Further privacy, technical, safety and benchmark checks are
required before measuring an accepted count.

An additional in-memory OASST1 diagnostic reports 16,247 pairs remaining after
selected metadata, validation-text/tree, privacy/quality and dedup heuristics.
It exports counts only; **zero records are accepted or exported**. Local
benchmark screening covered surviving pairs rather than every source-tree
message, and semantic leakage, contextual privacy, harmful content, rights,
technical quality, CyberSecEval and independent review remain open. See
`docs/reports/oasst1-candidate-review.md` for counts and reproducible commands.

After adding the count-only OASST1 screen, Ruff lint and format, mypy,
repository validation and progress-check passed; 354 non-integration tests
passed, one was deselected and two dependency warnings were emitted.

A coordinating AI reviewer, separate from the NIST adapter author but involved
in the broader work, reviewed ten NIST v2 train records across ten families.
The limited sample recommended four as source excerpts and six for revision;
common policy boilerplate, exercise scope and authentication caveats need work.
The hash-bound rubric ledger is `docs/reviews/nist-guidance-v2-sample-ai.json`.
This convenience sample is not representative, is not human review, and has
not been applied to the dataset.

A bounded exact response-level lexical audit of the NIST v2 train split compared
200,661 pairs: 20 scored at least 0.70 and six at least 0.75 on five-word-shingle
Jaccard; none reached 0.88. These are pair counts, not adjudicated duplicates.
No records were removed. See `docs/reports/nist-guidance-v2-response-similarity.json`.

The coordinating AI agent reviewed nine KEV v3 training records independently
of the adapter author, but participated in the overall task. All nine were
recommended for revision as standalone advice because applicability, source
verification or compactness needs work. This convenience sample is not human
review or representative coverage, and no decisions were applied. See the
hash-bound ledger in `docs/reviews/cisa-kev-v3-sample-ai.json`.

Privacy follow-up: the quality gate previously warned on email-shaped strings
even with `reject_pii` enabled and broadly exempted role-like prefixes. It now
rejects those candidates except two explicit public organizational contacts;
pattern checks still cannot prove absence of PII. Rebuilding KEV v3 and NIST v2
offline after the change produced identical train, validation, test and
quarantine files (all eight byte-for-byte comparisons matched); historical
manifests were not modified.

A hypothetical concatenation of only the two isolated train splits would have
1,742 records: 63.61% CISA and 36.39% NIST by record count. Their measured
canonical-text token total is 354,234, of which 67.99% is CISA and 32.01% NIST.
This is a concentration diagnostic, not a constructed balanced master or an
optimized training mixture; formatting and packing tokens are excluded.

The privacy gate now rejects non-exempt email-shaped strings when PII rejection
is enabled, and normalization quarantines fields exceeding the normalized
size limit rather than silently truncating. After both changes, new offline
rebuilds of KEV v3 and NIST v2 produced byte-identical train, validation, test
and quarantine files to their frozen reports. Pattern-based privacy checks
remain incomplete.

Following the email and truncation fixes, Ruff lint and formatting, mypy,
repository validation and progress-check passed; 358 non-integration tests
passed, one was deselected, and two dependency warnings were emitted.

The OSV schema specification was assessed at pinned commit
`513e3de15bd86e681d9eae40d43cc2ee686faaee`. Its root Apache-2.0 license and
file hash were checked, but real vulnerability examples, contact details and
third-party rights need review before ingestion. It remains unapproved and
contributes zero training records; see `docs/reports/osv-schema-candidate-review.md`.

When applying a valid review, the resulting record's stored content hash is now
also refreshed from the text. A regression check verifies the applied output;
no existing pilot artifacts were rewritten. The legacy text-only hash does not
bind chat roles or provenance; those changes still need separate review.

Archive acquisition now rejects tar special files, including FIFO and device
entries, during validation before extracting any member. This closes a local
filesystem hazard; it does not verify the trustworthiness of ordinary files or
remove the need for size limits and dataset-content screening.
After this change all required checks passed; 386 non-integration tests passed,
one was deselected, and two dependency warnings were emitted.

A pinned Go vulnerability database archive was acquired locally, not committed.
The count-only audit found 4,885 candidate OSV entries, including 20 withdrawn,
38 email-like matches, one exact-CVE benchmark overlap and six exact-CVE CISA
overlaps. The publisher states CC BY 4.0 for database entries and identifies
upstream sources; third-party notices, privacy, adapter design, full overlap and
technical review remain open. Zero entries were exported or approved. Reproduce
from `docs/reports/go-vulndb-candidate-review.md`.
The candidate audit is reproducible and tested; Ruff lint/format, mypy,
repository validation and progress-check passed, along with 387
non-integration tests (one deselected, two dependency warnings).
The v2 count-only report additionally finds 4,090 entries with at least one
fixed event and 1,010 with multiple affected-package objects. These counts do
not establish a universally fixed version or source readiness; the original
report remains preserved.

## Go advisory integration checkpoint

The disabled research-only source now has a pinned archive, a tested OSV
description adapter and separate experimental manifests. V3 retained 4,538 of
4,865 non-withdrawn normalized entries after automatic screening, but independent
AI review found all sampled rows presented a zero timestamp as a real date;
v1–v5 remain withheld. V6 corrects the timestamp, adds pinned per-entry
evidence links and removes summary repetitions. It retained 2,822 after 2,043
automatic quarantines; 2,013 were SimHash-near decisions and require an
over-filtering audit. V7 quarantined zero records under cross-split MinHash;
v8 removed two groups sharing CVEs with the CISA v6 reference and retains
2,820 records (2,531 train, 131 validation, 158 test).

An independent AI agent reviewed eight v6 training records: all need further
revision or source review, and the wrapper should specify that **structured**
affected-package ranges are omitted. No human review occurred. A separate AI
source review identified unresolved upstream attribution, references and
privacy issues. `docs/go-vulndb-source.md` records reproduction and limitations.
The license report now intersects generic license guidance with source scope;
the Go candidate is explicitly blocked for training, including older records
without scope metadata. This source block and embedded metadata are local policy
controls, not an independent legal finding.

V8's train text measured 351,329 pinned Qwen tokens, excluding formatting and
packing. The supplied Go, CISA and NIST views showed no exact/SimHash/CVE
cross-split findings; combined bounded MinHash found 12 same-split pairs and no
cross-source or cross-split pair among 4,774 records. Six locally available
benchmarks showed no exact-CVE or 13-gram matches in v8. These checks are
approximate and exclude the historical master and unavailable CyberSecEval.
Offline rebuilds reproduced v6, v7 and v8 split/quarantine hashes in separate
directories. No records were added to the historical master or approved for
training.

An independent AI audit reconstructed all 2,013 v6 near-duplicate decisions:
1,534 pairs had source-description word-set Jaccard below 0.25, and none
shared an alias. These indicators support investigation of over-filtering;
they are not adjudicated false positives and no record was restored. See
`docs/reports/go-v6-dedup-audit.md` for inputs and reproduction.

The next adapter revision changes the caveat to say structured affected-package
ranges are omitted, as recommended by the v6 AI reviewer. Reproducing v6 and its
dedup audit requires the adapter at commit `8278509`; later code changes the
record text and must be built as a new version.

After the source adapter, reference isolation, review and license policy
changes, Ruff lint/format, mypy (58 source files), repository validation and
progress-check passed. The non-integration suite passed 402 tests with one
deselected and two dependency warnings.

A pinned Dolly 15k general-instruction candidate was acquired locally and
assessed without exporting records. Its 15,011 entries include 4,467 contexts
identified by the publisher as Wikipedia-derived; per-record article/revision
attribution is absent. Independent AI source review found CC BY-SA 3.0 and
explicit publisher training intent, but attribution, share-alike, privacy,
quality and redistribution remain unresolved. A count-only screen found 16
normalized exact duplicates, seven email-pattern records, no secret-pattern
matches, and no exact-CVE or 13-gram hits in six available benchmarks. The
default quality heuristic accepted 9,454 entries; this is not an approved or
reviewed corpus. See `docs/reports/dolly15k-candidate-review.md`.

A new conservative prompt-override signature screen quarantines possible
instruction-injection text, including benign quotations that match; it is not
comprehensive poisoning detection. In OASST1 the second exploratory screen
flagged three pairs and left 16,245 after the sequential heuristics. These are
still unapproved and were not exported. Offline KEV v3 and NIST v2 rebuilds
after the gate change reproduced all eight split and quarantine files exactly.

The latest OASST1 count-only screen also quarantines low-confidence secret-like
patterns. Eleven pairs were flagged at that stage; 16,242 remain after the
sequential heuristics and are still unapproved and unexported. Response-only
checks identify seven exact and 45 SimHash-near answer matches among those
remaining, without adjudicating or removing them. The v2 and v3 reports capture
intermediate uncommitted implementations and are not reproducible from current
code; the v4 report binds the final script's input and benchmark hashes.

Current full checks after the prompt-override and response diagnostics: Ruff
lint and format, mypy, repository validation and progress-check passed; 365
non-integration tests passed, one was deselected, and two dependency warnings
were emitted.

An additional bounded MinHash/LSH diagnostic over the same 1,955 records found
four pairs at five-shingle Jaccard >= 0.80, all within the CISA train split;
none crossed sources or splits. Manual spot inspection showed each pair has
distinct CVE identifiers and overlapping descriptions. They are possible task
redundancy, not adjudicated duplicate vulnerabilities, so no records were
removed. Approximate candidate generation can miss pairs, uses a 100,000-pair
cap without saturation reporting, and does not detect conceptual overlap. See
`docs/reports/cisa-nist-overlap-v2.json`.

AI-assisted triage of the four CISA v3 train-only MinHash pairs found distinct
CVE identifiers in every pair, with identical source descriptions in two.
They remain flagged rather than removed; similarity does not prove identical
vulnerability facts. Record and source hashes are in
`docs/reviews/cisa-kev-v3-near-pair-triage.json`; this is not human review.

A later MinHash diagnostic showed the previous 100,000-candidate pass had
stopped after 880 of 1,955 records; its cross-split zero was incomplete. With a
2,000,000 cap (above all possible pairs), the full bounded pass found one
CISA train/validation near match and no cross-source matches. A new v5 derivative
quarantines the lower-priority training group, preserving held-out files. It has
1,236 records (1,107 train, 69 validation, 60 test); the ignored local
quarantine holds one record. A combined v5/NIST v2 recheck started all 1,954
records without hitting its cap and found no cross-split exact, SimHash, CVE-ID
or MinHash matches, with 11 same-split MinHash-near pairs. Six local benchmark
files yielded zero CVE-ID or 13-gram matches. These are lexical checks only;
CyberSecEval and the historical master remain unavailable. V5's train split
has 240,653 measured Qwen canonical-text tokens, excluding templates/packing.
A separate local rebuild reproduced all four split/quarantine files and the
new content-addressed version. V5 has not passed human or full technical review
and is not approved for training.

Synthesis now fails when the MinHash candidate cap is reached instead of
silently treating a partial pass as complete; the cap is configurable. A hit
still indicates a resource/quality blocker, and MinHash can miss paraphrases
without a cap hit. The previous v2 overlap report's cross-split zero must not
be treated as conclusive because its cap status was not observable.

The v5 derivative keeps the removed record in an ignored local quarantine file
with a reason and records its hash in the text-free manifest. A separate
count-only benchmark utility rechecked the view against the six available
benchmark files. The v5 derivative and combined overlap reports can be rebuilt
from the v3 parent and pinned data; the dataset still lacks human review and
all-source contamination coverage.

Created new v5-derived 256-record smoke and 1,000-record development training
subsets with their full parent validation and test splits, preserving the v3
profiles as historical artifacts. These single-source profiles are not balanced
master data and do not inherit training approval.

A literal comparison against the pinned catalog found the selected source
fields present in all 1,107 v5 training records after NFKC/whitespace
normalization. This is neither factual adjudication nor review; see
`docs/reports/cisa-kev-v5-field-check.json`.

After the MinHash cap and cross-split quarantine changes, Ruff lint/format,
mypy, repository validation and progress-check passed; 374 non-integration
tests passed, one was deselected and two dependency warnings were emitted.

Research preflight and training integrity now run the bounded cross-split
MinHash screen and fail on a match or candidate-cap hit. The cap is configurable
via `data.minhash_max_pairs`; the similarity threshold remains fixed at 0.80.
Direct verification of the local CISA v3 files reported one cross-split pair
and blocked that gate; the v5 view reported zero cross-split pairs with no cap
hit. This is not overall research readiness: benchmark, license, privacy,
semantic contamination and human-review blockers remain.
The MinHash implementation now computes signatures incrementally; when the
candidate budget saturates, it does not hash the remaining corpus. This saves
work on a failed bounded screen but does not make saturation a pass or remove
LSH's inherent false negatives.

After adding the mandatory research MinHash gate and lazy signature processing,
Ruff lint/format, mypy (58 source files), repository validation and
progress-check passed. The non-integration suite passed 377 tests with one
deselected and two dependency warnings. The full test report was generated
locally; no model was loaded or trained for this check.
The v5 view was rebuilt again after incremental MinHash processing; train,
validation, test and quarantine files remained byte-identical.

A further MinHash resource fix enforces the candidate budget within each
collision bucket, rather than checking only after the entire bucket. Focused
regression tests cover saturation and the research gate; exceeding the budget
still fails closed. The prior unsaturated 2,000,000-cap pilot checks did not
reach this branch.

After enforcing the MinHash budget within collision buckets, the required
checks passed again: Ruff lint/format, mypy, repository validation,
progress-check, and 378 non-integration tests (one deselected, two dependency
warnings).

The research cross-split MinHash gate now compares only across retained splits,
so within-split collision candidates do not exhaust its cross-split budget.
Test remains higher priority than validation, and validation than train; a
quarantined higher-split group is not indexed. The method is versioned in the
derivative fingerprint and still fails on cap saturation. On the CISA v3 parent
it compared 35,209 cross-split candidates instead of 193,452 all-split
candidates, detected the same one train/validation match, and produced v6 with
all split and quarantine files byte-identical to v5. The v6 content-and-method
version is `minhash-isolated-fc4bb55d13882f63`; a separate rebuild matched all
four files and the version. Combined v6/NIST checks found no cross-split matches
under exact, SimHash, CVE-ID or MinHash checks; six local benchmark files showed
no CISA v6 exact-CVE/13-gram matches. LSH is approximate and CyberSecEval,
historical master overlap, human review and full technical review remain open.
Single-source v6 smoke/development profiles are engineering artifacts only.

After the cross-split-only MinHash change, Ruff lint/format, mypy (58 source
files), repository validation and progress-check passed. The non-integration
suite passed 381 tests with one deselected and two dependency warnings.

The coordinating AI reviewer examined all nine NIST v2 training records flagged
for absolute language. Five are recommended as labeled source excerpts (several
matches are “not always” or “no guarantee”); four need assumptions, design
limits or current jurisdictional context. Combined with the earlier disjoint
ten-record convenience sample, 19 of 634 train records have documented AI
reviews: nine limited excerpt acceptances and ten revision recommendations.
This is not human review, not representative and not applied to the corpus.
See `docs/reviews/nist-guidance-v2-absolute-flags-ai.json`.

All nine records from the KEV v3 AI review sample are present unchanged by
content hash in v6 train. Their v3 recommendations remain relevant evidence,
but have not been applied as v6 review status or promoted to human review.

Review application now recomputes the hash from current record text rather than
trusting mutable metadata, excludes known author self-acceptance, retains negative
self-review for quarantine, rejects duplicate IDs across splits, and summarizes
only applicable reviews. Other independence is asserted rather than proven.
No pilot review decisions were applied in this change. Ruff lint/format, mypy,
repository validation and progress-check passed; 383 non-integration tests
passed, one was deselected, and two dependency warnings were emitted.

## Checkpoint 2026-12-05

### Completed since the previous checkpoint

- Added `scripts/audit_response_duplicates.py` and focused tests. It reports
  normalized exact answer repeats, approximate SimHash repeats, and cross-split
  answer candidates without exporting text or IDs.
- Added a pinned Dolly context-free adapter and isolated source-only views.
  The 15,011-record candidate has 75 later records with a normalized exact
  response already seen; the count-only source report also finds 16 exact full
  record duplicates, seven email-pattern records, and no secret-pattern hits.
  These are automatic counts; 9,454 entries passed the heuristic screen but
  have not passed technical or human review.
- Dolly v3 preserves the v2 split text while adding per-record source and terms
  links. Its current v5 MinHash derivative compared one cross-split candidate,
  removed none and did not hit the 2,000,000 candidate cap. V5 contains 6,863 records
  (6,174/333/356); training text measures 857,277 Qwen tokens. Independent AI
  review of eight v2 train records recommended two quarantines and six
  revisions; it is hash-bound to unchanged v2/v3/v5 text and was not applied.
- The first v4 derivative was only a staging build: its v3 parent manifest
  changed after provenance metadata was enriched. V5 was rebuilt from the
  current v3 manifest (SHA-256 `b3c1022058aeb8439b3b825dd94fc0b7cd886fb1d86f70ec7b00b45f2ba40668`),
  with version `minhash-isolated-1c9fba71de7c3663`. Its four split/quarantine
  hashes reproduce in a separate output path; the earlier v4 staging view is
  not treated as a published dataset version.
- Dolly's v5 record-level checks against six local evaluation files found no
  exact-CVE or 13-gram matches; the supplied Dolly/Go/CISA/NIST views contained
  11,637 records with no global exact/SimHash duplicate or cross-split record
  finding. A response-only audit found two repeated answers within train and
  one train/test SimHash candidate (four near pairs overall). Independent AI
  triage found that candidate to be a false positive: unrelated prompts and
  response token-set Jaccard 0.041769 despite Hamming distance 3. The test
  answer was incomplete. The pair was reviewed on v4 files and carried forward
  to v5 because its train/test split hashes are identical. See
  `docs/reviews/dolly-v4-response-candidate-ai.md`;
  this is not a corpus-wide leakage assessment or human review.
- Added a sequential Go v6 SimHash shadow comparison. Candidate source-aware
  confirmation thresholds reduced near-pair removals from 2,013 to 169 (word
  set Jaccard >=0.75), 76 (>=0.90), or 68 (exact word-set equality). These
  counts are pre-split hypotheses, not adjudicated false positives; no records
  were restored.

### Current blockers and next actions

- Dolly and Go remain research-only. Dolly CC BY-SA 3.0 attribution and
  share-alike obligations are unresolved; source records include Wikipedia
  context without per-article revision attribution. Dolly's small AI sample
  found substantial correctness issues. Go provenance and technical-review
  concerns remain, and shadow thresholds need independent adjudication.
- No human review is evidenced. Exact/SimHash/MinHash/CVE checks are bounded
  lexical screens, not semantic or source-wide validation.
- Reproduce v3/v5 in clean paths, rerun required repository checks, then
  checkpoint and push the draft PR. Continue source discovery only with
  versioned terms and training permission evidence; do not promote candidates
  whose rights or accuracy remain unresolved.
- This checkpoint started from feature branch head `bdaa6a7`. No 100k
  screened-record, 25-source, mixture optimization,
  human-review, or end-to-end training milestone is complete.

### Reproduction commands

With the pinned Dolly file, cached tokenizer and six local evaluation files:

```bash
python scripts/prepare_dataset.py \
  --config configs/dataset_dolly_context_free_v3.yaml --offline \
  --out /tmp/cyberlite-dolly-v3-rebuild \
  --manifest-dir /tmp/cyberlite-dolly-v3-manifest
python scripts/quarantine_cross_split_minhash.py \
  --splits-dir /tmp/cyberlite-dolly-v3-rebuild \
  --manifest data/manifests/dolly-context-free-experimental-v3/manifest.json \
  --out-dir /tmp/cyberlite-dolly-v5-rebuild --max-pairs 2000000
python scripts/audit_response_duplicates.py \
  --splits-dir /tmp/cyberlite-dolly-v5-rebuild \
  --out /tmp/cyberlite-dolly-response-audit.json
```

The raw candidate count-only screen is reproducible with
`python scripts/audit_dolly_candidate.py --source data/raw/dolly15k-research/source.jsonl --sha256 2df9083338b4abd6bceb5635764dab5d833b393b55759dffb0959b6fcbf794ec --eval-dir data/evaluation --out /tmp/dolly15k-candidate-counts.json`.

The v3/v5 offline rebuild reproduced all split and quarantine file hashes, and
the candidate count and v5 response audit JSON matched their committed reports.
The final required checks for this checkpoint passed: Ruff lint and format,
mypy over 58 source files, `pytest -m "not integration"` (409 passed, one
deselected, two dependency warnings), repository validation (753 files), and
progress-check (34/47 milestones). No training or model evaluation was run.

### RustSec source review checkpoint

- Investigated the RustSec advisory database at pinned revision
  `7720381ba9643c278c87f0a39c94c5e129d1522d`; its 629,670-byte archive has
  SHA-256
  `6cb4505ddd7815722d3a7da96d1271f65b98a4c942a6803e935c446134f7d142`.
  Added it as candidate 23 in the candidate ledger, disabled and blocked from
  training. It is not a registered or integrated training source.
- The metadata-only audit parsed 1,597 advisory files: 1,569 marked CC0-1.0
  and 28 marked CC-BY-4.0. Only one CC-BY entry has a direct GHSA URL in the
  documented `url` field; four have one in `references`. A further 1,020 CC0
  records carry GHSA aliases, which do not establish copied-text lineage.
  Other aggregate checks found 26 withdrawn advisories, 111 code-fenced
  records, six body email-pattern matches, and zero secret-pattern matches.
  The pattern checks are not a full privacy or content review.
- Identifier-only comparison found three shared CVE and two shared GHSA IDs
  with the local Go v8 pilot; no overlap with CISA KEV v6 or NIST guidance v2.
  These counts are not text-duplicate or semantic-overlap measurements.
- An independent AI source assessment recommends blocking ingestion pending
  source-owner/legal review, per-record provenance/attribution, privacy,
  technical review, and content-risk filtering. It is explicitly not legal,
  human technical, or training approval. No advisory text was exported and no
  records were added to training data.
- Rebuild the count-only report from the pinned, locally cached archive with:

```bash
python scripts/audit_rustsec_candidate.py \
  --archive data/cache/archives/rustsec-advisory-db-7720381.tar.gz \
  --source-dir data/cache/extracted/rustsec-advisory-db-7720381.tar-6cb4505ddd781572/advisory-db-7720381ba9643c278c87f0a39c94c5e129d1522d \
  --sha256 6cb4505ddd7815722d3a7da96d1271f65b98a4c942a6803e935c446134f7d142 \
  --revision 7720381ba9643c278c87f0a39c94c5e129d1522d \
  --compare-dir data/processed/go-vulndb-experimental-v8 \
  --compare-dir data/processed/cisa-kev-v6 \
  --compare-dir data/processed/nist-guidance-v2 \
  --out /tmp/rustsec-advisory-db-audit.json
```

  Report: `docs/reports/rustsec-advisory-db-audit.json`. Independent AI
  assessment: `docs/reviews/rustsec-advisory-db-source-ai.md`. Reconsider only
  after the explicit source-rights and per-record provenance blockers are
  resolved; do not normalize or build this source while blocked.
- The report was rebuilt to `/tmp/rustsec-advisory-db-audit-rebuilt.json`; its
  SHA-256 matched the committed report byte-for-byte. Focused tests passed (3).
  Full checks passed: Ruff lint, Ruff format, mypy (58 files),
  `pytest -m "not integration"` (412 passed, one deselected, two dependency
  warnings), repository validation (792 files), and progress-check (34/47,
  72%). No training or evaluation was run.

### NIST SP 800-61 Rev. 3 incident response profile pilot

- Acquired NIST SP 800-61 Rev. 3's official final PDF (1,040,566 bytes; SHA-256
  `e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d`). The
  adapter verifies this hash and Poppler `pdftotext` version 25.03.0, then
  extracts rows from Tables 2 and 3 only. The source is U.S. public-domain
  material per NIST's publication guidance, which requests attribution. The
  registry keeps the source disabled for implicit builds and records unresolved
  non-U.S. and trained-model questions.
- Final build `cyberlite-data-2.0.0-43949eb68d4a` contains 134 accepted rows:
  91 preparation/lessons-learned elements and 43 incident-response elements;
  train 116, validation 6, test 12. All are source-derived direct lookup cards
  with one task family. Difficulty is `unclassified` because these source cards
  have no calibrated difficulty rubric. This is a small isolated pilot, not a
  broad incident-response collection or a balanced-master contribution.
- Pinned Qwen3.5-0.8B tokenizer revision
  `2fc06364715b967f1860aea9cf38778875588b17` produced measured token lengths:
  p50 116, p90 219, p95 264, p99 313, max 328 (mean 136.87); none exceed 1,024.
  These counts omit collator and packing overhead. The tokenizer-only files are
  cached outside Git; no model weights were fetched for this task.
- Automated screens accepted all 134, rejected none, redacted zero secrets,
  removed zero exact or SimHash near duplicates, and reported zero cross-split
  group violations/leaks. Six local evaluation indexes covering 277,950
  13-grams had zero lexical matches. The report explicitly limits this to
  lexical overlap; it does not establish semantic independence. No human review
  is recorded (the review target is all 134 records).
- A hash-bound independent AI review of the first build found ten PDF
  line-wrap artifacts in records and assigned an uncalibrated `intermediate`
  difficulty label. The extractor now joins hyphenated continuations, tests
  cover split compounds and `[SP800-218]`, and the records are marked
  `unclassified`. The old review remains bound to the initial build; a second
  independent AI review of the corrected build confirmed all ten wrap fixes,
  cross-walked all 134 rows without missing/extra keys or prompt/response
  mismatches, and found no new extraction issue. That reviewer used the manifest
  token counts and could not independently reload the tokenizer cache. Neither
  AI review is human or legal review. The exact/SimHash shadow report found 0 non-exact pairs within
  one bit, one within two bits, and two within three bits; distinct CSF elements
  were retained.
- Rebuild the source-derived split files and reports with the pinned PDF and
  local tokenizer cache:

```bash
python scripts/prepare_dataset.py \
  --config configs/dataset_nist_incident_response_v1.yaml --offline --force
python scripts/audit_nist_profile_dedup.py
```

  The shadow report is `docs/reports/nist-800-61r3-dedup-shadow-v1.json`; the
  initial-build review is
  `docs/reviews/nist-incident-response-v1-independent-ai-review.md`; the
  corrected-build AI review is
  `docs/reviews/nist-incident-response-v1-rebuild-independent-ai-review.md`.
  A separate offline rebuild to `/tmp/cyberlite-nist-v1-rebuild` reproduced the
  train, validation, test, and empty quarantine SHA-256 values byte-for-byte.
  The license and contamination reports also matched byte-for-byte; the quality
  report differed only in split path strings because the rebuild output used a
  temporary directory.
  The corrected build remains a research pilot; human review, non-U.S./model
  rights review, wider incident-response coverage, and training approval remain
  open.
- Required repository checks on this checkpoint passed: Ruff lint and format,
  mypy (58 files), `pytest -m "not integration"` (420 passed, 1 deselected, 2
  dependency warnings), repository validation (796 files), and
  `make progress-check` (34/47 milestones, 72%). No model training or evaluation
  was run.
