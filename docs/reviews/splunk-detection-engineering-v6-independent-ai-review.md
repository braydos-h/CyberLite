# Splunk Detection Engineering v6 — Independent AI Review

**Review date:** 2026-12-05  
**Review type:** Independent AI review of provenance, sample normalization, source mappings, and dataset checks. This is not a human review, legal opinion, or training approval.  
**Disposition:** The v6 build applies all 22 earlier hash-bound holds, corrects the superscript-text loss, and retains the v4 macro parser correction. The 40-record spot check identifies three additional ATT&CK mapping concerns that are still present in accepted v6. Do not use v6 as a high-confidence ATT&CK-supervised target without resolving those mappings and completing the required independent human review.

## Evidence binding

| Artifact | SHA-256 |
|---|---|
| v6 40-record review sample | 1b4c062a4fad2e32ced1ee754ceb0b31f521b7361c06f5e227b2f18061b06530 |
| v6 registered manifest | fe489922b15820b39a98dee0d7a638219feb0ab9c92d2b5b52420d4b00df300a |
| v6 source audit | 1c10ebca7b5fb716b1383121b86c35cdb30928fc1a80ff2aa55e28fc90887577 |
| v6 config | ea40f2d7e69e5b7e41ab200d346563fc8e3f1b82a52850862cc17f499ecf327d |
| Pinned Splunk Security Content archive | c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e |

The archive is revision 689e177da0c31da9154b51d3dbdd2af40462a03c. The reported hashes were independently checked against the files in this snapshot.

## Review checks

- The sample has 40 unique records: 36 train, 3 test, and 1 validation. Each row matches its declared split record apart from the pending review form. All 40 pinned source YAML files exist in the archive; source rule ID, name, type, ATT&CK tags, source revision, and archive checksum match. The source-derived description, search, implementation guidance, and false-positive text match the normalized source text.
- All sample review forms are pending, human_reviewed is false, and the records are marked automated-screened. The manifest records 0 completed reviews against its 200-record human-review target.
- The 22 configured hold IDs from v1, v2, v3, and v5 reports are all absent from accepted v6 splits. This includes the six v4 mapping concern records and the seven v5 mapping concern records. The three new concerns below are separate and are still accepted in v6.
- The current macro parser metadata matched the pinned source search for all 40 sampled rows. The earlier High Frequency Copy of Files in Network Share rule is held and absent from accepted v6. Applying the parser to its archived search text returns only high_frequency_copy_of_files_in_network_share_filter and wineventlog_security; the Markdown fenced explanatory blocks are not classified as macro references. This confirms the earlier F1 fix on the focused rule and the v6 sample, not every possible search format.
- No SPL was executed and no macro was expanded. Source search text was inspected statically only. Every card still says SPL syntax is unverified and labels ATT&CK tags as upstream and not independently verified.

## NFKC source-text preservation

The v5 review found that compatibility normalization changed the superscript command-line example in Windows Command Line Obfuscation Via Superscript Characters from "/ᵖᵃckᵃge" to "/package", changing the behavior the source describes.

In v6, accepted train record splunk_security_content-a6b0fd5fd1908789 preserves it as the literal ASCII sequence "/\u1d56\u1d43ck\u1d43ge". The response explicitly says that NFKC-changing characters are represented as literal ASCII Unicode escape sequences. Metadata records nfkc_escape_method: unicode_escape_before_nfkc_v1 and description code points U+1D43 and U+1D56. Replacing the escape sequences with those code points recovers the exact source example. The pinned YAML member SHA-256 is 5544fe55d7731a1ea0293c196753a06baa9faf93925c32e4adb861971a3555e8.

I independently reproduced the source audit’s count-only NFKC totals from the pinned archive: five production records had NFKC-changing code points across the selected fields; four passed deterministic eligibility screens, and four remained after review holds. The audit reports field counts of description 2, how-to-implement 1, and search 3; code point occurrences U+00B5 9, U+1D43 2, U+1D56 1, and U+2011 3. It exports no changed text or per-record identities, and explicitly does not account for multi-codepoint composition. The count-only report is a useful inventory but cannot by itself verify source fidelity for every affected field.

## New ATT&CK mapping concerns

These are spot-check concerns, not a corpus-wide mapping adjudication. The linked MITRE definitions were checked as a reference; ATT&CK release provenance is not pinned in this source snapshot. These three records are in the sample and accepted v6 corpus, and none is in the 22 configured v6 holds.

| Rule | Observed source behavior and concern |
|---|---|
| e9926391-ec0c-4bad-8a95-e450dbf6aae4 — Windows Certutil Root Certificate Addition, detections/endpoint/windows_certutil_root_certificate_addition.yml | The source description and search detect certutil.exe using -addstore for the Root store and loading from temporary or user-writable paths. The tag is T1587.003, Develop Capabilities: Digital Certificates, which concerns creating certificates. The observed action is installation into a victim trust store; T1553.004, Install Root Certificate, appears more direct. Keep the upstream tag unverified pending a source-level correction or justification. Pinned YAML member SHA-256: 4a99f6707a9dba442ababa695786abfe38f4b22836a506ea901a08a979a2c883. [T1587.003](https://attack.mitre.org/techniques/T1587/003/) · [T1553.004](https://attack.mitre.org/techniques/T1553/004/) |
| 77b85062-274e-43a5-9dab-c25862b85291 — Windows Cloud Files Filter Loaded by Uncommon Process, detections/endpoint/windows_cloud_files_filter_loaded_by_uncommon_process.yml | The source search detects Sysmon Event ID 7 loading cldapi.dll by a process outside an allowlist. It does not observe Windows service creation or modification, which is the behavior for T1543.003. The source description mentions exploitation of the Cloud Files API, but the sampled condition does not establish service persistence. Hold or justify the tag before using it as a supervised label. Pinned YAML member SHA-256: 8a5a553fdfe04d44dd23d0ca2d476ca4716b59dd732ebbdad6d1c3d9b6a20e42. [T1543.003](https://attack.mitre.org/techniques/T1543/003/) |
| 5b2f4596-7d4c-11ec-88a7-acde48001122 — Windows NirSoft Utilities, detections/endpoint/windows_nirsoft_utilities.yml | The description and search identify execution of names found in a NirSoft utility lookup. The tag T1588.002 is Obtain Capabilities: Tool; process execution does not show that the tool was acquired. Treat the mapping as unsupported by this rule’s observed condition unless the publisher provides further evidence. Pinned YAML member SHA-256: afb7d412a85fd2a84bc9bc2f755e42bd381218703813a89b5cedab5de2f96ecc. [T1588.002](https://attack.mitre.org/techniques/T1588/002/) |

These findings were identified during the v6 review; they are not applied v6 holds. A new dataset version should record them as source-specific holds or carry documented source evidence that justifies the mappings.

## Dataset, provenance, and screening results

The v6 manifest reports 1,491 pipeline inputs and 1,458 accepted records: 1,308 train, 69 validation, and 81 test. This remains a single-source, single-task collection: all accepted rows are attributed to Splunk Security Content and the detection-engineering task family. Difficulty is unclassified.

The 33 manifest rejections comprise five benchmark CVE identifier matches, four cross-split CVE identifier matches, 22 configured near-duplicate removals, and two quality rejections (one PII-pattern finding and one prompt-injection-suspected finding). The manifest reports zero exact duplicates, 22 near duplicates removed, zero cross-source duplicates, zero strict cross-split leakage findings, and zero group-split violations. The separate broader overlap report flags 80 cross-split near candidates; its approximate MinHash screen reports six corpus-level pairs and zero cross-split pairs. Those candidates are not adjudicated. The 13-gram contamination screen reports zero matches across six local evaluation indexes with 277,950 indexed n-grams. These are bounded lexical and identifier checks, not proof of semantic independence.

The Qwen3.5-0.8B tokenizer at revision 2fc06364715b967f1860aea9cf38778875588b17 reports 834,167 canonical-text train tokens. For all 1,458 accepted records, token-length percentiles are p50 634, p90 791, p95 907, p99 1,217, and max 1,696; 35 exceed the configured 1,024-token limit. For train, 30 of 1,308 exceed 1,024 tokens. These counts omit training-template overhead and packing and do not measure quality.

The source audit parses 2,229 YAML candidates (2,114 production, 99 experimental, 16 deprecated), with no parse errors, and reports 22 registered and applied holds. The v6 manifest records 1,486 quality assessments, 1,484 accepted and two rejected, plus 12 unsupported-absolute-claim warnings. The source quality gates are heuristics, not technical correctness review.

The registry and audit identify the pinned source as Apache-2.0. The retained root LICENSE has the same bytes and SHA-256 (c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4) as the archive; the archive contains no NOTICE file. This checks the supplied provenance artifacts only and makes no legal determination.

On the 40-row sample, the project secret-pattern scanner reported no hits; email and SSN patterns also reported none. A broad Luhn-pattern scan yielded one false-positive digit candidate inside the Microsoft application ID GUID 00000002-0000-0ff1-ce00-000000000000 in the O365 FullAccessAsApp rule. It was not a payment-card value. These narrow pattern checks are not a complete privacy review.

## Training disposition and limitations

Keep v6 out of high-confidence ATT&CK-supervised training pending resolution of the three new mapping concerns. The existing 22 holds and the corrected Unicode representation are positive controls, but they do not resolve the new records. The manifest still requires 200 human-reviewed records and records zero completed; none of the reviewed sample rows is marked human-reviewed. This report is AI review only.

The corpus also has unexpanded macros, unverified SPL syntax, unclassified difficulty, one source, and one task family. No end-to-end training or model evaluation was run for this review. No legal review or human technical review is claimed.

**Reproduction:** python scripts/prepare_dataset.py --config configs/dataset_splunk_detection_engineering_v6.yaml --force  
**Validation performed for this report:** read-only hash, split/source correspondence, metadata, macro-reference, hold-set, Unicode-preservation, license-file, privacy-pattern, and NFKC count checks. No tests were requested or run.
