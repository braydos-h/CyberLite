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

Falco v6 and Splunk v12 are the latest isolated detection-engineering profiles;
Falco v6 review is complete and the Splunk v12 independent AI review is
underway. NVD v1/v2 evidence is frozen; the NVD v2 AI review is complete, and
v3 has rebuilt the same cached pages with CVSS/CPE, reference, and CWE adapter
fixes. Its full audit and token measurement are running, and independent
technical review is underway. The PSF Python advisory profile is built and
independently reviewed; its historical CVE source rights and cross-split
overlap with NVD remain unresolved. CISA Bad Practices is independently
AI-reviewed. No human review is evidenced; the balanced historical master
remains unchanged.

## Reproduction and continuation

- Historical pilot recipe: `python scripts/prepare_dataset.py --config configs/dataset_pilot.yaml --force`.
  It can download data and writes historical paths; use a new config and paths
  for any new build. NVD API data is time-varying; historical cached input and
  checksums are needed for exact reproduction.
- Research readiness: `python scripts/train.py --config configs/lora_synthesis.yaml --preflight`.
- Required checks are listed in `AGENTS.md`.

## Remaining blockers

NVD v3 contains 156,970 automatically accepted records in one isolated profile,
so it exceeds the numeric 100,000-record threshold. The full v3 audit and
independent technical review are still running; this is not yet a globally
deduplicated, human-reviewed, training-approved corpus, and the broader domain
mixture remains narrow. The target of 25 suitable integrated sources is not
met. The registry lists 50 distinct external source keys, not 50 independent
publishers; 21 external keys have nonzero local manifest counts, including
exploratory profiles. No human review, matched training, or semantic benchmark
decontamination is evidenced. Source rights, review capacity, and the lack of a
visible NVIDIA GPU constrain progress.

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

## Checkpoint — Splunk detection engineering

Pinned Splunk Security Content commit
`689e177da0c31da9154b51d3dbdd2af40462a03c` (archive SHA-256
`c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e`). The
root Apache-2.0 license was copied verbatim to
`data/licenses/splunk-security-content-689e177-LICENSE` and hash-checked against
the archive. The snapshot contains no NOTICE file. The source remains disabled
for implicit builds; the versioned recipe opts in explicitly.

- The source audit parsed 2,229 YAML rules with no parse errors (2,114
  production, 99 experimental, 16 deprecated). Production-only deterministic
  screens accepted 1,513 rules and excluded 601. Overlapping exclusions include
  571 common-TLD hostname literals, 498 URLs, 28 IPv4 literals, ten long
  searches and 115 nonproduction records. The common-TLD check is not a public
  suffix list; PII and secret checks are not complete privacy review.
- Dataset version `cyberlite-data-2.0.0-f318e0347c9a` contains 1,476 accepted
  records (1,325/73/78) and 37 quarantined. Five benchmark CVE identifiers,
  four cross-split CVE identifiers, 26 one-bit SimHash near-duplicates, one PII
  candidate and one prompt-injection-like source string account for the
  rejections. Exact duplicates, secret redactions, configured one-bit leakage,
  and source provenance gaps are zero.
- A broader SimHash shadow found 104 unique cross-split candidate pairs at two
  or three bits; these have not been adjudicated and do not constitute a
  confirmed duplicate rate. MinHash covered 69,971 candidate pairs without
  hitting its cap and reported one same-split candidate at 0.8 similarity, with
  zero cross-split candidates. The available 13-gram evaluation index covered
  277,950 n-grams and found zero matches. Semantic contamination is unresolved.
- The Qwen3.5-0.8B tokenizer revision
  `2fc06364715b967f1860aea9cf38778875588b17` measured 782,634 canonical-text
  train tokens; 23 train examples exceed 1,024 tokens. This excludes template
  and packing overhead. Accepted records are endpoint-heavy and all share the
  `detection-engineering` task family.
- The completed independent AI review of a hash-bound 40-record sample found
  four unsupported ATT&CK mappings and recommended qualifying upstream
  false-positive statements. These findings led to versioned holds and wording
  changes in v2/v3; see
  `docs/reviews/splunk-detection-engineering-v1-independent-ai-review.md`.
  No human review has been completed. SPL is never executed, macros are
  unexpanded, syntax is unverified, and vendor-specific technical correctness
  remains under review. No training readiness is claimed.

Rebuild and audit commands:

```bash
python scripts/prepare_dataset.py --config configs/dataset_splunk_detection_engineering_v1.yaml --force
python scripts/audit_splunk_candidate.py --archive data/cache/archives/splunk-security-content-689e177.tar.gz --sha256 c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e --revision 689e177da0c31da9154b51d3dbdd2af40462a03c --out docs/reports/splunk-security-content-source-audit.json
python scripts/audit_dataset.py --dataset data/processed/splunk-detection-engineering-v1 --review-out data/processed/splunk-detection-engineering-v1/review_samples.jsonl --review-size 40 --seed 42 --max-seq-len 1024
python scripts/check_corpus_overlap.py --splits-dir data/processed/splunk-detection-engineering-v1 --minhash --out /tmp/splunk-overlap.json
python scripts/measure_dataset_tokens.py --input data/processed/splunk-detection-engineering-v1/train.jsonl --revision 2fc06364715b967f1860aea9cf38778875588b17 --max-seq-len 1024 --out /tmp/splunk-train-tokens.json
```

The archive and derived splits are ignored. The source audit, license copy,
manifest, and count-only reports are safe repository artifacts. The completed
The v1, v2, v3 and v5 independent AI reviews identified 22 source-rule mapping
concerns and led to the v6 holds below. The v4 follow-up verified the macro
metadata parser fix; v5 also found lossy NFKC normalization, now addressed in
v6. The v6 review is in progress. Human review, training/license approval, and
cross-source near-duplicate checks against the missing historical corpus remain
open.

## Checkpoint — Splunk detection engineering v3

V3 is a frozen intermediate; v5 is the current isolated Splunk pilot. Its recipe is
`configs/dataset_splunk_detection_engineering_v3.yaml`; source commit
`689e177da0c31da9154b51d3dbdd2af40462a03c` is pinned by archive SHA-256
`c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e`. The
archive's Apache-2.0 license text is retained and hash-checked at
`data/licenses/splunk-security-content-689e177-LICENSE`.

- The source audit parsed 2,229 YAML rules with no parse errors (2,114
  production, 99 experimental, 16 deprecated). Deterministic screens select
  1,513 production rules. Nine source rules flagged by two independent AI
  sample reviews are held before normalization, leaving 1,504 pipeline inputs.
  Hold reasons and report hashes are recorded in the v3 source audit and config.
- Dataset version `cyberlite-data-2.0.0-dbc824898c90` contains 1,471 accepted
  records (1,320 train, 70 validation, 81 test). The pipeline rejects 33 more:
  five evaluation-CVE matches, four cross-split CVE matches, 22 configured
  near-duplicates, one PII finding and one prompt-injection-like string. These
  pipeline rejections are separate from the nine source-level review holds.
  Final exported license count is 1,471 Apache-2.0; quality-passing pre-dedup
  count is 1,497.
- V3 card wording labels ATT&CK tags as unverified upstream metadata and
  qualifies source “no false positives” statements. The collection contains
  332 distinct upstream ATT&CK IDs; 1,457 records carry at least one tag. These
  labels remain only partially spot-checked and are not high-confidence truth.
  All 1,471 records remain unclassified for difficulty and belong to one task
  family. Endpoint-domain records number 1,215.
- Train canonical text contains 841,352 pinned Qwen tokens; p50 634, p90 791,
  p95 907, p99 1,141, max 1,696. Thirty train records exceed 1,024 tokens.
  Counts exclude chat-template and packing overhead.
- Exact duplicate count is zero and configured one-bit cross-split leakage is
  zero. Broader SimHash found 80 cross-split candidate pairs at two or three
  bits. MinHash reports six corpus candidates and zero cross-split candidates;
  these were not adjudicated. Six local evaluation indexes totaling 277,950
  13-grams found zero lexical matches. Conceptual and historical-master overlap
  remain unresolved.
- The v1 review flagged four source rules; v2 review flagged five additional
  sampled rules across four mapping concerns. V3 held those nine as whole
  rules. V3 review added six mapping concerns; v5 holds all six additional
  whole rules. The v4 review confirmed that corrected parsing removed the
  Markdown-fence false macro metadata across its 40 sampled records. No human
  review is complete; the manifest requires 200 records. No training approval
  is implied.
- SPL was not executed, macros were not expanded, and SPL syntax was not
  validated. The search excerpts are source-derived and inert. Attribution and
  legal review remain open; no deployment effectiveness is established.

Reproduce v3 from cached inputs and its versioned review-hold config:

```bash
.venv/bin/python scripts/audit_splunk_candidate.py \
  --archive data/cache/archives/splunk-security-content-689e177.tar.gz \
  --sha256 c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e \
  --revision 689e177da0c31da9154b51d3dbdd2af40462a03c \
  --apply-review-holds \
  --review-holds-config configs/dataset_splunk_detection_engineering_v3.yaml \
  --out /tmp/splunk-source-audit-v3.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_splunk_detection_engineering_v3.yaml --offline --force
.venv/bin/python scripts/audit_dataset.py \
  --dataset data/processed/splunk-detection-engineering-v3 \
  --review-out data/processed/splunk-detection-engineering-v3/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/check_corpus_overlap.py \
  --splits-dir data/processed/splunk-detection-engineering-v3 \
  --minhash --out /tmp/splunk-overlap-v3.json
.venv/bin/python scripts/measure_dataset_tokens.py \
  --input data/processed/splunk-detection-engineering-v3/train.jsonl \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --max-seq-len 1024 --out /tmp/splunk-train-tokens-v3.json
```

The v1/v2 reports and manifests are preserved. The v3 sample, manifest, source
audit and reports are hash-bound; raw archive and processed splits remain
ignored. A rebuild in the project virtual environment produced tokenizer-backed
quality lengths and the split hashes recorded by the manifest. This isolated
source remains far below overall record and source-diversity targets.

## Continuation — Splunk v4 normalization and v5 mapping review

V3's independent AI review report
`docs/reviews/splunk-detection-engineering-v3-independent-ai-review.md`
(SHA-256 `81d892b77e78cd42e02df7dab4a3fba8f68e4ea0630f8b201414f209fdc7e31d`)
identified that triple-backtick explanatory blocks were misparsed as macro
references in one record. It also identified six rules whose ATT&CK mappings
were weak or depended on unexpanded macro context. V4 changed the parser to
single-line, single-backtick tokens and added a regression test. Its focused AI
follow-up report
`docs/reviews/splunk-detection-engineering-v4-independent-ai-review.md`
(SHA-256 `3072a49550a52d5d4ac74f95888dc2e3c304f81bbb6bf05688be9cf244b2a3df`)
verified the parser output and sample/source correspondence for all 40 rows.
V4 did not yet hold the six mapping concerns.

V5 preserves the v4 parser fix and adds six record-level holds. Its source
config binds the 15 total holds to the v1, v2 and v3 AI reports. V5 build
`cyberlite-data-2.0.0-95b729ca067c` contains 1,465 accepted records (1,315
train, 69 validation, 81 test) from 1,498 pipeline inputs after source-level
holds. Thirty-three records are rejected by benchmark-ID, cross-split CVE,
near-duplicate, PII and prompt-injection screens. Exported license counts are
1,465 Apache-2.0; quality-passing pre-dedup count is 1,491.

- The full v5 collection has 331 distinct upstream ATT&CK IDs; 1,451 records
  carry at least one. Remaining mappings are not exhaustively verified.
  Domain counts include 1,210 endpoint records and 98 threat-domain records;
  task count remains 1,465 `detection-engineering`; all difficulty values are
  unclassified.
- Train canonical text contains 838,108 pinned Qwen tokens (p50 634, p90 791,
  p95 907, p99 1,141, maximum 1,696); 30/1,315 train records exceed 1,024.
  Template and packing overhead are excluded.
- Exact duplicates and configured one-bit cross-split findings are zero.
  Broader checks report 80 cross-split SimHash candidates, 163 total broad
  SimHash near candidates, six MinHash candidates, and zero cross-split MinHash
  candidates. These have not been adjudicated. Six local evaluation indexes
  with 277,950 total 13-grams produced zero matches. Semantic overlap and the
  missing historical master remain unresolved.
- The v5 40-record independent AI review is complete at
  `docs/reviews/splunk-detection-engineering-v5-independent-ai-review.md`
  (SHA-256 `478f0ffbdd753a896da03779d7af3e8e6ebb45cf1e2db6b5e5d5e4bed348e458`).
  It found a source-text fidelity issue from NFKC and seven additional sampled
  mapping concerns. V6 escapes the affected codepoints and holds all seven
  rules. Human review remains zero against the 200-record gate.

Rebuild v5 with its three hash-bound review reports and cached archive:

```bash
.venv/bin/python scripts/audit_splunk_candidate.py \
  --archive data/cache/archives/splunk-security-content-689e177.tar.gz \
  --sha256 c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e \
  --revision 689e177da0c31da9154b51d3dbdd2af40462a03c \
  --apply-review-holds \
  --review-holds-config configs/dataset_splunk_detection_engineering_v5.yaml \
  --out /tmp/splunk-source-audit-v5.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_splunk_detection_engineering_v5.yaml --offline --force
.venv/bin/python scripts/audit_dataset.py \
  --dataset data/processed/splunk-detection-engineering-v5 \
  --review-out data/processed/splunk-detection-engineering-v5/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/check_corpus_overlap.py \
  --splits-dir data/processed/splunk-detection-engineering-v5 \
  --minhash --out /tmp/splunk-overlap-v5.json
.venv/bin/python scripts/measure_dataset_tokens.py \
  --input data/processed/splunk-detection-engineering-v5/train.jsonl \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --max-seq-len 1024 --out /tmp/splunk-train-tokens-v5.json
```

## Reviewed snapshot — Splunk detection engineering v6

V5's hash-bound independent AI report found that NFKC converted the
superscript-obfuscated string `/ᵖᵃckᵃge` to `/package`, removing the source
behavior distinction. It also raised seven additional ATT&CK mapping concerns
across sampled records. V6 introduces an opt-in normalizer that escapes
single-codepoint NFKC-changing characters before the general cleaner and adds
count-only source-wide NFKC reporting. V6's regression test verifies the
source-preserving form `\u1d56\u1d43` and the corresponding codepoint metadata.
This is a reversible representation; it does not validate command behavior.

- Source audit `docs/reports/splunk-security-content-source-audit-v6.json`
  parsed 2,229 YAML rules, with zero parse errors. Deterministic screens select
  1,513 production rules; 22 source holds from four hash-bound AI reports leave
  1,491 pipeline inputs. Count-only Unicode audit finds NFKC-changing
  codepoints in five production source rules, four eligible after holds. Across
  the selected fields it measures U+00B5 (9 occurrences), U+2011 (3), U+1D43
  (2), and U+1D56 (1). It exports no source text; it does not account for
  multi-codepoint composition.
- Dataset `cyberlite-data-2.0.0-9cd4664829b2` contains 1,458 accepted records
  (1,308 train, 69 validation, 81 test) and 33 pipeline rejections (five
  evaluation-CVE, four cross-split CVE, 22 configured near-duplicate, one PII,
  one prompt-injection-like). Final license count: 1,458 Apache-2.0; quality
  accepted pre-dedup: 1,484.
- The train split contains 834,167 pinned Qwen tokens; p50 634, p90 792, p95
  907, p99 1,141, max 1,696. Thirty of 1,308 train rows exceed 1,024 tokens.
  Templates and packing are excluded. There are 330 distinct upstream ATT&CK
  IDs and 1,444 records with tags. The collection is still one source and one
  task family; all difficulty labels remain unclassified.
- Exact duplicates and configured one-bit cross-split findings are zero.
  Broader SimHash reports 80 cross-split candidate pairs and 160 broad near
  records; MinHash reports six corpus candidates with none cross-split. These
  are not adjudicated. Six local evaluation indexes covering 277,950 13-grams
  produce zero lexical matches. Semantic and historical-master overlap remain
  unknown.
- The v6 independent AI review is complete at
  `docs/reviews/splunk-detection-engineering-v6-independent-ai-review.md`
  (SHA-256 `832d44bae2b170447e33360b09d14ed76d07c6562797209618e75d9bd4c7966e`).
  It confirmed the 22 earlier holds and the parser and NFKC fixes, then found
  three additional mapping concerns still accepted in v6: T1587.003 on root
  certificate installation, T1543.003 on `cldapi.dll` loading, and T1588.002 on
  NirSoft utility execution. V7 applies these three new holds. Human review
  remains zero against a 200-record gate.
- V6 artifact hashes: sample
  `1b4c062a4fad2e32ced1ee754ceb0b31f521b7361c06f5e227b2f18061b06530`, manifest
  `fe489922b15820b39a98dee0d7a638219feb0ab9c92d2b5b52420d4b00df300a`, source
  audit `1c10ebca7b5fb716b1383121b86c35cdb30928fc1a80ff2aa55e28fc90887577`,
  overlap `7c8f2399cec14f04eaf203bf313b57b41dff3b8cdb101b1123d24bbc56e546aa`,
  train-token report
  `02dd488f9ebe77ec92776a955a85d11fec9900ecc188d3355503a2a3854edcf2`.
  No model training, benchmark evaluation, or production deployment was run.
- The source registry used by v1-v6 is preserved at
  `data/registry_snapshots/sources-518da6c845d7.yaml` (SHA-256
  `518da6c845d7de9cc57d7a31f0c2a4fbcee764447ea36298764a4fcf0de6f79d`). The
  current registry includes the separately reviewed Falco source; the v6
  replay config uses the frozen pre-Falco registry so source input hashes stay
  tied to the historical snapshot.

Reproduce v6 from the cached pinned archive:

```bash
.venv/bin/python scripts/audit_splunk_candidate.py \
  --archive data/cache/archives/splunk-security-content-689e177.tar.gz \
  --sha256 c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e \
  --revision 689e177da0c31da9154b51d3dbdd2af40462a03c \
  --apply-review-holds \
  --review-holds-config configs/dataset_splunk_detection_engineering_v6_repro.yaml \
  --out /tmp/splunk-source-audit-v6.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_splunk_detection_engineering_v6_repro.yaml \
  --offline --force --out /tmp/cyberlite-splunk-v6-rebuild \
  --manifest-dir /tmp/cyberlite-splunk-v6-rebuild-manifest
.venv/bin/python scripts/audit_dataset.py \
  --dataset /tmp/cyberlite-splunk-v6-rebuild \
  --review-out /tmp/cyberlite-splunk-v6-rebuild/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/check_corpus_overlap.py \
  --splits-dir /tmp/cyberlite-splunk-v6-rebuild \
  --minhash --out /tmp/splunk-overlap-v6.json
.venv/bin/python scripts/measure_dataset_tokens.py \
  --input /tmp/cyberlite-splunk-v6-rebuild/train.jsonl \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --max-seq-len 1024 --out /tmp/splunk-train-tokens-v6.json
```

Validation after the v6 implementation: `ruff check cyberlite scripts tests`
passed; Ruff format check passed for 187 files; mypy passed for 58 source files;
the non-integration suite passed 437 tests (one deselected, two dependency
warnings); repository validation passed for 809 files; `make progress-check`
passed (34/47 milestones, 72%). Training preflight using
`configs/lora_synthesis.yaml` failed because the registered balanced-master
train/validation/test files and cross-split MinHash inputs are absent; human
review and external preregistration remain pending. No training was run.

## Current checkpoint — Splunk v7 and Falco v1

### Splunk v7

V7 carries the 22 prior source holds plus the three mapping concerns found in
the v6 independent AI review. The v7 source audit registers and applies 25
holds, leaving 1,488 pipeline inputs from 1,513 deterministic candidates.
V7's dataset version is `cyberlite-data-2.0.0-084517dab989`: 1,455 accepted
records (1,307 train, 68 validation, 80 test), 33 pipeline rejections, all
Apache-2.0. It contains 329 distinct upstream ATT&CK IDs and 1,441 tagged
records. ATT&CK coverage is not exhaustive or independently verified.

V7 train canonical text contains 833,243 pinned Qwen tokens (p50 634, p90
791, p95 907, p99 1,141, max 1,696); 30/1,307 train examples exceed 1,024.
The exact and configured one-bit duplicate/leakage checks return zero. A broad
SimHash screen reports 80 cross-split candidates; MinHash reports six corpus
candidates, none cross-split. The candidates are not adjudicated. Six local
evaluation indexes with 277,950 13-grams report zero lexical matches; semantic
and historical-master overlap remain open.

V7 report hashes: sample
`8a86e201868fa0af5a2ea429735856d3c3865938d7b3ecaecdd83e2aa66e81f1`, manifest
`64f3ffe178ab9df78136a78097203723be9a3510697045c5c08fecd91a383d08`, source
audit `069a6fc9022da52b2c1a4201c2a085c00c9b2ea4f774ce79cbc12d6e1054e9b6`,
overlap `ab070ef995ce55088903f92261ac46e21ad46da766ca9026e7d64a8a321adfa1`,
tokens `6b4e22441bf6602eea99cf1150ab0564136c7cfdbb3c48d42c8ce3fd0a094ffb`,
and config `3a35c9334cc0fd4c8df091f44481331b93641494687a598b4492376c47059962`.
Independent AI review is in progress; human review remains zero against 200.

### Falco v1

The pinned Falco archive at commit `e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428`
is 278,689 bytes (SHA-256
`9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268`). The
root Apache-2.0 license is retained and its digest is recorded. The audit
counts 25 stable, 32 incubating, 39 sandbox, and four deprecated rules. It
selects 57 enabled stable/incubating candidates; literal network screens leave
51. The isolated profile accepts all 51 (47 train, 2 validation, 2 test) and
rejects none. Train tokens: 17,015, all under 1,024.

A combined Falco/Splunk v7 overlap check reports zero exact cross-source
duplicates, zero cross-source SimHash near matches, and zero cross-source
MinHash candidates. It reports 81 broad cross-split SimHash pairs across both
collections and six MinHash candidates, none cross-split; neither candidate
set is adjudicated. An offline rebuild to `/tmp` reproduced Falco v1's train,
validation, test, and empty quarantine SHA-256 files exactly. The Falco
independent AI review is in progress; human review remains zero, and runtime
conditions, dependencies, and ATT&CK tags remain unverified.

Falco report hashes: sample
`03c163ef8f9f6a5bf3b1bac173134e51bad70cf4bf303e68678569f89267bb8c`, manifest
`82ca2aae6770fea4bd0021c354953b48c979585694837f695fff51dcfebffa5b`, source
audit `f8f1ddbf5de5efbd8f6d81394ef1918a47d4a632dcac7f51fe9d744c8e7a139b`,
overlap `a8552e0f5d54f60d99fe2a75a391a2c06508a608cd9032100377f6639238bcb7`,
tokens `c5bfa84265709d1da20179667c2bf290975b08a2479f04f903aea7484a656934`, and
config `9df97e07efdd7cadbfae15b9c25a7a37982138300b3d558d54aa5dfa89917aed`.

The Falco source audit found an upstream registry path mismatch for the
deprecated rules file (`rules/` in the registry versus `archive/` in the
snapshot). The deprecated file is excluded. All four audited rule files carry
Apache-2.0 SPDX headers, and the root license is pinned. This mismatch remains
disclosed in the source audit.

### Rebuild commands

```bash
.venv/bin/python scripts/audit_splunk_candidate.py \
  --archive data/cache/archives/splunk-security-content-689e177.tar.gz \
  --sha256 c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e \
  --revision 689e177da0c31da9154b51d3dbdd2af40462a03c \
  --apply-review-holds \
  --review-holds-config configs/dataset_splunk_detection_engineering_v7.yaml \
  --out /tmp/splunk-source-audit-v7.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_splunk_detection_engineering_v7.yaml --offline --force
.venv/bin/python scripts/audit_falco_candidate.py \
  --archive data/cache/archives/falco-rules-e7b066bf.tar.gz \
  --sha256 9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268 \
  --revision e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428 \
  --out /tmp/falco-source-audit-v1.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_falco_detection_engineering_v1.yaml --offline --force
```

## Current checkpoint — Falco v2, Splunk v8, NVD history

### Falco v2

Falco v2 applies three report-hash-bound holds from the v1 AI review. Its
count-only source audit yields 57 enabled stable/incubating candidates, six
deterministic literal-network exclusions, 51 candidates after source screens,
and 48 after review holds. The build rejects one record at the configured
one-bit SimHash threshold and accepts 47 (43 train, 2 validation, 2 test).
Exact duplicates are zero; the dataset audit reports six broader threshold-3
SimHash near candidates, not adjudicated duplicates. Train text contains
19,480 canonical-text Qwen tokens (p50 427, p90 562, p95 625, p99 983, max
983), with zero records over 1,024. Runtime engine/plugin requirements are
reported at selected-rule-file scope; direct macro/list references are listed
but not expanded. Conditions were not executed.

The v1 source review's within-corpus duplicate-count discrepancy is resolved
by a separate post-hoc, text-free audit report. It confirms five threshold-3
near candidates on 51 records while keeping exact duplicates separate; the
frozen v1 manifest and split hashes are unchanged.

V2 sample SHA-256 `457a465b8d4f928ef36efc275a9dee4636279ba99058372faec08a44f7cb5a43`,
manifest `97cfa60f5b2c886604c3d2e4bd491b7fdf6d15726e453737b32cc7a80931336a`,
source audit `e009e9357d2f4bb9b0ee18c52566839ec084f951089f02e395f41b29d4b31069`,
token report `7fe9520eb8b342e1f2423dca7e3ee3ec02bbc7736e0f9bd0afa650364cba399b`,
and config `8337cfa00cd027bf84385366e4313013e713ead38a721712b0c07dc865d685b0`.
An independent AI review of the new 40-record sample is in progress. Human
review remains zero.

### Splunk v8

V8 carries 25 earlier holds and nine more from its v7 review, for 34
hash-bound holds. The source audit records 1,513 production candidates and
1,479 inputs after holds. The pipeline rejects 33 records and accepts 1,446
(1,299 train, 68 validation, 79 test). Train text has 827,986 pinned Qwen
tokens; 30 of 1,299 train examples exceed 1,024 tokens. The dataset audit
reports 157 broad threshold-3 SimHash candidate records; they are not
adjudicated. Its independent 40-record AI review is in progress; no human
review is recorded.

V8 sample SHA-256 `7357a26df00e059592ae437944de945501e4362fcbb3da9d8d3853412caa58d3`,
manifest `c02e418c09e78302361e82f7db0b97bc94c5f0f7cdf076b29f4860d742a524a4`,
source audit `76ee8799c271532e2a2fb6507033374f1d079fb2c5a41115c121a4a7d2b3d4cf`,
token report `3fe5bc6ebc5d15944591c504d0382123aab5ce50c55cf9fb7309b954ec730196`,
and config `561ae8d0ba627b0d4bb49a136e1a16111e0ef564b2ab8bf50bfa9c8731acbfed`.

### Combined overlap

The Falco v2/Splunk v8 lexical screen covers 1,493 records, found no duplicate
IDs, exact duplicates, cross-source SimHash near matches, cross-source MinHash
pairs, or cross-split MinHash pairs. It reports 76 broader cross-split SimHash
findings and six MinHash candidates; these are not adjudicated. The report is
[`falco-splunk-cross-source-overlap-v3.json`](../reports/falco-splunk-cross-source-overlap-v3.json),
SHA-256 `5dbd7acb3f4185c590edc6a0c2188abea1051896aa6b84deadfe992265667562`.

### NVD historical collection in progress

The new profile `configs/dataset_nvd_history_v1.yaml` uses the registered
Public-Domain NVD API 2.0 source, a 2020-01-01 through 2025-12-31 publication
window, 2,000-record pages, no record cap, and a 1,024-token screen. All 19
120-day ranges have completed: 189,228 API entries across 104 cached pages,
with zero incomplete or truncated ranges. The full normalization and quality
build is still running, so this is an acquired-source count, not an accepted
training-record count. It uses the resumable cache and should be re-run without
`--force` to continue if the process exits before finishing:

```bash
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_nvd_history_v1.yaml
```

After acquisition, audit the dataset, measure Qwen-token lengths, check
evaluation contamination and overlap, and record accepted counts before
deciding whether this is suitable for a larger vulnerability-intelligence
profile. The 100,000-record objective and training readiness remain unproven;
no training was run.

## Current checkpoint — 2026-12-05

### Dataset profiles and review

- **NVD 2020–2025 v1:** 76,220 accepted (68,565 train, 3,801 validation,
  3,854 test), 104,243 rejected. Rejections include 101,951 quality failures,
  1,960 one-bit near-duplicate removals, 321 cross-split CVE removals, and 11
  evaluation-CVE exclusions. The 40-record independent AI review reconstructed
  all sampled records and found CVSSv2 severity omissions, lost CPE bounds and
  AND logic, reference duplication/truncation, and silently absent CWE detail.
  It is not human review. See
  `docs/reviews/nvd-vulnerability-intelligence-2020-2025-v1-independent-ai-review.md`.
- **NVD v2:** `configs/dataset_nvd_history_v2.yaml` adds contact email omission,
  CVSSv2 metric-wrapper severity, and source-preserving CPE operators, nested
  logic, vulnerable flags, and version bounds. The offline build accepted
  156,664 of 180,463 normalized records (140,913 train, 7,877 validation,
  7,874 test); it rejected 9,813 quality, 13,528 near-duplicate, 447
  cross-split-CVE and 11 evaluation-CVE records. Audit SHA-256
  `b1e0a8e78102fec2e0f8aa1811cd62f719645270879a610e63b1c8a50d6f7132` reports
  zero exact duplicates, zero strict cross-split findings, zero group split
  violations, and zero 13-gram matches across six local evaluation indexes
  (277,950 indexed n-grams). It also reports 20,298 threshold-3 SimHash
  candidates, unadjudicated, and no human review. The pinned train split has
  72,164,512 Qwen tokens (p50 447, p90 732, p95 918, p99 1,574, max 9,264;
  5,038 records exceed 1,024). Its separate 40-record AI technical review
  confirmed CVSSv2/CPE fixes and found duplicate references, silent missing
  CWE cases, and unclear CVSS source/version context. No human review is
  claimed. The v2 manifest pins the earlier
  source registry hash; exact registry bytes are preserved in
  `data/registry_snapshots/sources-c30f3d2fdcec.yaml`.
- **NVD v3:** `configs/dataset_nvd_history_v3.yaml` preserves v2 as frozen and
  rebuilds the cached NVD pages with the current normalizer, which deduplicates
  reference URLs, bounds displayed references, and explains absent or
  non-informative CWE values while retaining the v2 CVSSv2/CPE/contact fixes.
  Offline build accepted 156,970 records (141,188 train, 7,873 validation,
  7,909 test) and rejected 23,493 of 180,463 inputs. Full audit and Qwen token
  measurement are running; independent AI review is underway. Human review is
  still zero.
- **Falco v6:** 38 accepted (35 train, 2 validation, 1 test), one near-duplicate
  rejected, and 12 accumulated hash-bound review holds. The independent AI
  review reconstructed all 38 accepted rows and found no new high-confidence
  issue. Train text has 15,568 pinned Qwen tokens. Review SHA-256
  `74cd73e8a1aad8487066f1b094c50f9681cd748234624963720a8a194e7f3143`.
- **Splunk v11:** 1,424 accepted (1,280 train, 65 validation, 79 test), 33
  rejected, and 56 accumulated source-rule holds. Rejections: 22 duplicate,
  five benchmark identifier overlap, four cross-split CVE overlap, and two
  quality. Train text has 815,663 pinned Qwen tokens. Its independent AI review
  reconstructed the accepted sample and found five additional high-confidence
  ATT&CK mapping conflicts, which are held in v12.
- **Splunk v12:** 1,419 accepted (1,275 train, 65 validation, 79 test), 33
  rejected, with 61 accumulated source-rule holds. Audit reports zero exact
  duplicates, zero cross-split leakage, zero group-split violations, and 154
  threshold-3 SimHash candidates still unadjudicated. Train text measures
  812,213 pinned Qwen tokens. The independent v12 AI review found seven further mapping conflicts, held
  in v13; SPL execution and human review have not occurred.
- **Falco v6 + Splunk v11 lexical overlap:** 1,462 records, zero duplicate IDs
  and exact duplicates, 158 threshold-3 SimHash near candidates (zero observed
  cross-source), 76 broad cross-split SimHash findings, and six MinHash pairs
  with no cross-split pair. These are approximate, unadjudicated findings.
- **Falco v6 + Splunk v12 lexical overlap:** 1,457 records; the new v9
  pairwise diagnostic reports zero exact and cross-source near matches and 76
  broad cross-split SimHash candidates. These remain unadjudicated.
- **PSF Python advisories v1:** 194 accepted (176 train, 11 validation, 7
  test), five rejected (four CVE split conflicts, one duplicate), and 103,309
  measured Qwen train tokens. Its independent 40-record AI review reconstructed
  all sample records. Rights for historical CVE-derived text are unresolved.
  Count-only overlap with NVD v3 finds 60 shared CVEs and 14 matched pairs
  across different splits; these collections must not be combined pending
  identifier regrouping, rights review, and re-audit. The report contains no
  CVE identifiers or text.
- **CISA Bad Practices v1:** three CC0 source-derived records, all train; zero
  rejects and 439 measured Qwen tokens. The independent AI review confirms the
  three pinned quotations and scope, but no human review is claimed. The v1
  manifest's canonical config SHA is `c83f0483c3f94f5a312a1d793673550777b5117fe1523ee9111311b1ee2a61d3`;
  it matches `configs/dataset_cisa_bad_practices_v1_effective.yaml`. Raw YAML
  SHA is a different hash domain. Review:
  `docs/reports/cisa-bad-practices-v1-independent-ai-review.md`.

The profiles summarized above are isolated version artifacts and must not be
summed into a globally deduplicated or training-approved corpus. NVD v3 and PSF overlap each other and have unresolved
cross-split CVE pairs. Detection and vulnerability records may also overlap
conceptually. License-specific training decisions and semantic contamination
are not resolved by the listed local audits.

### Source research

`docs/reports/source-candidate-research-2026-12.md` records 50 distinct external
source keys after excluding internal sources and duplicate registry keys. This
is not 50 independent publishers. Twenty-one external keys have positive
counts in local manifests, but some are experimental and unresolved. The goal
of 25 suitable integrated sources is not met. PSF and CISA Bad Practices are
separate profiles; the PSF source is not cleared for combined training.

### Reproduction commands

```bash
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_nvd_history_v2.yaml --offline --force
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_nvd_history_v3.yaml --offline --force
.venv/bin/python scripts/audit_dataset.py --dataset data/processed/nvd-vulnerability-intelligence-2020-2025-v3 --out docs/reports/nvd-vulnerability-intelligence-2020-2025-v3-audit --review-out data/processed/nvd-vulnerability-intelligence-2020-2025-v3/review_samples.jsonl --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/audit_dataset.py --dataset data/processed/nvd-vulnerability-intelligence-2020-2025-v2 --out docs/reports/nvd-vulnerability-intelligence-2020-2025-v2-audit --review-out data/processed/nvd-vulnerability-intelligence-2020-2025-v2/review_samples.jsonl --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_falco_detection_engineering_v6.yaml --offline --force
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_splunk_detection_engineering_v11.yaml --offline --force
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_splunk_detection_engineering_v12.yaml --offline --force
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_psf_python_vulnerability_v1.yaml --offline --force
.venv/bin/python scripts/check_corpus_overlap.py --splits-dir data/processed/falco-detection-engineering-v6 --splits-dir data/processed/splunk-detection-engineering-v12 --out docs/reports/falco-splunk-cross-source-overlap-v9.json
.venv/bin/python scripts/audit_cve_cross_source_overlap.py --left data/processed/psf-python-vulnerability-intelligence-v1 --right data/processed/nvd-vulnerability-intelligence-2020-2025-v3 --out docs/reports/psf-nvd-cross-source-cve-overlap-v2.json
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_cisa_bad_practices_v1_effective.yaml --force
```

The CISA effective config reproduces the manifest's canonical config hash and
enables acquisition of the pinned 4,495-byte README; the source SHA is checked
by the adapter. Large raw source caches remain untracked. No training or model
evaluation has run because independent human review, license disposition,
cross-source checks, and training readiness are incomplete.

## Final handoff — 2026-12-05

NVD v3 audit completed with 156,970 accepted records; train canonical text
measured 72,827,428 Qwen tokens. Independent AI review identified 53 accepted
responses silently truncated at 20,000 characters and CVSS version/type omitted
from answers. The adapter now exposes oversized NVD responses to the quality
gate and prints CVSS version and metric type. Rebuild v4 from the pinned cache
after the final code change, then audit and review it before training:

```bash
.venv/bin/python scripts/prepare_dataset.py --config configs/dataset_nvd_history_v4.yaml --offline --force
```

Splunk v12 independent AI review found seven additional mapping conflicts.
The v13 configuration holds those rules; its isolated build accepted 1,412
records (1,269 train, 65 validation, 78 test), rejecting 33. Its audit and
independent review remain pending. Falco v6/Splunk v12 overlap found 76 broad
cross-split SimHash candidates; these are not adjudicated. PSF/NVD v3 has 14
cross-split matched CVE pairs. Do not combine these profiles until reconciled.
No human review, training, or model evaluation was performed.
