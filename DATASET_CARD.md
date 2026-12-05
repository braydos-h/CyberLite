# CyberLite dataset card

## Dataset summary

CyberLite provides a **reproducible preparation pipeline and frozen manifests**,
not a redistributed security corpus. Bulk source text and derived splits stay
outside Git; only small synthetic examples, manifests, and text-free reports are
committed.

| Field | Value |
|---|---|
| Frozen pilot | `pilot-v2`, dataset version `cyberlite-data-2.0.0-04b01b437805` |
| Synthesis production build | `cyberlite-syn-2.0.0-c7a2b7f426ce-rev1`, 15,590 accepted |
| Balanced training view | `…-balanced-f13f867d`, 8,287 accepted |
| Pipeline version | `2.0.0` |
| Normalized inputs | 7,724 |
| Accepted records | 7,188 |
| Rejected / quarantined | 536 (417 near-duplicates, 119 quality) |
| Splits | train 6,351; validation 416; test 421 |
| Sources | ATT&CK, CWE, NVD, OWASP, Linux man-pages, OpenSSH, nftables, IETF RFCs, project-authored examples |
| Language | English |
| Licenses | Source-dependent; see the committed license report |
| Distribution | Manifests and reports only; external source text is not redistributed |
| Manual review | **Not completed** (200 samples generated, zero reviewed) |
| Training readiness | **Blocked**: frozen-manifest/license gates are implemented, but unresolved licensing, manual review, and external pre-registration are unfinished |
| Trainer access | Production configs require manifest `cyberlite-data-2.0.0-04b01b437805`, split counts 6,351 / 416 / 421, and a passing training license policy |
| Maintainer | CyberLite contributors |

The original ATT&CK + CWE slice remains frozen under
[`data/manifests/pilot-attack-cwe-v1/`](../data/manifests/pilot-attack-cwe-v1/README.md):
2,102 records in, 2,006 out, with its own manifest and hashes.

## Motivation

The pipeline exists to make cybersecurity post-training data auditable:

- every record carries source, license, URL, version, and upstream identifiers;
- cleaning, secret redaction, and PII checks are explicit;
- exact and near-duplicate removal is deterministic and global;
- benchmark contamination is screened per benchmark before splitting;
- related sections are grouped so one document cannot straddle splits;
- splits and manifests are content-addressed and reproducible offline;
- bulk data and restricted benchmarks stay out of Git;
- manual review is never implied by an automated check.

## Composition

### Go vulnerability experimental collection

The research-only Go v8 derivative contains 2,820 automatically screened
records, independently isolated from a CISA reference by exact CVE identifier.
It is not part of the frozen master or approved for training. Two independent
AI reviews found an upstream placeholder-date issue in the earlier v5 build,
and remaining source, attribution and technical-quality questions in v6; the
corrected derivative has evidence of potentially excessive SimHash filtering.
Human review has not occurred. Details, counts and rebuild commands are in
[`docs/go-vulndb-source.md`](docs/go-vulndb-source.md).

### Dolly general-instruction candidate

The isolated context-free Dolly v5 derivative contains 6,863 automatically
screened examples (6,174 train, 333 validation and 356 test). Its bounded
cross-split MinHash check examined one candidate pair and removed none. A
response-only audit found two exact repeated answers in train and one
train/test SimHash candidate, which an independent pair-level AI triage
classified as a false positive based on unrelated prompts and low token-set
overlap. That triage also found the short test answer incomplete. An independent
AI review of eight train records recommended revision or quarantine for every
sampled record, including two material factual errors. The source is licensed CC BY-SA 3.0, but
attribution and share-alike obligations remain unresolved, and human review has
not occurred. The source is blocked from training. See
[`docs/reports/dolly15k-candidate-review.md`](docs/reports/dolly15k-candidate-review.md).

### NIST SP 800-61 Rev. 3 incident response pilot

The isolated `nist-incident-response-v1` collection contains 134 source-derived
CSF 2.0 profile cards (91 preparation and lessons-learned rows, 43 incident
response rows): 116 train, 6 validation and 12 test. It covers only the two
profile tables, uses one direct lookup task family, and is not a broad incident
response corpus or part of the balanced training view. Difficulty is marked
`unclassified`; no curriculum level has been calibrated.

The official 1,040,566-byte PDF is pinned by SHA-256
`e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d`; extraction
uses Poppler `pdftotext` 25.03.0. The final build is
`cyberlite-data-2.0.0-43949eb68d4a`. It accepted 134 records, rejected none,
found no exact duplicates or split leaks, and suppressed no near duplicates.
A separate full-pair SimHash report found one pair within two bits and two
within three bits; the distinct CSF elements remain in the pilot. Six local
evaluation indexes covering 277,950 13-grams produced zero lexical matches.
That result does not rule out paraphrased or conceptual contamination.

Token lengths were measured using the Qwen3.5-0.8B tokenizer at pinned revision
`2fc06364715b967f1860aea9cf38778875588b17`: p50 116, p90 219, p95 264, p99
313, maximum 328. No record exceeds the configured 1,024-token sequence limit.
These lengths exclude training collator and packing overhead.

NIST states SP 800 publications are not subject to U.S. copyright and requests
attribution. The source remains disabled in implicit builds; non-U.S. rights and
trained-model questions are unresolved. Human review has not occurred, and the
pilot is not cleared for production training. An initial independent AI review
found ten PDF line-wrap artifacts; the parser was corrected and a second AI
review confirmed all ten fixes and found no new extraction issue. Neither
report is human or legal approval. See the hash-bound reports:
[`initial AI review`](docs/reviews/nist-incident-response-v1-independent-ai-review.md),
[`corrected-build AI review`](docs/reviews/nist-incident-response-v1-rebuild-independent-ai-review.md),
and [`deduplication shadow audit`](docs/reports/nist-800-61r3-dedup-shadow-v1.json).

### Frozen `pilot-v2`

| Source | Accepted records | Task categories |
|---|---:|---|
| MITRE ATT&CK | 959 | attack-technique, defensive-control |
| MITRE CWE | 906 | weakness |
| NIST NVD | 2,615 | vulnerability |
| OWASP Cheat Sheet Series | 1,965 | documentation, secure-coding |
| Linux man-pages | 246 | permissions, networking, logging-monitoring, cryptography, system-administration |
| OpenSSH manual | 28 | system-hardening, ssh |
| nftables manual | 40 | system-hardening |
| IETF RFCs | 393 | tls, dns, ssh, logging-monitoring, networking |
| Project-authored examples | 36 | incident-response, vulnerability-remediation, secure-coding, detection-engineering, log-analysis, system-administration |
| **Total** | **7,188** | 19 task categories |

| License | Records |
|---|---:|
| `CC-BY-SA-4.0` | 1,967 |
| `Public-Domain` | 2,961 |
| `MITRE-ATTACK` | 977 |
| `MITRE-CWE` | 954 |
| `IETF-Trust` | 395 |
| `Linux-man-pages-copyleft` | 156 |
| `Linux-man-pages-1-para` | 67 |
| `OpenSSH` | 28 |
| `GPL-2.0-only` | 40 |
| `GPL-2.0-or-later` | 10 |
| `GPL-3.0-or-later` | 8 |
| `GPL-1.0-or-later` | 6 |
| `Synthetic` | 36 |

License counts are measured after cleaning and before global deduplication; the
accepted-record table is authoritative for final composition.

### Synthesis expansion (production build)

Measured from `data/manifests/synthesis-production/manifest.json` and the
accepted splits. The stage target was 25,000 accepted records; the validated
corpus reached **15,590**. The target was not padded. A mixture-capped training
view of **8,287** records is published separately.

| Field | Value |
|---|---:|
| Generated candidates | 22,503 |
| Accepted unique records | 15,590 |
| Rejected after automated gates | 6,900 |
| Review-quarantined after independent sampling | 13 |
| Acceptance rate | 69.3% |
| Splits (train / validation / test) | 13,990 / 818 / 782 |
| Curated synthetic / source-derived | 1,781 / 13,809 |
| Preference pairs (separate schema) | 183 |
| Exact duplicates | 0 |
| SimHash near-duplicates removed | 3,625 |
| MinHash/LSH near-duplicates removed | 6 |
| Response-level duplicate answers removed | 3,052 |
| Records dropped over 1,024 tokens | 200 |
| 13-gram contamination removals | 0 of 277,950 per-file indexed n-grams (6 evaluation files) |
| Cross-split leakage findings | 0 |
| Group split violations | 0 |
| Token p50 / p95 / p99 / max | 376 / 772 / 892 / 1,024 |
| AI-independently-reviewed records | 5 (0.03%); all other accepted records automated-screened |
| Human-reviewed records | 0 |
| Accepted-review mean (5 records) | 8.69 overall, 9.15 technical, 9.00 grounding |

Source distribution: NVD 7,317; MITRE CWE 2,192; OWASP 1,924; synthetic 1,781;
MITRE ATT&CK 1,585; IETF RFCs 493; Linux man-pages 197; nftables 39; OpenSSH 8;
project examples 35.

Task-family distribution (largest): vulnerability-classification 6,656;
instruction-response 2,482; attack-technique-recognition 1,342; structured-json
1,251; uncertainty-handling 605; false-positive-recognition 569; secure code
review 562; vulnerability remediation 526; multiple-choice 402; detection-rule
interpretation 26; incident investigation 6.

Difficulty (assigned proxy, not calibrated): foundational 2,262; intermediate
11,559; advanced 1,677; expert 92 (0.6%). The expert share is below the 5%
planning target; expert records were not padded or relabelled to meet a quota.

The **balanced view** (`data/manifests/synthesis-production-balanced/`) applies
the family/domain caps in `configs/synthesis/mix.yaml` and the 30/40/25/5
difficulty targets: 8,287 records, split 7,418 / 462 / 407. It is the
recommended training mixture; the full build remains the archive. Both views
keep the same group-aware split membership.

The production build's rejection ledger is dominated by near-duplicate and
response-level duplicate removal, not by factual screening. Independent review
coverage is **5 records** after content-hash-bound review application; 29
records were sampled against the final corpus, 5 accepted, 13 quarantined, and
the rest revised or stale. The accepted-review means meet the 8.5/9/9 rubric,
but this is not evidence that the other 15,585 records are correct. The
independent audit verdict is conditional; this corpus is **not approved for
training** until review coverage and the open factual defects are resolved.
CyberSecEval remains unavailable, so contamination coverage is incomplete.

### Committed smoke set and project examples

`data/seed/smoke.jsonl` contains 34 original examples for pipeline validation.
`data/seed/project_examples_v1.jsonl` adds 36 original defensive examples across
six categories. They are **AI-assisted drafts**, labeled
`review_status: pending-human-review`, and must not be described as manually
verified.

`data/evaluation/smoke_eval.jsonl` contains eight disjoint synthetic items for
harness validation. `data/evaluation/baseline_probe_v1.jsonl` contains 36
project-authored capability-probe items. Neither is a validated benchmark.

## Collection and processing

1. **Explicit acquisition.** A build downloads only when `--download` is passed
   or the dataset configuration enables pinned acquisition. `--offline` forbids
   network I/O.
2. **Normalization.** STIX, CWE XML/ZIP, NVD JSON, Markdown, roff/mdoc, RFC text,
   and JSONL adapters preserve provenance and upstream identifiers.
3. **Cleaning.** Unicode and line-ending normalization; code indentation is
   preserved; fields over the normalized size limit are quarantined rather than
   silently truncated, and fenced code blocks are never split at arbitrary
   character offsets.
4. **Secret and PII handling.** Redaction of private keys, cloud keys, tokens,
   JWTs, connection-string passwords, and contextual high-entropy blobs.
   When `reject_pii` is enabled, email candidates, SSNs, payment-card patterns
   and unredacted secrets are quarantined. Two explicitly listed public
   organizational contacts are exempt from email matching. The quality gate screens
   all training text, including prompts, chat turns, and fill-in-middle context;
   these pattern-based checks cannot guarantee detection of all sensitive data.
   Conservative prompt-override signatures also quarantine matches, including
   possible benign quotations; they do not detect all prompt injection.
5. **License gate.** Per-record licenses are checked against the configured
   allowlist. Man-pages without an explicit SPDX identifier are quarantined.
6. **Quality gate.** Empty/short/long responses, repeated lines, boilerplate,
   link-heavy text, low-information records, broken metadata, and missing
   provenance are rejected or reported.
7. **Deduplication.** Exact normalized hash plus banded 64-bit SimHash, default
   Hamming threshold 3. Duplicates are removed globally; cross-source duplicates
   are counted.
8. **Contamination screen.** Exact CVE identifiers and 13-gram overlap against
   locally available evaluation JSONL files. Records at or above 20% lexical
   overlap and groups with matching identifiers are quarantined. Per-benchmark versions,
   licenses, hashes, item counts, and n-gram counts are recorded.
9. **Splitting.** Deterministic group-aware hashing; 90/5/5 by default. Exact,
   SimHash and CVE-ID cross-split leakage is checked. Research preflight also
   requires a bounded MinHash cross-split screen and fails on matches or a
   saturated candidate cap; MinHash remains an approximate lexical check.
10. **Token reporting.** Qwen3.5-0.8B tokenizer percentiles and truncation risk at
    512/1024/2048/4096/8192 tokens. If the tokenizer is unavailable, a
    character-based estimate is labeled as estimated.
11. **Manifest and audit.** Split hashes, config/source hashes, quality,
    contamination, license, and audit reports are written without source text.

## Measured quality and leakage statistics

The following table describes the frozen historical `pilot-v2` build, not the
newer source pilots or their current screening rules.

| Check | Result |
|---|---|
| Secret redactions applied | 8 |
| Exact duplicates removed | 0 |
| Near duplicates removed | 417 |
| Quality rejections | 119 (77 repeated lines, 28 PII, 14 link-heavy) |
| Cross-source duplicates removed | 0 |
| Evaluation n-grams indexed | 241,515 |
| Benchmarks screened | SecEval 2,182 items; baseline probe 36; smoke 8 |
| Contamination removals | 0 |
| Group split violations | 0 |
| Cross-split leakage findings | 0 |
| Missing provenance (accepted records) | 0 for URL, version, license, task, and upstream ID |

Token lengths with the real Qwen tokenizer (completion/chat text, no packing):

| Percentile | Tokens |
|---|---:|
| p50 | 373 |
| p90 | 616 |
| p95 | 798 |
| p99 | 1,539 |
| max | 3,474 |
| over 1,024 tokens | 216 records (3.01%) |

The 1,024-token threshold matches `configs/lora.yaml` and `configs/qlora.yaml`.
A high-overlap tail remains because some documentation sections contain large
code blocks that are intentionally preserved rather than cut mid-block. Training
must document truncation or packing behavior.

## Personal and sensitive information

The pipeline targets public technical documentation and project-authored
examples. It does not intentionally collect personal data. Secret and PII checks
are best-effort; logs, code, and security reports can still contain sensitive
material. The email screen exempts two explicitly listed public organizational contacts,
including `nvd@nist.gov`; other email-shaped strings are quarantined when
`reject_pii` is enabled, even if they resemble role addresses. Do not ingest production credentials, customer
data, or unauthorized target data.

## Biases and gaps

- English-language and Linux/networking-centric.
- Overrepresents vulnerabilities and frameworks with public documentation.
- Underrepresents proprietary environments, legacy systems, and non-English
  operational practice.
- ATT&CK/CWE/NVD descriptions are not ground truth and may be outdated.
- OWASP and manual-page coverage is limited by explicit allowlists and licenses.
- NVD coverage is a three-month publication window, not the full database.
- Project-authored examples are AI-assisted and not human-reviewed.
- The smoke set is synthetic and tiny; it validates code paths, not coverage.
- MCQ benchmarks reward test-taking behaviour and may not reflect operational
  skill.

## Expansion pilots (not a balanced training release)

A pinned CC0 CISA KEV snapshot v2 produced 1,241 automatically screened records:
1,112 train, 69 validation, and 60 test. The corpus contains dated catalog
summaries rather than remediation advice. Four records or groups were removed
because their CVE identifiers appeared in locally available evaluation material;
565 were excluded as SimHash near duplicates, and an audit indicates substantial
risk of lost distinct facts. The v2 train records contain 241,779 Qwen tokens of canonical text, excluding
formatting and packing; ten v2 records had independent AI review. A later v3
contains 1,237 automatically screened records (1,108 train, 69 validation,
60 test); a nine-record AI sample review recommended revision for all nine.
No human review is claimed. Cross-source leakage against the unavailable
historical corpus and review against CyberSecEval remain open.
See `docs/cisa-kev-source.md` and `docs/reports/cisa-kev-v2-dedup-analysis.md`.
A later v5 view quarantines one training group after a MinHash cross-split
match, leaving 1,236 records (1,107 train, 69 validation, 60 test); the held-out
splits are unchanged. Approximate checks on v5 combined with NIST v2 found no
cross-split matches, but missed semantic overlap remains possible. The
subsequent v6 view has byte-identical records and quarantine, with a new
cross-split-only screening method and content-and-method version. Neither view
is human-reviewed or approved for training.

A separate NIST guidance v2 pilot contains 718 automatically screened records
(634 train, 45 validation, 39 test); nine absolute-claim warnings and broader
technical review remain open after two targeted AI reviews covering 19 train
records. Those ledgers recommend revision for ten records; neither review is
human or representative. Its train split has 113,377 measured Qwen
canonical-text tokens, excluding template and packing overhead.

Separate small Go, Kubernetes RBAC, OpenSSF Scorecard and Rust documentation
pilots are exploratory.
Independent review identified technical and formatting problems. They are not
promoted into the training mixture. All source-specific profiles retain their
parent's unresolved licensing, review and contamination limitations.

## Evaluation and contamination

Evaluation data is kept in `data/evaluation/` and is never mixed into training.
The lexical screen is necessary but insufficient: paraphrased leakage,
translation, and memorization may remain. Benchmark licenses differ; SecEval is
CC BY-NC-SA 4.0 and evaluation-only, and CyberSecEval is obtained under upstream
terms. CyberLite does not redistribute either. CyberSecEval is registered but not
locally available, so it is an open contamination-coverage blocker.

## Distribution

- Code: Apache-2.0.
- Committed synthetic examples: intended for use with this repository; see
  `NOTICE`.
- External corpora: not distributed. Reproduce them from the source registry,
  dataset configuration, and manifest hashes.
- Model weights: not distributed.

## Maintenance

- Dataset versions are content-addressed in manifests.
- Source URLs, revisions, and licenses can change; re-verify before a new run.
- Report data-quality or safety issues through repository issues (not with
  sensitive data attached).
- Security issues follow `SECURITY.md`.
- A new build must regenerate the manifest, quality, contamination, license, and
  audit reports; never edit a frozen manifest by hand.
- Synthesis builds are reproducible from the committed packs and the frozen
  pilot train split; `docs/synthesis.md` documents the pipeline and the
  balanced-view distinction.

## Citation

Cite the repository using `CITATION.cff`. When publishing a derived dataset,
cite the upstream sources and record their versions, access dates, and licenses.
