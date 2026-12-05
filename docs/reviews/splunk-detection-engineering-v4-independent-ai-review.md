# Splunk Detection Engineering v4 — Focused Independent AI Review

**Review date:** 2026-12-05  
**Review type:** Independent AI follow-up. This report is not human review, legal advice, or training approval.  
**Disposition:** The v3 macro-reference metadata defect is fixed in the reviewed v4 sample. Six previously identified ATT&CK mapping concerns remain unresolved, so the dataset is still unsuitable for high-confidence ATT&CK-supervised training.

## Evidence binding

| Artifact | SHA-256 |
|---|---|
| v4 40-record sample | `75c4211ffb4c9ae922408467183a8a4f60ee731db0a667aebb4d1759ef44175d` |
| v4 registered manifest | `5b969d6282eb58aebf29aa81e09158077e648d5574708fabce68ec1166fe3143` |
| v4 source audit | `bab0875cda12ea6045b5d3097baa844a5bc559f2d739be9f25b0666619c24b27` |
| v4 config | `c485d8ea79f26c3b6b635496ab1e12ec26f31814357f06bf02fb491204e7e98c` |
| Pinned Splunk Security Content archive | `c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e` |

The expected hashes were verified. The source audit records nine applied hash-bound holds from the v1 and v2 AI reviews. Those nine rule IDs are absent from accepted v4 splits.

## F1 follow-up — macro metadata fix confirmed in the sampled record

For `splunk_security_content-3f1d7b9985da8028` (`High Frequency Copy Of Files In Network Share`), v3 incorrectly listed fenced explanatory SPL text as macro references. In v4, `macro_references_unexpanded` contains only `wineventlog_security` and `high_frequency_copy_of_files_in_network_share_filter`, the two actual macro references in that search. The fenced explanatory blocks remain source text and are no longer classified as macros.

The v4 adapter records parse method `single_line_single_backtick_v1`; all 40 sampled rows' macro metadata matched that parser applied to their pinned source YAML. This confirms the reported defect is fixed for the sampled rule and that no corresponding mismatch appeared in this sample. It is a targeted validation, not proof that every source search format is covered.

## Sample and source correspondence

The sample contains 40 unique records (35 train, 3 test, 2 validation). Each sample row is present in its stated v4 split and matches the split record apart from the pending review form. All 40 source files exist in the pinned archive. Source rule IDs, titles, types, data-source fields, ATT&CK tags, source revision and archive checksum matched; the source-derived description, search, implementation guidance and false-positive text matched after whitespace normalization. All sampled records remain `automated-screened`, `human_reviewed: false`, and pending in the review form.

The response continues to label ATT&CK tags as unverified upstream metadata and to qualify source statements that no false positives are known. No SPL query was executed, no macro was expanded, and no syntax, data-model or detection performance validation occurred.

## Mapping concerns still present in the v4 sample

These are spot-check concerns carried forward from the v3 review. They are not newly adjudicated errors. Each source tag remains in the accepted record and is still labeled as upstream/unverified; the nine existing review holds do not include these records.

| Tag | Sampled source rule | Follow-up concern |
|---|---|---|
| T1537 | `splunk_security_content-3f1d7b9985da8028` — High Frequency Copy Of Files In Network Share | The analytic observes file writes to Windows administrative shares. It does not establish a transfer to an adversary-controlled cloud account, which is the behavior described by [MITRE ATT&CK T1537](https://attack.mitre.org/techniques/T1537/). Hold or justify the tag before using it as a supervised truth label. |
| T1497 | `splunk_security_content-cfdaee0ec15d3d09` — Windows Chromium process Launched with Disable Popup Blocking | The analytic sees a browser `--disable-popup-blocking` argument, not checks for virtualization or a sandbox. This does not directly establish [T1497](https://attack.mitre.org/techniques/T1497/) Virtualization/Sandbox Evasion. |
| T1071 | `splunk_security_content-a8d00a1a84d4918c` — Windows App Layer Protocol Wermgr Connect To NamedPipe | The search detects local named-pipe create/connect events. It does not observe network application-layer C2 traffic as described by [T1071](https://attack.mitre.org/techniques/T1071/). |
| T1218 | `splunk_security_content-35d814de5f752d3b` — Windows AppLocker Privilege Escalation via Unauthorized Bypass | The search counts AppLocker block events. It does not identify execution proxied by a trusted signed binary, the behavior described by [T1218](https://attack.mitre.org/techniques/T1218/). |
| T1550 | `splunk_security_content-6516d858daf274c7` — Kerberos TGT Request Using RC4 Encryption | The observed RC4 TGT request may be consistent with OverPass-the-Hash, as the source says, but the event alone does not demonstrate use of stolen hashes, tickets or tokens covered by [T1550](https://attack.mitre.org/techniques/T1550/). Treat it as an upstream hypothesis pending corroboration. |
| T1552 | `splunk_security_content-050d629f232a24c8` — O365 SharePoint Suspicious Search Behavior | The mapping depends on the unexpanded `o365_suspect_search_terms_regex` macro. The card does not show its terms, so the review cannot establish that searches target unsecured credentials as described by [T1552](https://attack.mitre.org/techniques/T1552/). Keep the tag explicitly unverified until that macro is reviewed and pinned. |

MITRE pages are live and the Splunk snapshot does not pin an ATT&CK release. These comparisons are time-sensitive spot checks, not a full mapping census.

## Build context and readiness

The v4 manifest reports 1,504 pipeline inputs and 1,471 accepted records (1,320 train, 70 validation, 81 test). The 33 pipeline rejections comprise five evaluation-CVE matches, four cross-split CVE matches, 22 configured near-duplicate removals, one PII finding and one prompt-injection-like string. The collection remains single-source and single-task. The manifest records zero human-reviewed examples against a 200-record review target.

The project declares Apache-2.0 for the pinned source and retains the exact root license text. This AI review makes no legal determination. It does not certify the corpus as safe, complete, independently correct, or ready for training. The unresolved tag concerns, unexpanded macros, unvalidated SPL and absent human review keep the dataset out of high-confidence ATT&CK-supervised training and production deployment.

