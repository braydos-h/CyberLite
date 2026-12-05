# Splunk Detection Engineering v7 — Independent AI Review

**Review date:** 2026-12-05  
**Review type:** Read-only AI review of sample provenance, normalization, ATT&CK mappings, and dataset controls. This is not human review, legal advice, or training approval.  
**Disposition:** All 25 hash-bound prior holds, including the three v6 findings, are absent from accepted v7 splits. Sample provenance, the macro parser fix, the reversible Unicode representation, and the declared license metadata pass these checks. The sample exposes additional ATT&CK mapping concerns in accepted v7; do not treat v7 tags as high-confidence supervised labels pending source-level review and the required human review.

## Evidence binding

| Artifact | SHA-256 |
|---|---|
| v7 40-record review sample | 8a86e201868fa0af5a2ea429735856d3c3865938d7b3ecaecdd83e2aa66e81f1 |
| v7 registered manifest | 64f3ffe178ab9df78136a78097203723be9a3510697045c5c08fecd91a383d08 |
| v7 source audit | 069a6fc9022da52b2c1a4201c2a085c00c9b2ea4f774ce79cbc12d6e1054e9b6 |
| v7 config | 3a35c9334cc0fd4c8df091f44481331b93641494687a598b4492376c47059962 |
| Pinned Splunk Security Content archive | c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e |

The archive is revision 689e177da0c31da9154b51d3dbdd2af40462a03c. These hashes were checked against the files in the reviewed snapshot.

## Hold and sample checks

- The config and source audit register 25 holds across five hash-pinned AI reports. All 25 IDs are absent from accepted v7 train, validation, and test splits. This includes the three v6 review findings: Windows Certutil Root Certificate Addition, Windows Cloud Files Filter Loaded by Uncommon Process, and Windows NirSoft Utilities.
- The review sample contains 40 unique records: 35 train, 3 validation, and 2 test. Each sample row matches the record in its declared split apart from the review form. All 40 pinned source YAML files are present in the archive. Rule IDs, names, types, data-source/product/category/asset/security-domain fields, ATT&CK IDs, source revision, and archive checksum match their YAML. Source-derived name, description, search, implementation guidance, and false-positive text also match after the configured normalization.
- Every sampled review form is pending; metadata says automated-screened and human_reviewed false. The manifest reports zero completed human reviews against a target of 200.
- The v4 macro parser correction remains in place. Macro metadata for each sampled rule matches the current single-line/single-backtick parser. The held High Frequency Copy of Files in Network Share rule’s raw archived search still yields only two actual macros: high_frequency_copy_of_files_in_network_share_filter and wineventlog_security. Fenced explanatory text is not counted as a macro. This is a focused source check, not proof that every source-search format is covered.
- The v5 Unicode source-fidelity correction is preserved. The accepted Windows Command Line Obfuscation Via Superscript Characters record retains the source example as literal ASCII escape text, with an explanatory note and metadata identifying U+1D43 and U+1D56. Replacing the escapes with those code points recovers the source example.
- No SPL was executed and no macro was expanded. Search text was inspected statically only. The cards continue to identify source ATT&CK tags as unverified and SPL syntax as unverified.

## ATT&CK mapping concerns in the sample

The following are spot-check concerns, not a complete ATT&CK mapping census. Official MITRE pages were checked as references, but this source snapshot does not pin an ATT&CK release. These rules are in the accepted v7 sample/corpus and are not among its 25 configured holds.

### Higher-confidence mapping conflicts

- **Windows Registry Entries Restored Via Reg** — rule a17af481-e2ad-494c-9da6-afb4d243a019, detections/endpoint/windows_registry_entries_restored_via_reg.yml, tagged T1012. The condition is reg.exe with the restore parameter, which restores registry backup data and changes registry state. T1012 is Query Registry; T1112 Modify Registry is more directly aligned with the observed operation. The source search detects the operation rather than a subsequent registry query. Pinned YAML member SHA-256: f7296e0a7b526f6ec91f6a49c66cf6102e6659f962c1a53b79589a1d8c62ce16. [T1012](https://attack.mitre.org/techniques/T1012/) · [T1112](https://attack.mitre.org/techniques/T1112/)
- **Linux Usermod Root UID Set** — rule fe143ad6-ef29-4571-be14-0cd08a32ff34, detections/endpoint/linux_usermod_root_uid_set.yml, tagged T1098, T1078, and T1548.001. The search detects usermod setting an account UID to 0. T1548.001 concerns abuse of setuid/setgid bits on application binaries; the query does not detect those permission bits. T1098 is already present and is a closer account-change hypothesis. Treat T1548.001 as unsupported by this observed condition pending justification. Pinned YAML member SHA-256: 86beac3279718bc3aac94a042b67d592a7d6990bb9503787006f5192fbdecc8b. [T1548.001](https://attack.mitre.org/techniques/T1548/001/) · [T1098](https://attack.mitre.org/techniques/T1098/)
- **Malicious InProcServer32 Modification** — rule 127c8d08-25ff-11ec-9223-acde48001122, detections/endpoint/malicious_inprocserver32_modification.yml, tagged T1218.010 and T1112. The search detects a registry value change beneath a known CLSID InProcServer32 key. It does not observe regsvr32.exe execution or proxy execution of a payload, which define T1218.010. T1112 is directly represented; keep T1218.010 unverified unless source evidence ties this registry event to Regsvr32 use. Pinned YAML member SHA-256: ba7721d8b0e0bb19675654e38825fa41ced5effc4df9c41e50e06788bda85f1f. [T1218.010](https://attack.mitre.org/techniques/T1218/010/)
- **Linux Proxy Socks Curl** — rule bd596c22-ad1e-44fc-b242-817253ce8b08, detections/endpoint/linux_proxy_socks_curl.yml, tagged T1090 and T1095. The condition matches curl command-line proxy flags and SOCKS URL forms. It supports proxy use (T1090), but does not establish that traffic used a non-application-layer protocol for command and control, as T1095 describes. No network traffic or C2 evidence appears in the condition. Review T1095 before treating it as a target label. Pinned YAML member SHA-256: ee82d8230b822e692e78db1c3a4adc1c58ffe6b5494f40f3edce257ca2513406. [T1090](https://attack.mitre.org/techniques/T1090/) · [T1095](https://attack.mitre.org/techniques/T1095/)
- **Windows AD Object Owner Updated** — rule 4af01f6b-d8d4-4f96-8635-758a01557130, detections/endpoint/windows_ad_object_owner_updated.yml, tagged T1222.001 and T1484. The search detects owner changes from Event ID 5136 for general AD objects; it does not restrict results to file/directory permissions, Group Policy, or trust-policy changes. T1222.001 is Windows file/directory permissions modification, while T1484 is domain or tenant policy modification. The event may merit an access-control mapping, but these two labels need source-specific justification. Pinned YAML member SHA-256: 5c1be8e8710bb30920b8aa2710896535cd179140b7fb36f3cadbe4f39e4ccffd. [T1222.001](https://attack.mitre.org/techniques/T1222/001/) · [T1484](https://attack.mitre.org/techniques/T1484/)

### Additional candidates for source-owner review

- **Windows Phishing PDF File Executes URL Link** — rule 2fa9dec8-9d8e-46d3-96c1-202c06f0e6e1, detections/endpoint/windows_phishing_pdf_file_executes_url_link.yml, tagged T1566.001. The search detects a PDF viewer spawning a browser; it contains no mail, attachment-delivery, or phishing telemetry. This can be a useful triage hypothesis, but the observed process relation alone does not establish a spearphishing attachment. Pinned YAML member SHA-256: 8bb4e7cdc4a742e0b80d3e8ebf24781d9a21e26ad9862d7b95b69eb4b5706c01. [T1566.001](https://attack.mitre.org/techniques/T1566/001/)
- **Windows System File on Disk** — rule 993ce99d-9cdd-42c7-a2cf-733d5954e5a6, detections/endpoint/windows_system_file_on_disk.yml, tagged T1068. The query detects creation of filenames matching *.sys*, a substring pattern broader than a strict .sys suffix. The match does not identify a vulnerability exploit or privilege escalation. The source description gives a possible rootkit interpretation, not an exploit-specific condition. Pinned YAML member SHA-256: bc79d47068ed561fe977e4a2ef1eae4408c065531029e705fae0a5ee6acc8301. [T1068](https://attack.mitre.org/techniques/T1068/)
- **Windows Privilege Escalation Suspicious Process Elevation** — rule 6a80300a-9f8a-4f22-bd3e-09ca577cfdfc, detections/endpoint/windows_privilege_escalation_suspicious_process_elevation.yml, tagged T1068, T1548, and T1134. The sampled query correlates process integrity levels and an elevation from a lower to a higher level. That is useful evidence of elevation, but the condition does not independently identify software exploitation (T1068) or token manipulation (T1134); keep those as unverified hypotheses unless supported by additional telemetry. Pinned YAML member SHA-256: db5f6ff4830508202a4eb8430f90e93b6b3852f94bd2b62b5852804b2852862b. [T1068](https://attack.mitre.org/techniques/T1068/) · [T1134](https://attack.mitre.org/techniques/T1134/)
- **Windows Apache Benchmark Binary** — rule 894f48ea-8d85-4dcd-9132-c66cdb407c9b, detections/endpoint/windows_apache_benchmark_binary.yml, tagged T1059. The condition identifies execution of ab.exe by original filename. That identifies a utility process, not use of a command or scripting interpreter, which is the behavior described by T1059. The source’s Metasploit association may justify investigation but is not itself interpreter evidence. Pinned YAML member SHA-256: c2d85ee79c07139b9083f58f36d0488f37905b882dcfa6e04b81ee872632446b. [T1059](https://attack.mitre.org/techniques/T1059/)

These items are review findings, not applied v7 holds. Their source ATT&CK IDs remain upstream metadata. A subsequent dataset version should either hold unsupported labels or retain the tags with evidence explaining why the observed conditions support them.

## Dataset, license, privacy, and screening results

The v7 manifest reports 1,488 pipeline inputs and 1,455 accepted records: 1,307 train, 68 validation, and 80 test. The corpus remains single-source and single-task: all accepted records come from Splunk Security Content and use the detection-engineering task family. Difficulty is unclassified.

The 33 pipeline rejections comprise five benchmark-CVE identifier matches, four cross-split CVE matches, 22 configured near-duplicate removals, and two quality rejections (one PII-pattern finding and one prompt-injection-suspected finding). The manifest records zero exact duplicates, zero cross-source duplicates, zero strict cross-split leakage entries, and zero group-split violations. The broader overlap report flags 80 cross-split near candidates; the approximate MinHash report records six corpus-level pairs and zero cross-split pairs. Those candidates are not adjudicated. The 13-gram screen reports zero matches across six local evaluation indexes with 277,950 indexed n-grams. These lexical and identifier screens do not establish semantic independence.

The pinned Qwen3.5-0.8B tokenizer revision 2fc06364715b967f1860aea9cf38778875588b17 measures 833,243 canonical-text train tokens. Across all 1,455 accepted records, p50 length is 634 tokens, p90 790, p95 907, p99 1,217, and max 1,696; 35 records exceed 1,024 tokens. In train, 30 of 1,307 records exceed 1,024 tokens. These measurements omit training-template overhead and packing and are not quality measures.

The source audit parses 2,229 YAML candidates (2,114 production, 99 experimental, 16 deprecated), reports no parse errors, and records 25 registered and applied holds. Its count-only NFKC report is unchanged from v6 and was independently reproduced: five production records have single-codepoint NFKC changes; four are eligible before and after holds. Field counts are description 2, how-to-implement 1, and search 3; code point occurrences are U+00B5 9, U+1D43 2, U+1D56 1, and U+2011 3. The audit does not enumerate affected text or record identities and does not account for multi-codepoint composition.

The manifest’s quality checks assessed 1,483 records, accepted 1,481, and rejected two; it reports 12 unsupported-absolute-claim warnings. These are heuristic gates, not independent technical correctness review. Provenance-gap counts for URL, source version, license, task, and upstream ID are all zero.

The registry and audit identify the source as Apache-2.0. The retained root LICENSE has the same bytes and SHA-256, c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4, as the pinned archive; the audit found no NOTICE file. This verifies the supplied provenance files only and is not a legal determination.

On the 40-row sample, the project secret-pattern scanner, email pattern, SSN pattern, and Luhn card screen had zero hits. This is a limited sample scan, not a complete privacy review. The manifest reports zero redacted secrets; the quality pipeline separately rejected one record for a PII-pattern finding.

## Training disposition and limitations

Do not use v7 as a high-confidence ATT&CK-supervised target pending source-owner review of the mapping concerns above and completion of the manifest’s human-review target. Human review is required and remains 0 of 200. This report is AI review only; no human or legal approval is claimed.

The corpus still has unexpanded macros, unverified SPL syntax, unclassified difficulty, one source, and one task family. No SPL was run, no tests were requested or run, and no training or evaluation experiment was performed for this review.

**Reproduction:** python scripts/prepare_dataset.py --config configs/dataset_splunk_detection_engineering_v7.yaml --force  
**Validation performed:** read-only artifact/hash checks, all-hold absence, sample/split/source correspondence, macro and NFKC checks, license-file match, manifest and overlap review, and limited privacy-pattern screening.
