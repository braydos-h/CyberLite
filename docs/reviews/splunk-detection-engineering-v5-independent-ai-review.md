# Splunk Detection Engineering v5 — Independent AI Review

**Review date:** 2026-12-05  
**Review type:** Independent AI technical and data-quality review. This is not human review, legal advice, or training approval.  
**Disposition:** Fifteen earlier source-level holds are applied and the six v4 mapping concerns are absent. The v4 macro parser fix also passes the focused source check. However, v5 has a separate Unicode source-fidelity loss and new sampled ATT&CK mapping concerns; keep it out of high-confidence ATT&CK-supervised training pending correction and review.

## Evidence binding

| Artifact | SHA-256 |
|---|---|
| v5 40-record sample | `d9a9ed027009a2815a7989b49db25c4e6831f7bd49c7b386fc1912593ef7f2f5` |
| v5 registered manifest | `33b770c826f1ffc0b8f2958cf2aeca73658766ca7bd25410257b0ce9f6dc670f` |
| v5 source audit | `f3a6c4ec8d77298526480b0e122a41b67b54fb23eef743f85443dce51dc72f41` |
| v5 config | `082b3743708ac0aa2dbf9d0d645918c74340f348a7e1153049a33c5be02c8356` |
| Pinned Splunk Security Content archive | `c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e` |

## Review checks

- The 40-record sample contains 36 train and 4 validation records, with unique IDs. Every sample row appears in its declared v5 split and matches that split record apart from the pending review form. All sampled source files were found in the checksum-verified archive.
- Source rule IDs, titles, types, revision, archive hash, data-source fields, ATT&CK IDs and macro fields matched the pinned YAML. Source-derived purpose, search, implementation guidance and false-positive text matched after whitespace normalization **except for the Unicode normalization issue in F1 below**.
- All 15 configured source-level hold IDs are absent from accepted v5 splits; the source audit records 15 registered and 15 applied holds. The six specific v4 concerns—High Frequency Copy of Files in Network Share/T1537, Chromium popup blocking/T1497, Wermgr named pipe/T1071, AppLocker blocked events/T1218, RC4 TGT/T1550 and SharePoint keyword search/T1552—are absent from both the v5 sample and accepted splits.
- The revised single-backtick parser's macro metadata matched the source searches in all 40 sampled records. The previously implicated High Frequency Copy rule is held and therefore absent from v5. I separately applied the current parser to that rule's raw search text from the pinned archive; it returns only `wineventlog_security` and `high_frequency_copy_of_files_in_network_share_filter`, not the Markdown-fenced explanations.
- All 40 review forms remain `pending`; no sampled record is marked human-reviewed. Responses continue to label ATT&CK tags as upstream and unverified. No SPL was executed, and no macro was expanded or validated.
- The sample was pattern-screened with the project secret scanner and email, SSN and Luhn-valid card patterns. No matches were found. This is not a comprehensive privacy review.

## Findings

### F1 — NFKC changes the superscript example into different code

Sample record `splunk_security_content-66cb324b5ce7ae1c`, from
`detections/endpoint/windows_command_line_obfuscation_via_superscript_characters.yml`, has an exact source-text mismatch in its description. The pinned source says the look-alike argument is `"/ᵖᵃckᵃge"`; the normalized card says `"/package"`. Compatibility normalization has converted the superscript letters to ASCII, removing the distinction the detection is about. This is a material source-fidelity error: the training card now shows a different command-line string than the source analytic describes.

Preserve these characters for this source field or encode the example losslessly, such as by naming the Unicode code points alongside the literal. Rebuild into a new version and bind the source example with a regression check. Evidence: sample SHA-256 `d9a9ed027009a2815a7989b49db25c4e6831f7bd49c7b386fc1912593ef7f2f5`; manifest SHA-256 `33b770c826f1ffc0b8f2958cf2aeca73658766ca7bd25410257b0ce9f6dc670f`; source archive SHA-256 `c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e`.

### F2 — T1048.003 conflicts with the source's C2 description

`splunk_security_content-134a1d8614ba5bd4` (`Plain HTTP POST Exfiltrated Data`) is tagged T1048.003. The source description says the POST requests communicate with remote C2 servers. MITRE T1048.003 is specifically exfiltration over an unencrypted **non-C2** protocol. The rule may detect unencrypted HTTP carrying suspicious data, but its stated C2 channel does not support this sub-technique label without additional evidence. Hold or justify the tag before treating it as a target label. [MITRE ATT&CK T1048.003](https://attack.mitre.org/techniques/T1048/003/)

### F3 — Failed AWS logins do not show a compromised cloud account

`splunk_security_content-e0365fec1bd42cc9` (`AWS Credential Access Failed Login`) is tagged T1586.003. Its query counts unsuccessful AWS ConsoleLogin authentication events. The evidence can support attempted brute force (also tagged T1110.001), but does not show that a cloud account was compromised. MITRE defines T1586.003 as Compromise Accounts: Cloud Accounts. This is an upstream-label overreach; withhold it pending success/authentication or post-compromise evidence. [MITRE ATT&CK T1586.003](https://attack.mitre.org/techniques/T1586/003/)

### F4 — Small browser windows do not establish sandbox evasion

`splunk_security_content-8725afc505d37513` (`Windows Chromium Browser Launched with Small Window Size`) is tagged T1497. The query detects a small `--window-size` argument and the source describes possible stealthy automation. It does not test for virtualization or analysis-environment artifacts or behavior, which define MITRE T1497 Virtualization/Sandbox Evasion. The tag needs source-level justification or a hold. This is a new T1497 concern; the earlier popup-blocking record is held. [MITRE ATT&CK T1497](https://attack.mitre.org/techniques/T1497/)

### F5 — Spooler spawning `rundll32.exe` does not establish Print Processor persistence

`splunk_security_content-19ec0c47e3f0f055` (`Spoolsv Spawning Rundll32`) is tagged T1547.012. The query observes process creation with `spoolsv.exe` as parent and `rundll32.exe` as child. The sample does not show print-processor registry changes, DLL installation in a print-processor directory, or a DLL load by the spooler. Those are the behaviors described by MITRE's Print Processors sub-technique; the source's possible PrintNightmare interpretation may be relevant but is not itself sufficient evidence for this mapping. Hold or justify the tag. [MITRE ATT&CK T1547.012](https://attack.mitre.org/techniques/T1547/012/)

### F6 — The two sampled phishing tags lack delivery evidence

`splunk_security_content-6be1a74b4353628c` (`Windows Office Product Loading VBE7 DLL`) detects Office processes loading VBA-related DLLs; this does not establish a spearphishing attachment. `splunk_security_content-71bcbc469e45f102` (`Windows Defender ASR Audit Events`) monitors generic ASR audit event IDs, without mail, attachment, or link telemetry, yet carries T1566.001 and T1566.002. MITRE defines those sub-techniques by malicious attachments or links delivered in spearphishing. These tags may be contextual hypotheses, but the sampled conditions do not ground the delivery vector. Hold or justify them before supervised use. [MITRE ATT&CK T1566.001](https://attack.mitre.org/techniques/T1566/001/), [T1566.002](https://attack.mitre.org/techniques/T1566/002/)

### Additional mapping candidate

`splunk_security_content-895cff65a75e3ac1` (`Windows Azure Storage Utility Execution Via CLI`) is tagged T1567.002, while its search only identifies process names `AzCopy.exe` and `StorageExplorer.exe`; it does not inspect an upload command, transfer direction, destination or resulting data movement. The source describes the tools' ability to move data, so the mapping may be useful as a triage hypothesis, but execution alone should not be treated as proof of exfiltration to cloud storage. [MITRE ATT&CK T1567.002](https://attack.mitre.org/techniques/T1567/002/)

The earlier six concern records are absent due to the 15 rule-level holds. Other records with some of the same ATT&CK IDs remain; each mapping must be assessed against its own observed condition. For example, the new T1218 record in this sample is Windows command-line obfuscation involving `msiexec.exe`, which appears more directly aligned with signed-binary proxy execution; it is not the held AppLocker-event concern. The Mimikatz Pass-the-Ticket record tagged T1550.003 also appears directly aligned by title and observed command-line behavior. These are spot checks, not a corpus-wide determination.

## Dataset and review limitations

The source audit parsed 2,229 YAML files (2,114 production, 99 experimental, 16 deprecated). Deterministic source screens yielded 1,513 eligible production rules; 15 hash-bound source holds left 1,498 pipeline inputs. The v5 manifest has 1,465 accepted records (1,315 train, 69 validation, 81 test), all Apache-2.0 and all in the single `detection-engineering` task family. Difficulty remains unclassified.

The 33 pipeline rejections are five evaluation-CVE matches, four cross-split CVE matches, 22 configured near-duplicate removals, one PII finding and one prompt-injection-like string. Exact duplicates and configured one-bit cross-split findings are zero. Broader overlap reporting has 80 cross-split SimHash candidates at two or three bits and six same-corpus MinHash candidates; these candidates are not adjudicated. Six local evaluation indexes covering 277,950 13-grams have zero lexical matches. None of these checks proves semantic independence.

The pinned Qwen3.5-0.8B tokenizer reports 838,108 canonical-text train tokens (p50 634, p90 791, p95 907, p99 1,141, max 1,696); 30 of 1,315 train records exceed 1,024 tokens. Template and packing overhead are excluded. The manifest reports 12 unsupported-absolute-claim warnings, and the human-review target is 200 records with zero completed.

The archive's root license is Apache-2.0; its retained copy matches the archive and no `NOTICE` file was present. This review makes no legal determination. The sample is an AI review only. It does not establish general factual correctness, complete privacy screening, SPL safety or syntax, detection effectiveness, or training readiness. No human or legal reviewer participated, and no SPL or macro was run.
