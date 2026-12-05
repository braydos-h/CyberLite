# NIST SP 800-61 Rev. 3 Incident Response Pilot — Independent AI Review

**Review type:** Independent AI technical and data-quality review. This is not a human review, legal opinion, or approval for production training.
**Review date:** 2026-12-05
**Dataset:** `nist-incident-response-v1`, manifest version `cyberlite-data-2.0.0-e4131e6831db`
**Disposition:** Correct the identified extraction formatting defects and rebuild before treating this version as review-ready. No critical semantic error was found in the source-to-record comparison, but manual human review remains outstanding.

## Scope and evidence binding

The review covers all 134 records in the train, validation, and test JSONL files. Source scope is limited to the two CSF 2.0 Community Profile tables in the pinned NIST SP 800-61 Rev. 3 PDF. It does not review the rest of the publication, linked references, figures, legal rights outside the United States, or downstream model behavior.

| Artifact | SHA-256 |
| --- | --- |
| NIST PDF `data/raw/nist_800_61r3/NIST.SP.800-61r3.pdf` | `e5593d6bb85daecec7e8d9549400c7b3473bcc3f06e469c82218073afa7fba2d` |
| `train.jsonl` | `730b43140af28884a67f6c3bc2e3684dc75d101d6d50fbbbb5119365adb7d50b` |
| `validation.jsonl` | `9e01620976e6fad4d3dbbdac190519f4674e2f7c49c3573d5790159201923fc3` |
| `test.jsonl` | `4590eceb83798b45412b046ab8a7dc25bc32da17db03564eceb99d19b4f0ec7b` |
| Processed dataset manifest | `bd28b8aca879955d14b6ed38092b8c7979a20c3ff50984e61c24883226be905d` |
| Build manifest | `dfd65646d6d26365aa31f241cfbf579271175d7f239d00c019b31c3dd83194d3` |
| Quality report | `ed3d122bb6bb100af6402d82dfad3c121f514959133b0a043974a05be8aaad30` |
| Contamination report | `398f2568fdd9006d181f8b69b38b04b88ec67b6b8a03b80416fc1472649505eb` |
| License report | `a008f1cc5027740ad8b1a87f3ddc4a6fd5aac027de1aaea05a6e4e9629bd0941` |

The input PDF checksum matches the configured pin. The manifest records Poppler `pdftotext` 25.03.0. The records report the same PDF checksum and extractor version.

## Methods

1. Loaded all three split files and checked record IDs, source/table/CSF-element keys, split counts, and metadata.
2. Extracted the pinned PDF with `pdftotext -layout -enc UTF-8` 25.03.0 and cross-walked the records against the two parsed tables. Reconstructed the adapter's expected prompt and response for each key and compared them byte-for-byte with each record.
3. Manually inspected source text and records for representative rows across both tables and the line-wrap anomalies reported below.
4. Computed pairwise 64-bit word SimHash over `prompt + response` for all 8,911 record pairs, using CyberLite's `simhash64` implementation. Also inspected response-only matches and exact response repetitions.
5. Inspected the committed quality, contamination, and license reports. No external evaluation content was used as a review seed.

The table parser is shared with the normalizer, so the exhaustive byte-for-byte comparison verifies completeness and deterministic transformation but is not an independent OCR/parser implementation. The manual comparison helps identify errors that a same-parser comparison cannot expose.

## Results

- **134 records:** 91 Table 2 preparation/lessons-learned elements and 43 Table 3 incident-response elements. Every parsed source key has one record; there are no missing or extra keys, duplicate keys, or duplicate IDs.
- **Source-field comparison:** All 134 prompts and responses matched the adapter's reconstructed output exactly. No unsupported technical statement was added by the adapter. Representative recommendations and priorities in both tables were consistent with the source.
- **Build screening:** The manifest reports 134 accepted, 0 rejected, 0 exact duplicates, 0 SimHash removals at the configured 1-bit threshold, and 0 secret redactions. The quarantine file is empty.
- **Contamination:** The recorded 13-gram screen reports zero matches against its six local evaluation indexes (277,950 indexed n-grams). This is a lexical check, not evidence that conceptual or paraphrased overlap is absent.
- **Tokenization:** The manifest's lengths are estimates from `heuristic(chars/4)`, not measured Qwen3.5-0.8B tokenizer counts. It reports p50 118, p95 330, and max 449 estimated tokens. Qwen compatibility and actual training sequence lengths remain unverified.

## Findings

### F1 — PDF line-wrap hyphens are emitted with an intervening space

**Severity:** Moderate data-quality defect; correct before freezing this version.

The fixed-column continuation logic inserts a space after line breaks without recognizing a word or reference split at a trailing hyphen. I found 10 affected records. Examples include:

- `GV.RR-02`: `incident response- related responsibilities`
- `ID.IM-01`: `self- assessments`
- `ID.IM-04`: `denial-of- service`
- `RS.MA`: `first- come`
- `RS.MA-03`: `time- critical`
- `RS.CO-02`: `notification- related`
- `RS.MI`: `cloud- based`
- `RC.RP-04`: `post- incident`
- `PR.DS-02`: `data-in- transit`
- `PR.PS-06`: `[SP800- 218]`

These arise from line breaks within compounds or a source citation, and are layout artifacts rather than intended spaces. The guidance is still understandable, but terms and the cited reference are malformed and can impair search and tokenization.

**Action:** Preserve line boundaries in the parser and join only a trailing hyphen followed by a lowercase or numeric continuation where the source layout establishes a wrap. Add fixture/regression assertions for the affected compounds and `[SP800-218]`, then rebuild the dataset and regenerate all hashes/reports. Avoid a broad replacement that could alter intentional hyphenated phrases.

### F2 — Uniform difficulty label is not calibrated

**Severity:** Metadata limitation.

All 134 records are marked `intermediate`, assigned by the adapter. These are primarily source lookup cards with varied amounts of copied guidance, not independently calibrated difficulty levels. The current metadata should not be used to claim foundational-to-expert coverage or to construct a validated curriculum.

**Action:** Either label these records as uncalibrated/source-derived or define and validate a difficulty rubric before assigning levels. Keep the method explicit and do not infer difficulty from response length alone.

### F3 — Near-duplicate signals are distinct CSF elements, not duplicates

At the configured 1-bit threshold, no pair is flagged. At a 3-bit shadow threshold, two full-record pairs are candidates:

| CSF elements | Hamming distance | Unique-token Jaccard | Review |
| --- | ---: | ---: | --- |
| `PR.AA-01` / `PR.PS-05` | 2 | 0.627 | Distinct: identity/credential management versus preventing unauthorized software execution. |
| `PR.DS` / `PR.PS` | 3 | 0.721 | Distinct: data management versus platform lifecycle management. |

There is also one response-only candidate at distance 2: `PR.DS-10` versus `PR.DS-02` (unique-token Jaccard 0.886). They describe protection of data-in-use and data-in-transit, respectively. These are separate CSF requirements; do not delete them solely on this lexical similarity signal. The selected 1-bit threshold preserves all three distinctions. Exact response duplicates were not found.

### F4 — This is a narrow, small source pilot, not a broad IR corpus

All 134 records use one direct-question task family. The source adapter extracts only the two CSF profile tables, not the report's wider incident response, forensic, or implementation material. Its 116/6/12 train/validation/test split is suitable for pipeline validation, not meaningful model training or independent evaluation.

**Action:** Describe the scope accurately in dataset documentation and supplement with separately licensed, reviewed sources and authored scenario, troubleshooting, log-triage, and multi-turn records before treating incident response coverage as broad.

### F5 — Legal and human-review questions remain open

Every record correctly indicates `human_reviewed: false` and `review_status: automated-screened`. This AI review does not change those fields. The source registry and license report describe NIST SP 800 publications as U.S. public-domain material and retain attribution, while explicitly leaving non-U.S. rights and trained-model questions unresolved. This review does not provide legal clearance.

**Action:** Preserve the citation and NIST attribution; keep the non-U.S. and model-derivative caveats visible. Record actual human review separately if it occurs.

## Limitations and disposition

This review is an AI-generated technical assessment. It is not human review and does not satisfy the repository's human-review milestone. Exact extraction matching cannot detect a source-parser bug shared by the normalizer and reviewer. The review did not independently validate legal conclusions, inspect the complete publication, or measure model performance.

The dataset is source-grounded and complete for the two parsed tables, but the 10 line-wrap defects should be fixed and the artifact rebuilt before treating this version as technically reviewed. The data's training readiness remains blocked by the narrow 134-record scale, outstanding human review and legal questions, and missing exact Qwen tokenizer counts.
