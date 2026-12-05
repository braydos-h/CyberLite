# NIST SP 800-61 Rev. 3 Incident Response Pilot — Rebuild Review

**Review type:** Independent AI technical and data-quality review. This is not human review, legal approval, or production-training approval.
**Review date:** 2026-12-05
**Dataset version:** `cyberlite-data-2.0.0-43949eb68d4a`
**Disposition:** The ten line-wrap defects identified in the previous AI review are resolved. The current build matches the parser's 134 extracted source rows with no additional extraction discrepancy found in this review. Human, legal, scale, and evaluation limitations remain.

This report applies only to the corrected build and the hashes below. The earlier review at `nist-incident-response-v1-independent-ai-review.md` remains unchanged and bound to the previous split hashes.

## Evidence binding

| Artifact | SHA-256 |
| --- | --- |
| Pinned NIST PDF | `e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d` |
| Train split | `cd04be059faee65cbe785f17e9959d153fe1288224506291a997026a5d9f2a87` |
| Validation split | `33c671bcdf7cf5126ed0da49adeb76d38328449ce70f6a61ac82c1dd7100e930` |
| Test split | `ea15e37f8182024191caa41fdd7caf61a4804ace419783b86dd96a63dec4b713` |
| Processed dataset manifest | `665f671b65aa35dab4853bfceb0889e114503676603640bc06f443f6d84539f9` |
| Build manifest | `a98ec201f79a19850dec331e8db692cec864096756706e9c9fba5d5a491a7c17` |
| Quality report | `8569b4bd89f09988e06e42f4682a986c4e16628cd1d6cc0df3b2e85f07f86086` |
| Contamination report | `97505d38beb2c79a7a9a7d11d89dd53d0119829bee0e862302a0006d2da06e3a` |
| License report | `9e29253c68df8e68eed176e213df8454cff6ff653290d9be9ac65b553ba90fda` |
| SimHash shadow report | `e3242f1cdbeecb0d3e10e1a4f120cbf6dd0be61e3f7fca08b01804ca75ef19d0` |
| Effective canonical config hash (manifest) | `1a893ed22ebeb603251ce4c8a3d2eba2d1c81cf82021bdb4ba344dfef5d809e6` |
| Source-registry hash (manifest) | `70695d561e5e466a39700c2477887dd48ff212ab328172a0f4cdf76e9a859acd` |

The current configuration loads to the canonical hash recorded in the manifest. The registry hash also matches. The source pin is 1,040,566 bytes, version `SP 800-61 Rev. 3 (2025-04-03)`, extracted with Poppler `pdftotext` 25.03.0.

**Rebinding note:** After this review was first written, the source-neutral Public-Domain license summary was corrected to defer source-specific attribution and territorial/model terms to the source notes. This changed the processed/build manifest and license-report hashes only. The source PDF, split hashes, effective config hash, contamination report hash, and dataset version remain unchanged. The initial-build review remains bound to its original hashes and is preserved.

## Review method and results

- Loaded all split files: 116 train, 6 validation, and 12 test records; 134 records total, 134 unique IDs.
- Confirmed the dataset contains 91 Table 2 preparation/lessons-learned rows and 43 Table 3 incident-response rows.
- Extracted the pinned PDF with `pdftotext -layout -enc UTF-8`, parsed both tables, and cross-walked every `(table, CSF element ID)` to the output. There are no missing or extra keys. Reconstructed prompts and responses match all 134 records exactly.
- Checked the former wrap examples and scanned all records for letter/digit-hyphen-space-letter/digit patterns. The scan found zero such defects. Examples now read `incident response-related`, `self-assessments`, `denial-of-service`, `first-come`, `time-critical`, `notification-related`, `cloud-based`, `post-incident`, `data-in-transit`, and `[SP800-218]`.
- Inspected the changed parser rule and representative rows in both tables. It joins a trailing hyphen to a lowercase or numeric continuation; the corrected compounds and reference match the source PDF line wraps. No new extraction or technical-factual issue was identified in the 134-row comparison and spot review.
- Confirmed all records use `difficulty: unclassified` with method `not-calibrated-source-reference-card-v1`; this avoids presenting a uniform, unvalidated intermediate rating as calibrated difficulty.

The normalizer and the source-table parser are shared, so the exhaustive cross-walk proves deterministic completeness against extracted table rows, not the independent correctness of a second OCR/parser. The manual spot review and wrap scan address the earlier known defect but do not replace human source review.

## Corrected build statistics

The manifest reports **134 accepted, 0 rejected, 0 exact duplicates, 0 removed SimHash near duplicates, and 0 quarantined records**. It reports no secret redactions and no quality warnings.

The build manifest records measured token lengths using `Qwen/Qwen3.5-0.8B` tokenizer revision `2fc06364715b967f1860aea9cf38778875588b17` (not the character-count estimate used by the first build):

| Statistic | Tokens |
| --- | ---: |
| Minimum | 83 |
| p50 | 116 |
| p90 | 219 |
| p95 | 264 |
| p99 | 313 |
| Maximum | 328 |
| Mean | 136.87 |
| Above 512-token limit | 0 / 134 |
| Above configured 1,024-token limit | 0 / 134 |

These are manifest-recorded tokenizer measurements over canonical record text; they do not include chat-template overhead, packing effects, or prove training readiness. I could not independently rerun the pinned-tokenizer measurement during this review because the tokenizer snapshot was not available in the local cache. The current manifest does mark the tokenizer measurement as non-estimated and records its immutable revision.

The 13-gram contamination report records zero matches against six local evaluation indexes (277,950 indexed n-grams). This is a lexical result only; semantic or paraphrased overlap is not excluded.

## SimHash review

The committed shadow audit compares all 8,911 full-record pairs with CyberLite's 64-bit normalized-word SimHash. It reports no exact duplicate pairs, zero non-exact pairs within one bit, one pair within two bits, and two within three bits:

| CSF elements | Hamming distance | Response word Jaccard | Assessment |
| --- | ---: | ---: | --- |
| `PR.AA-01` / `PR.PS-05` | 2 | 0.5581 | Distinct: identity/credential management versus preventing unauthorized software execution. |
| `PR.DS` / `PR.PS` | 3 | 0.6852 | Distinct: data management versus platform lifecycle management. |

A separate response-only scan found `PR.DS-10` and `PR.DS-02` at distance 2 (word-set Jaccard 0.886). They concern data-in-use and data-in-transit, respectively. These are distinct CSF elements and should remain separate; the configured one-bit threshold appropriately does not remove them.

## Remaining limitations

- The dataset is a 134-record source-reference-card pilot, all in one `incident-response-guidance` task family. It covers only the two CSF profile tables, not the rest of NIST SP 800-61 Rev. 3 or scenario-based incident-response reasoning. The 6-record validation and 12-record test splits are pipeline checks, not adequate independent evaluations.
- `human_reviewed` remains false and `review_status` remains `automated-screened`. This AI report does not satisfy any human-review requirement.
- The corrected license summary is source-neutral: it directs readers to source-specific attribution and endorsement terms and does not imply rights in every jurisdiction or model clearance. The NIST source note says SP 800 publications are not subject to U.S. copyright and requests attribution, and leaves non-U.S. rights and model-derivative questions unresolved. This report is not legal advice or clearance.
- The token statistics are exact-tokenizer measurements recorded in the manifest, but were not independently rerun in this review session because the pinned tokenizer snapshot was unavailable locally.

The corrected build resolves the specific extraction defect and no additional issue was detected within the review scope. It remains a specialized data pilot, not a production-ready or independently human-approved training corpus.
