# Splunk Security Content Detection Engineering Pilot — Independent AI Review

**Review type:** Independent AI technical and data-quality review only. This is not human review, legal advice, or training approval.  
**Review date:** 2026-12-05  
**Dataset version:** `cyberlite-data-2.0.0-f318e0347c9a`  
**Scope:** The 40-record review sample bound to the final processed manifest and pinned Splunk Security Content archive.

## Evidence binding

| Artifact | SHA-256 |
| --- | --- |
| Review sample `review_samples.jsonl` | `969a946e029bc84a6804bf7fe841a6dd56cb63c0f59d9781aaa52ac4081e3938` |
| Final processed manifest | `825d448fba750990b5c0133f5173db29bacc21f60b95cf24dc3d66ba6b63f9d6` |
| Pinned source archive | `c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e` |
| Current source audit | `1796fd60a4f061ef49e9d04b33a3f17b0b840c7c7a2bbf6ea2250c9baa247886` |
| Quality report | `d0d4bfc0acc9fbdbe6a9f229a2a05c0112e5f030c9b9a37338b57798ba588177` |
| Contamination report | `0d4e326bfa52e999c05ab8b927c616fb844a06c895bb760bdb3f70d80d264ac8` |
| License report | `ffb46353314029b2eb1a50cd5e970d072e2696486ebae76a9e94aa677e41cac6` |

The archive and audit identify Splunk Security Content commit `689e177da0c31da9154b51d3dbdd2af40462a03c`. The audit verifies the archive checksum, reports zero unsafe archive entries, records an Apache-2.0 license, and records the matching repository license copy at `data/licenses/splunk-security-content-689e177-LICENSE` (SHA-256 `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`). The pinned archive has no NOTICE file. Preserve the license, mark changes, and do not imply Splunk endorsement.

## Methods and checks

- Verified the stated hashes, and confirmed the sample's 40 unique IDs exist in the final train/validation splits with identical content after excluding the review-form field.
- Confirmed all 40 referenced source files exist in the pinned extracted archive. After CyberLite text normalization, the source rule IDs, names, descriptions, searches, implementation notes, false-positive notes, ATT&CK tags, and macro references match the source YAML. No generated field was found to add unsupported rule behavior.
- The sample contains 39 train records and 1 validation record; it contains no test records. All 40 are upstream `production` status. One source rule has no ATT&CK tag, and three omit a declared data-source field; the responses explicitly say these are not specified rather than inventing values.
- Checked the query excerpts as inert text. None were executed. Their visible search operators contained no write, alert, script, or delete operation from the static side-effect scan. All macro references remain unexpanded, and the macro list in metadata matches the references in each excerpt. Macro definitions and SPL syntax were not validated.
- Screened sampled prompt/response text for known secret and email patterns; no hits were found. The source audit uses deterministic IP, URL, hostname, email, and secret-pattern screens, which do not constitute complete privacy review.
- Compared source-provided ATT&CK mappings with the observed analytic behavior and checked questionable mappings against current MITRE ATT&CK descriptions. This was targeted semantic review, not an exhaustive adjudication of every source tag.

## Findings

### F1 — Four source ATT&CK mappings need correction or explicit quarantine

**Training gate:** Hold these records from training as authoritative ATT&CK examples until the mappings are independently corrected, removed, or clearly labeled as unverified upstream metadata.

- `splunk_security_content-45e2f1c68c39b0bd`: The observed behavior is a first-seen city for a cloud console login. Its source tags include T1535, which describes use of unused or unsupported cloud regions, and T1586.003, which concerns compromise of cloud accounts during resource development. Neither is clearly evidenced by the observed city-change condition. Review against [T1535](https://attack.mitre.org/techniques/T1535/), [T1586.003](https://attack.mitre.org/techniques/T1586/003/), and [T1078.004](https://attack.mitre.org/techniques/T1078/004/); do not substitute a new mapping without review.
- `splunk_security_content-a7423979f0578a2e`: The source tag T1048.003 is an exfiltration technique over an unencrypted non-C2 protocol. The analytic detects protocol/port mismatches; that condition alone does not show data exfiltration or a non-C2 channel. See [T1048.003](https://attack.mitre.org/techniques/T1048/003/).
- `splunk_security_content-aa5a6b2f99cf829c`: The search is based on raw-access-read telemetry for the disk containing the MBR. T1561.002 is disk-structure wiping; a read event does not establish an overwrite or wipe. See [T1561.002](https://attack.mitre.org/techniques/T1561/002/).
- `splunk_security_content-a7ed0a0979dbaa50`: The alert is a duplicate-password risk finding. T1110 describes brute-force activity; the record does not observe guessing, password spraying, or credential-stuffing attempts. See [T1110](https://attack.mitre.org/techniques/T1110/).

These are source-tag quality issues, not normalization mismatches. The adapter faithfully copies them. The current response presents the tags as a plain ATT&CK mapping, so training on them without qualification could teach false associations.

### F2 — “No false positives” is an upstream status statement, not a guarantee

Five records repeat an upstream statement that no false positives have been identified at the pinned revision: `splunk_security_content-7ce11fc126cd74d1`, `splunk_security_content-a1c8798f3c851dbc`, `splunk_security_content-a7ed0a0979dbaa50`, `splunk_security_content-d388c81ad8416af5`, and `splunk_security_content-efbf08412085a9c6`.

The response labels these as documented false-positive notes, which preserves provenance, but a model could still learn the wording as a factual guarantee. Consider phrasing this as “the source reports no known false positives at this revision,” and retain environment-specific tuning caveats.

### F3 — Source proofreading issues are retained in the cards

A recurring minor clarity issue is source-authored spelling and grammar errors. Examples occur in `splunk_security_content-12334d9e075f00eb`, `splunk_security_content-32cfccb1fc31d9d4`, `splunk_security_content-aa5a6b2f99cf829c`, `splunk_security_content-cf4e62eda536d93d`, `splunk_security_content-e072cc37b1d33fe0`, and `splunk_security_content-fdb53c15955ddd28`.

The source-derived transformation is otherwise faithful. Correct obvious language defects only through a reviewed, provenance-preserving edit; do not silently change detection semantics.

## Dataset-level training considerations

- The full pilot contains 1,476 accepted records (1,325 train / 73 validation / 78 test) from 1,513 eligible source records. The source audit admits only production-status rules and excludes literal network indicators and other screened content. The Apache-2.0 license report permits training with attribution/notice obligations, but remains a research aid rather than legal advice.
- The Qwen3.5-0.8B length report records p50 587, p95 859, max 1,650 tokens, with 28 of 1,476 records (1.9%) above the configured 1,024-token sequence limit. Confirm packing or truncation behavior before training so those examples are not silently clipped.
- The quality report retains 12 corpus-level unsupported-absolute-claim warnings. Manual review remains pending (0 human-reviewed records in the report); this AI review does not change the 40 sample review forms or the human-review status.
- False-positive guidance ranges from specific exceptions to generic “filter/tune” notes. Three entries do not state data sources and one does not supply an ATT&CK mapping; those omissions are reported as such. The source provenance and macro caveats are useful, but the sample is not broad evidence of detection effectiveness.

## Disposition and limitations

The source has defensible defensive detection-engineering purpose, pinned provenance, and an Apache-2.0 license record. The normalizer preserves source searches as labeled, inert excerpts, does not expand macros, and does not execute them. The checked excerpts contain no apparent side-effect command, but the expanded behavior of source macros is unknown and SPL syntax was not tested in Splunk. Do not treat these excerpts as deployment-ready rules.

Quarantine the four ATT&CK-mismapped records above from training consideration until reviewed. The other 36 reviewed records have no source-normalization mismatch identified in this sample, but this is not a statement that all their technical claims, tags, or future deployment behavior are correct. The 40-record sample covers only 39 train and 1 validation record, not the complete 1,476-record corpus.

This report is AI-generated. No human review is recorded, no review-form scores were added, and no legal conclusion or training approval is implied. The sample and archive were not executed or deployed; no precision, recall, or false-positive rate was measured.
