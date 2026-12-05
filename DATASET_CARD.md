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

### NVD 2020–2025 vulnerability-intelligence profiles

The frozen NVD v1 profile accepted 76,220 records (68,565 train, 3,801
validation and 3,854 test) from 189,228 acquired API entries. Its 40-record
AI-only review found CVSSv2 severity omissions, dropped CPE bounds and boolean
logic, unreported missing CWE mappings, and reference duplication/truncation.
Those defects remain in v1; its manifest and records are preserved.

NVD v2 is a separate 2020–2025 offline rebuild. Its adapter records CVSSv2
severity, preserves nested CPE operators, negation, vulnerable flags and
version bounds, and redacts description emails while omitting email-shaped
metric-source contacts. The pipeline accepted 156,664 records (140,913 train,
7,877 validation and 7,874 test) and rejected 23,799: 9,813 quality failures,
13,528 configured near-duplicate removals, 447 cross-split CVE groups, and 11
evaluation-CVE overlaps. The training split has 72,164,512 measured Qwen
tokens; p50 447, p90 732, p95 918, p99 1,574 and maximum 9,264. A total of
5,038 training records exceed 1,024 tokens. These token counts exclude chat
template, packing and collator overhead.

NVD v2 is a research collection, not an approved training corpus. Its
40-record AI review confirmed CVSSv2/CPE reconstruction and found duplicate
references in 23 sampled records, missing-CWE wording in four, and insufficient
CVSS version/source context. The audit found 1,789 Luhn-valid digit candidates;
they remain conservatively quarantined because they were not resolved as false
positives. V3 is a distinct offline build using reference URL deduplication,
bounded reference display, clearer absent/non-informative CWE wording, and the
v2 CVSSv2/CPE/contact fixes. It accepts 156,970 records (141,188 train, 7,873
validation, 7,909 test) from the pinned cache and rejects 23,493. Its audit is complete and train text measures 72,827,428 Qwen tokens.
Independent AI review found 53 silently truncated responses and missing CVSS
version/type in answers; the corrected v4 rebuild and review remain open. No human review has occurred; none of the NVD profiles is
approved for training. See the
[`NVD v1 AI review`](docs/reviews/nvd-vulnerability-intelligence-2020-2025-v1-independent-ai-review.md)
and the [dated expansion checkpoint](docs/execution/DATASET_EXPANSION_PROGRESS.md).

### PSF Python vulnerability-intelligence v1 isolated profile

The pinned PSF Advisory Database archive contains 199 Python advisories. The
profile accepts 194 records (176 train, 11 validation, 7 test) and rejects
five (four cross-split CVE groups and one duplicate). Train text measures
103,309 Qwen tokens. The adapter redacts contact-shaped strings, omits
email-containing references, and does not infer a release or verified fix from
Git commit events. The 40-record independent AI review reconstructed every
sampled record against the pinned source.

The repository declares CC BY 4.0, but its README describes historical
advisories converted from CVE records; rights to that source material remain
unresolved. A count-only source-overlap report finds 60 unique CVEs shared with
NVD v3, including 14 matched record pairs assigned to different splits. Do not
combine the profiles until source rights are resolved, CVE groups are aligned,
and leakage is re-audited. The archive, privacy, and AI-review reports are
documented in the [source research report](docs/reports/source-candidate-research-2026-12.md).

### CISA Bad Practices v1 isolated profile

The pinned CISA Bad Practices README yields three CC0-1.0 source-derived
records, all in train, with zero pipeline rejections and 439 measured Qwen
tokens. The deterministic templates preserve CISA's stated critical
infrastructure and National Critical Functions scope and do not imply a
finding about a particular system. An independent AI review checked all three
source quotations and the pinned hash; human review remains zero. The effective
offline rebuild config is
[`dataset_cisa_bad_practices_v1_effective.yaml`](configs/dataset_cisa_bad_practices_v1_effective.yaml).

### Falco detection-engineering v1 isolated pilot

The pinned Falco rules snapshot yielded 51 automatically screened records
(47 train, 2 validation, 2 test) from 57 enabled stable or incubating source
candidates. The source audit excluded six records with literal network
indicator findings. The dataset pipeline accepted all 51 and rejected none;
exact and configured one-bit near duplicates are zero. All records have
Apache-2.0 provenance and belong to the `detection-engineering` task family.

The train split contains 17,015 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 340, p90 478, p95
524, p99 768, max 768); none exceed the 1,024-token threshold. Counts exclude
chat-template overhead and packing. Difficulty remains unclassified.

The source cards preserve rule descriptions, conditions, output templates,
tags, maturity, and provenance. Falco conditions were not executed; macros,
lists, runtime/plugin dependencies, and ATT&CK tags remain unverified. The
upstream maturity label is not independent CyberLite review. A lexical screen
against the Splunk v7 pilot found zero exact or near cross-source matches; 81
broader cross-split SimHash candidates across the two collections were not
adjudicated. See the
[`Falco pilot and rebuild instructions`](docs/falco-rules-source.md), source
audit, token, and overlap reports. The hash-bound v1 AI review is complete and
identified three rule-specific concerns now held in v2; it also reported five
broader within-Falco SimHash candidates at threshold 3. Those candidates are
not adjudicated duplicates. Human review remains zero and v1 is not approved
for training.

### Falco detection-engineering v2 isolated pilot

Falco v2 applies three hash-bound holds from the v1 AI review: one source
description/condition conflict and two unsupported ATT&CK mappings. The source
audit reports 57 enabled stable/incubating candidates, six deterministic
network-literal exclusions, 51 eligible candidates before review holds, and
48 after holds. The pipeline rejected one additional record as a configured
one-bit near duplicate and accepted 47 (43 train, 2 validation, 2 test).
Exact duplicates are zero; a separate threshold-3 SimHash audit reports six
near-candidate records, not adjudicated duplicates.

The v2 cards carry runtime versions declared at selected rule-file scope and
list direct macro/list references found in the configured source files.
Those references remain unexpanded, and the rule conditions were not executed.
The train split contains 19,480 canonical-text Qwen tokens (p50 427, p90 562,
p95 625, p99 983, max 983), with no records above 1,024. The pinned
Falco/Splunk v8 cross-source screen reports zero exact, cross-source SimHash,
and MinHash pairs; it reports 76 broader cross-split SimHash findings and six
MinHash candidates across the two collections, none cross-split. These are
bounded lexical checks, not semantic independence or technical validation.
The 40-record v2 AI review is complete as AI review only; it identified four
more rule-specific concerns held in v3. Human review remains zero; v2 is not
approved for training. See the [Falco source report and rebuild
instructions](docs/falco-rules-source.md) and hash-bound v2 reports.

### Falco detection-engineering v3 isolated pilot

Falco v3 carries all seven hash-bound holds from the v1/v2 AI reviews. The
source audit retains 51 candidates after deterministic screens and 44 after
review holds; the pipeline rejects one configured one-bit near duplicate and
accepts 43 (40 train, 2 validation, 1 test). Exact duplicates are zero; the
separate threshold-3 audit reports five SimHash near-candidate records that
remain unadjudicated. The 40-record train split contains 17,674 canonical-text
Qwen tokens (p50 425, p90 556, p95 609, p99 628, max 628), with none above
1,024.

V3 is paired with Splunk v9 in the latest cross-source check. It reports zero
exact, cross-source SimHash, and cross-source MinHash pairs, plus 76 broad
cross-split SimHash findings and six MinHash candidates, none cross-split. The
40-record v3 AI review reconstructed all sampled cards and registered two
additional hash-bound holds, both applied in v4. V3 remains an historical
snapshot; human review remains zero. Rules are not compiled or executed, and
this isolated pilot is not approved for training.

### Falco detection-engineering v6 isolated pilot

Falco v6 applies twelve accumulated hash-bound AI review holds. The pinned
source audit leaves 39 candidates after those holds; the dataset pipeline
rejects one configured near duplicate and accepts 38 (35 train, 2 validation,
1 test). The independent AI review reconstructed all 38 accepted cards and
confirmed all twelve holds are absent from accepted splits and quarantine.
Train text contains 15,568 pinned Qwen tokens. No Falco rule was compiled or
executed, ATT&CK tags and runtime dependencies remain unverified, and no human
review has occurred. The collection is isolated and not approved for training.
See [the hash-bound v6 review](docs/reviews/falco-detection-engineering-v6-independent-ai-review.md),
[source audit](docs/reports/falco-rules-source-audit-v6.json),
[token report](docs/reports/falco-detection-engineering-v6-train-token-measurement.json),
and [source documentation](docs/falco-rules-source.md).

### Splunk Security Content v8 isolated pilot

V8 contains 1,446 automatically screened records (1,299 train, 68 validation,
79 test). The source audit selected 1,513 production candidates; 34 rules held
by six hash-bound AI reports leave 1,479 pipeline inputs. The pipeline
rejected 33 records: five evaluation-CVE overlaps, four cross-split CVE
overlaps, 22 configured near-duplicates, one PII candidate, and one
prompt-injection-like source string. Source-level holds are separate from
pipeline rejections.

The v8 train split contains 827,986 pinned Qwen tokens (p50 633, p90 792,
p95 907, p99 1,156, max 1,696); 30 of 1,299 train records exceed 1,024 tokens.
At threshold 3, the dataset audit reports 157 broader SimHash candidate
records; these are not adjudicated. The v8 AI review is complete and registered
seven high-confidence ATT&CK mapping holds in v9. It also describes five
lower-confidence source-owner candidates, which remain unheld pending further
evidence. V8 is a historical snapshot and is not approved for training. The
review is AI-only; human review remains zero.

### Splunk Security Content v9 isolated pilot

V9 applies all 41 hash-bound holds across the v1-v8 AI reports: 34 earlier
holds plus seven high-confidence mapping concerns found in v8. The source audit
reduces 1,513 production candidates to 1,472 pipeline inputs. The pipeline
rejects 33 records and accepts 1,439 (1,292 train, 68 validation, 79 test).
The 1,292-record train split contains 823,707 pinned Qwen tokens (p50 633,
p90 792, p95 907, p99 1,156, max 1,696); 30 train examples exceed 1,024
tokens. The dataset audit reports 156 broader threshold-3 SimHash candidate
records, not adjudicated duplicates.

The Falco v3/Splunk v9 cross-source report finds zero exact, cross-source
SimHash, or cross-source MinHash pairs. It reports 76 broader cross-split
SimHash findings and six MinHash candidates, none cross-split; these remain
unadjudicated. The v9 AI review is complete and its mapping recommendations
were carried into later source-hold profiles. Human review is zero, ATT&CK tags
remain upstream metadata, and no SPL was executed. V9 is not approved for
training.

### Splunk Security Content v11 isolated pilot

V11 applies 56 accumulated hash-bound source-rule holds to the pinned Splunk
Security Content snapshot. The source audit starts from 2,229 candidates,
including 2,114 production detections, and retains 1,457 after source holds.
The pipeline rejects 33 records (22 duplicate, five benchmark-CVE, four
cross-split-CVE and two quality) and accepts 1,424: 1,280 train, 65
validation and 79 test. The train split contains 815,663 pinned Qwen tokens;
p50 633, p90 792, p95 907, p99 1,156 and maximum 1,696, with 30 records over
1,024 tokens.

The v10 review's six new mapping findings were applied in v11: four as
`unsupported_attack_mapping` and two as lower-confidence
`weak_attack_mapping_candidate` holds. An independent v11 sample review is
complete and found five further high-confidence ATT&CK mapping conflicts; all
five are held in v12. No SPL was executed, macro definitions remain unexpanded, source
ATT&CK mappings outside held records remain unverified, and human review is
zero. A separate Falco v6/Splunk v11 lexical comparison found zero cross-source
near candidates but retains broader unadjudicated SimHash findings. V11 is an
isolated research profile and is not approved for training.

### Splunk Security Content v12 isolated pilot

V12 applies 61 accumulated source-rule holds, including five high-confidence
ATT&CK mapping conflicts found in the v11 independent AI review. The pinned
source audit begins with 2,229 candidates and retains 1,452 after holds. The
pipeline rejects 33 records (22 duplicate, five benchmark-ID, four cross-split
CVE and two quality) and accepts 1,419: 1,275 train, 65 validation and 79 test.
Train text contains 812,213 pinned Qwen tokens. Its audit reports zero exact
duplicates, no cross-split leakage or group-split violations, and 154
unadjudicated threshold-3 SimHash candidates. Independent AI review found seven more mapping conflicts, held in the v13
configuration. SPL was not executed, mapping claims remain unverified beyond applied
holds, and human review remains zero. V12 is not approved for training.

### Splunk Security Content v7 isolated pilot

V7 contains 1,455 automatically screened records (1,307 train, 68 validation,
80 test). The source audit selected 1,513 production rules; 25 rules held by
five hash-bound AI reports leave 1,488 pipeline inputs. The pipeline rejected
33 records: five evaluation-CVE overlaps, four cross-split CVE overlaps, 22
configured near-duplicates, one PII candidate, and one prompt-injection-like
source string. The 25 source-level holds are not pipeline rejections.

V7 is pinned to the same Splunk Security Content revision and Apache-2.0
license described below. Its 40-record independent AI review is complete.
The v6 review identified three additional questionable ATT&CK mappings, and
the v7 configuration applies hash-bound holds to those rule IDs. The full v7
collection has 329 distinct upstream ATT&CK IDs, 1,441 tagged records, and
1,202 endpoint-domain records. Remaining tags are not exhaustively verified;
all records share the `detection-engineering` task and difficulty is
unclassified.

V7 has zero exact duplicates and zero configured one-bit split findings. A
broader screen reports 80 unique cross-split SimHash candidates at two or three
bits and 160 broad near records; MinHash reports six corpus candidates and no
cross-split candidate. None is adjudicated. Six available evaluation indexes
with 277,950 13-grams produced zero lexical matches. Semantic and
historical-master overlap remain unresolved.

The train split contains 833,243 pinned Qwen tokens (p50 634, p90 791, p95
907, p99 1,141, max 1,696); 30 of 1,307 train records exceed 1,024 tokens.
Counts exclude chat-template overhead and packing. The manifest still records
zero human-reviewed records against a 200-record requirement.

No SPL query was executed; macros remain unexpanded and syntax is not
validated. V7 is not approved for training or deployment. See the [v7 source
audit](docs/reports/splunk-security-content-source-audit-v7.json), [overlap
report](docs/reports/splunk-detection-engineering-overlap-v7.json), [train
token report](docs/reports/splunk-detection-engineering-v7-train-token-measurement.json),
versioned manifest, and [v6 independent AI review](docs/reviews/splunk-detection-engineering-v6-independent-ai-review.md).

### Splunk Security Content v6 reviewed snapshot

The isolated `splunk-detection-engineering-v6` collection contains 1,458
automatically screened records (1,308 train, 69 validation, 81 test). The
source audit selected 1,513 production rules; 22 source rules held by four
hash-bound AI reports leave 1,491 pipeline inputs. The pipeline rejected 33
records: five evaluation-CVE overlaps, four cross-split CVE overlaps, 22
configured near-duplicates, one PII candidate and one prompt-injection-like
source string. Source-level holds are separate from pipeline rejections.

The source is pinned to Splunk Security Content commit
`689e177da0c31da9154b51d3dbdd2af40462a03c`; its root Apache-2.0 license is
retained verbatim at
[`data/licenses/splunk-security-content-689e177-LICENSE`](data/licenses/splunk-security-content-689e177-LICENSE).
V6 marks ATT&CK tags as unverified upstream metadata, qualifies upstream “no
false positives” statements, and parses macro metadata as single-line,
single-backtick tokens. Macro definitions remain unexpanded.

A count-only source audit found single-codepoint NFKC changes in five
production source rules, four of which remain eligible after review holds.
The v6 normalizer represents such changed characters as reversible ASCII
Unicode escapes before the general NFKC cleaning step. For the
superscript-obfuscation example `/ᵖᵃckᵃge`, the card shows
`/\u1d56\u1d43ck\u1d43ge` and records code points U+1D43 and U+1D56 in metadata.
The source-wide counter measured U+00B5 nine times, U+2011 three times, U+1D43
twice, and U+1D56 once across the selected fields. These counts do not include
multi-codepoint composition changes.

The full v6 collection contains 330 distinct upstream ATT&CK IDs; 1,444
records carry at least one tag. Twenty-two rules with questionable mappings
are held pending further review. The remaining tags have not been exhaustively
verified. V6 is endpoint-heavy (1,205 endpoint-domain records); all accepted
records belong to the `detection-engineering` task family and difficulty
remains unclassified.

V6 has zero exact duplicates and zero configured one-bit cross-split findings.
A broader shadow screen found 80 unique cross-split SimHash candidate pairs at
two or three bits, with 160 broad SimHash near records across the corpus.
MinHash reported six same-corpus candidates and no cross-split candidates;
none was adjudicated. Six available evaluation indexes covering 277,950
13-grams produced zero lexical matches. Semantic and historical-master overlap
remain unresolved.

The train split contains 834,167 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 634, p90 792, p95
907, p99 1,141, max 1,696); 30 of 1,308 train records exceed 1,024 tokens.
These counts exclude chat-template overhead and packing. The manifest has 12
unsupported-absolute-claim warnings and zero human-reviewed records against a
200-record requirement.

The v6 independent AI review is complete and found three additional mapping
concerns that remain accepted in this historical snapshot: root certificate
installation tagged T1587.003, `cldapi.dll` loading tagged T1543.003, and
NirSoft utility execution tagged T1588.002. V7 holds these records. See the
[hash-bound v6 AI review](docs/reviews/splunk-detection-engineering-v6-independent-ai-review.md).
SPL was not executed, macros remain unexpanded, syntax is not validated, and
this pilot is not approved for training or deployment.

### Splunk Security Content v5 reviewed snapshot

V5 is a frozen intermediate. Its independent AI review found one NFKC source
fidelity loss and seven additional sampled mapping concerns; v6 escapes the
affected code points and holds all seven rules. See the
[v5 AI review](docs/reviews/splunk-detection-engineering-v5-independent-ai-review.md).

The isolated `splunk-detection-engineering-v5` collection contains 1,465
automatically screened records (1,315 train, 69 validation, 81 test). The
source audit selected 1,513 production rules; 15 rules held by three
hash-bound independent AI reviews leave 1,498 pipeline inputs. The pipeline
rejected 33 records: five evaluation-CVE overlaps, four cross-split CVE
overlaps, 22 configured near-duplicates, one PII candidate and one
prompt-injection-like source string. Source-level review holds are separate
from those pipeline rejections.

The source is pinned to Splunk Security Content commit
`689e177da0c31da9154b51d3dbdd2af40462a03c`; its root Apache-2.0 license is
retained verbatim at
[`data/licenses/splunk-security-content-689e177-LICENSE`](data/licenses/splunk-security-content-689e177-LICENSE).
V5 marks ATT&CK tags as unverified upstream metadata, and its v2 card wording
qualifies upstream “no false positives” statements. The macro parser now
records only single-line, single-backtick tokens; the v4 AI review verified its
output on all 40 sampled records. Macro definitions remain unexpanded.

The full v5 collection contains 331 distinct upstream ATT&CK IDs, with 1,451
records carrying at least one tag. Fifteen source rules with questionable
mapping evidence are held pending further review. The remaining tags have not
been fully reviewed. V5 is endpoint-heavy (1,210 endpoint-domain records), all
accepted records belong to the `detection-engineering` task family, and
difficulty remains unclassified.

V5 has zero exact duplicates and zero configured one-bit cross-split findings.
A broader shadow screen found 80 unique cross-split SimHash candidate pairs at
two or three bits; MinHash reported six same-corpus candidates and no
cross-split candidates. Neither candidate set was adjudicated. Six available
evaluation indexes covering 277,950 13-grams produced zero lexical matches;
semantic and historical-master overlap remain unresolved.

The train split contains 838,108 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 634, p90 791, p95
907, p99 1,141, max 1,696); 30 of 1,315 train records exceed 1,024 tokens.
These counts exclude chat-template overhead and packing. The full manifest
records 12 unsupported-absolute-claim warnings; this automated warning screen
does not assess every claim.

The independent AI review of the v5 40-record sample is complete; its report is
linked above. The manifest has zero human-reviewed records against a
200-record requirement.
SPL was not executed, macros remain unexpanded, syntax is not validated, and
this pilot is not approved for training or deployment. See the v5 source
audit, overlap report, train-token report, and versioned manifest in
`docs/reports/` and `data/manifests/splunk-detection-engineering-v5/`.

### Splunk Security Content v3 reviewed snapshot

V3 is a frozen intermediate (1,471 records). Its independent review found a
fenced-Markdown macro metadata defect and six additional ATT&CK mapping
concerns. V4 fixes the macro parsing; v5 holds all six affected rules. See the
[v3 review](docs/reviews/splunk-detection-engineering-v3-independent-ai-review.md)
and [v4 follow-up](docs/reviews/splunk-detection-engineering-v4-independent-ai-review.md).

The isolated `splunk-detection-engineering-v3` collection contains 1,471
automatically screened records (1,320 train, 70 validation, 81 test). The
source audit selected 1,513 production rules; nine rules identified by two
independent AI sample reviews are held before normalization, leaving 1,504
pipeline inputs. The pipeline rejected 33 records: five evaluation-CVE
overlaps, four cross-split CVE overlaps, 22 configured near-duplicates, one
PII candidate and one prompt-injection-like source string. The nine holds are
hash-bound to the v1 and v2 AI review reports and recorded in the source audit;
they are not included in the pipeline quarantine file.

The source is pinned to Splunk Security Content commit
`689e177da0c31da9154b51d3dbdd2af40462a03c`; the root Apache-2.0 license is
retained verbatim at
[`data/licenses/splunk-security-content-689e177-LICENSE`](data/licenses/splunk-security-content-689e177-LICENSE).
V3 retains the v2 card wording: ATT&CK tags are identified as unverified
upstream metadata, and source “no false positives” statements are qualified.
The full collection still contains 332 distinct upstream ATT&CK IDs; 1,457
records carry one or more tags. Those mappings have not been fully reviewed.

V3 has zero exact duplicates and zero configured one-bit cross-split findings.
A broader shadow screen found 80 unique cross-split SimHash candidate pairs
at two or three bits. MinHash reported six same-corpus candidates and no
cross-split candidates; neither set was adjudicated. Six available evaluation
indexes covering 277,950 13-grams produced zero lexical matches. Semantic and
historical-master overlap remain unresolved.

The train split contains 841,352 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 634, p90 791, p95
907, p99 1,141, max 1,696); 30 of 1,320 train records exceed 1,024 tokens.
These counts exclude chat-template overhead and packing. The collection is
endpoint-heavy (1,215 records carry the `endpoint` domain tag), all accepted
records share the `detection-engineering` task family, and difficulty remains
unclassified.

The v3 40-record independent AI sample review completed and found a macro
metadata defect plus six mapping concerns. V4 corrected the parser and its
follow-up review confirmed the fix across all sampled records; v5 holds the six
source rules. The manifest records zero human-reviewed examples and requires
200; AI reviews are not human review. SPL was not executed, macros remain
unexpanded, and syntax is not validated. V3 is not approved for training or
deployment.
See the v3 source audit, overlap report, train-token report, and versioned
manifest in `docs/reports/` and
`data/manifests/splunk-detection-engineering-v3/`.

### Splunk Security Content v2 reviewed snapshot

V2 is preserved as a historical intermediate; the v3 pilot above supersedes it.

The isolated `splunk-detection-engineering-v2` collection contains 1,476
automatically screened records (1,324 train, 71 validation, 81 test). The
deterministic source audit selected 1,513 production rules; four records with
ATT&CK mappings flagged by the v1 independent AI review were held before
normalization, leaving 1,509 pipeline inputs. The pipeline rejected 33 records:
five evaluation-CVE overlaps, four cross-split CVE overlaps, 22 configured
near-duplicates, one PII candidate and one prompt-injection-like source string.
The four review holds are documented in `data/sources.yaml` and the v2 source
audit; they are not included in the pipeline quarantine file. This is a
vendor-specific detection collection, not a balanced defensive-operations
corpus or part of the master training view.

The source is pinned to Splunk Security Content commit
`689e177da0c31da9154b51d3dbdd2af40462a03c`. V2 labels ATT&CK tags as upstream
metadata that has not been independently verified and qualifies upstream
“no false positives” statements as time-bound source claims. The final splits
contain zero exact duplicates and zero configured one-bit cross-split findings.
A broader shadow screen found 80 unique cross-split SimHash candidate pairs at
two or three bits; six MinHash candidates were reported within the corpus, with
no cross-split candidates. These candidates were not adjudicated. Six available
evaluation indexes covering 277,950 13-grams produced zero lexical matches;
semantic contamination remains unresolved.

The v2 train split contains 843,795 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 634, p90 791, p95
907, p99 1,141, max 1,696); 30 of 1,324 train records exceed 1,024 tokens.
These counts exclude chat-template overhead and packing. The full collection
has 332 distinct upstream ATT&CK IDs; those mappings are not independently
verified. It is endpoint-heavy (1,220 records carry the `endpoint` domain tag)
and all accepted records belong to the `detection-engineering` task family.

The root license is Apache-2.0 and is retained verbatim at
[`data/licenses/splunk-security-content-689e177-LICENSE`](data/licenses/splunk-security-content-689e177-LICENSE).
The archive has no NOTICE file. V2 is bound to the source audit, overlap and
token reports, and manifest in `docs/reports/` and
`data/manifests/splunk-detection-engineering-v2/`. An independent AI review
covered a hash-bound 40-record sample; no human review has occurred. See the
[v2 AI review](docs/reviews/splunk-detection-engineering-v2-independent-ai-review.md).
The manifest's 200-record human-review requirement remains unfulfilled, SPL is
not executed, macros remain unexpanded, syntax is not validated, and this pilot
is not approved for training.

### Splunk Security Content v1 pre-review snapshot

This first build is retained as historical evidence. V2 and v3 incorporate
successive review corrections; v3 above is the current isolated pilot. V1
remains reproducible using its original configuration and report set.

The isolated `splunk-detection-engineering-v1` collection contains 1,476
automatically screened source-derived cards (1,325 train, 73 validation, 78
test) from production rules only. It covers four rule types, six source security
domains, and 328 distinct ATT&CK technique IDs; 1,462 records carry at least
one ATT&CK mapping. The accepted corpus is endpoint-heavy (1,218 records have
the `endpoint` security-domain label). It is a vendor-specific detection
collection, not a balanced defensive-operations corpus or part of the master
training view.

The source is pinned to Splunk Security Content commit
`689e177da0c31da9154b51d3dbdd2af40462a03c`; the 15,331,728-byte archive SHA-256
is `c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e`. The
archive audit parsed 2,229 detection YAML files with no parse errors: 2,114
production, 99 experimental and 16 deprecated. Deterministic screens selected
1,513 production rules. The 601 remaining production rules were excluded by
overlapping network-literal, long-query, privacy, secret and schema checks; the
top-level audit records overlapping reason counts and screen limitations.

The build quarantined 37 records: five evaluation CVE-ID overlaps, four
cross-split CVE-ID overlaps, 26 SimHash near-duplicates at the configured
one-bit threshold, one PII finding and one prompt-injection-like source string.
The final splits contain zero exact duplicates, zero configured one-bit
cross-split findings and zero secret redactions. A separate broader shadow
check found 104 unique cross-split SimHash candidate pairs at distances two or
three; these are not adjudicated duplicates. MinHash found one same-split
candidate pair at 0.8 five-word-shingle similarity and no cross-split pair. Six
available evaluation indexes covering 277,950 13-grams had zero lexical
matches. These checks do not establish semantic independence.

The train split contains 782,634 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 587, p90 744, p95 859,
p99 1,095, max 1,650); 23 of 1,325 train records exceed the standard 1,024-token
limit. Counts exclude chat-template overhead and packing. Queries were never
executed, backtick macros remain unexpanded, and SPL syntax was not validated.

The pinned root license is Apache-2.0 and is retained verbatim at
[`data/licenses/splunk-security-content-689e177-LICENSE`](data/licenses/splunk-security-content-689e177-LICENSE),
SHA-256 `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`;
the snapshot has no NOTICE file. Attribution is required. The v1 review found
four unsupported ATT&CK mappings. The v2 review confirmed the wording fixes
and flagged five additional source rules across four mapping concerns; all
nine rules are held from v3 pending further review. See the
[v1 AI review](docs/reviews/splunk-detection-engineering-v1-independent-ai-review.md)
and [v2 AI review](docs/reviews/splunk-detection-engineering-v2-independent-ai-review.md).
V1 had no human review and is not approved for training. See the [source audit](docs/reports/splunk-security-content-source-audit.json),
[overlap report](docs/reports/splunk-detection-engineering-overlap-v1.json),
[train token report](docs/reports/splunk-detection-engineering-v1-train-token-measurement.json),
and versioned manifest in `data/manifests/splunk-detection-engineering-v1/`.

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
