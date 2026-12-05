# Splunk Detection Engineering v3 — Independent AI Review

**Review date:** 2026-12-05  
**Review type:** Independent AI technical and data-quality review. This is not human review, legal advice, or training approval.  
**Disposition:** Keep this isolated pilot out of high-confidence ATT&CK-supervised training until the mapping concerns below are resolved. The review also found a concrete macro-metadata parsing defect that requires a new dataset version.

## Evidence binding

| Artifact | SHA-256 |
|---|---|
| 40-record sample | `372b9cb449c1bf6a2b7f92bb65e60b38d86d06df787b11868ff3859901247c08` |
| Registered v3 manifest | `26dfff93a17689d9c1a13d45219f2786f6e3b3ccfbaab25f1a5c892eaea69691` |
| v3 source audit | `bab0875cda12ea6045b5d3097baa844a5bc559f2d739be9f25b0666619c24b27` |
| v3 config | `16f11f96c933e567f29987bd187b3a1bd12ed53a95e579a3ad61a79b1a57032a` |
| Source archive, Splunk Security Content commit `689e177da0c31da9154b51d3dbdd2af40462a03c` | `c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e` |
| v1 AI review used for four source-level holds | `d3de6054fe86e32c4d7ec0192186244e35be554d9e74dbb62c69d7198d45d771` |
| v2 AI review used for five source-level holds | `09f63b8106de35b3c7b1972987936bec3128a22ba9ecb45f297e9336a51c4852` |
| Retained Apache-2.0 license text | `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4` |

The archive checksum, both earlier review-report checksums, and the local license-copy checksum were verified. The archive root license is Apache-2.0; no `NOTICE` file was present. This confirms the pinned files and declared terms; it is not a legal conclusion.

## Methods

- Parsed the deterministic 40-record sample (35 train, 3 test, 2 validation) and confirmed all 40 IDs are unique, appear in their stated accepted split, and match the split record apart from the pending review form.
- Loaded the source YAML for all 40 records directly from the checksum-verified pinned archive. All 40 source files were present. Rule IDs, titles, types, source revision, source-archive hash, data-source fields, and source ATT&CK tags matched. Direct source-derived description, search, implementation guidance, and false-positive text were present after whitespace normalization.
- Confirmed the nine configured source-level hold IDs are absent from all accepted v3 splits and that the source audit reports nine applied holds. Every sampled row still says `automated-screened`, `human_reviewed: false`, and `review_status: pending` in its sample form.
- Checked the revised response wording in the sample. It calls source ATT&CK tags unverified upstream metadata, qualifies “no false positives identified” as a source status rather than a guarantee, and says searches are not executed and macros are unexpanded.
- Pattern-screened the sampled text and serialized metadata with the project secret scanner plus email, SSN, and Luhn-valid payment-card patterns. No matches were detected. These patterns do not constitute comprehensive privacy review.
- Read sampled SPL as inert text only. No query or macro was executed. The source snapshot and this review do not establish SPL syntax, macro expansion behavior, data-model compatibility, alert precision, or false-positive rates.
- Spot-checked candidate tags against current MITRE ATT&CK pages. Splunk's source snapshot does not pin an ATT&CK release, so these are time-sensitive, targeted comparisons rather than a full tag census.

## Findings

### F1 — Macro-reference extraction mistakes fenced documentation for macros

In `splunk_security_content-3f1d7b9985da8028` (`High Frequency Copy Of Files In Network Share`), the source search includes several triple-backtick fenced explanatory blocks as well as actual Splunk macros. The v3 `macro_references_unexpanded` metadata contains those full explanatory blocks as if each were an unexpanded macro. The adapter currently searches every backtick-delimited span without distinguishing inline macro references from triple-backtick Markdown fences.

This makes the provenance field false for this record and overstates the unresolved macro count. The response's generic macro caveat does not repair the incorrect metadata. Parse actual macro references separately from fenced code and add a regression test; publish a new dataset version after rebuilding. The original v3 evidence should remain frozen.

### F2 — T1537 is not supported by the observed network-share writes

The same `High Frequency Copy Of Files In Network Share` record maps the analytic to T1537. Its source description and search inspect Windows Security Event 5145 write/append operations to administrative shares (`Admin$`, `C$`, and `IPC$`), then look for high-volume outliers. This is evidence about file writes on network shares; it does not show transfer to another cloud account. MITRE defines T1537 as transfer of data to a cloud account, including sharing or syncing data to an adversary-controlled account. The upstream label is therefore a weak target for the behavior observed by this analytic. Hold the tag or record pending source-level justification rather than treating T1537 as a verified label. [MITRE ATT&CK T1537](https://attack.mitre.org/techniques/T1537/)

### F3 — T1497 is not grounded by a browser popup-blocking flag

`Windows Chromium process Launched with Disable Popup Blocking` detects the `--disable-popup-blocking` process argument. This may enable unwanted popups or redirects, but the observed condition does not test for virtualization or sandbox artifacts, alter behavior based on an analysis environment, or otherwise demonstrate sandbox evasion. MITRE T1497 is Virtualization/Sandbox Evasion. Hold this mapping pending independent justification. [MITRE ATT&CK T1497](https://attack.mitre.org/techniques/T1497/)

### F4 — T1071 overstates the named-pipe event

`Windows App Layer Protocol Wermgr Connect To NamedPipe` is driven by Sysmon named-pipe create/connect events (EventCodes 17 and 18) for `wermgr.exe`. The sample does not observe network protocol traffic or command-and-control communications. MITRE T1071 concerns adversary communication over application-layer protocols to blend with traffic; a local named-pipe event alone is not evidence of that behavior. Hold this tag or require source-level evidence that ties the event to protocol-based C2. [MITRE ATT&CK T1071](https://attack.mitre.org/techniques/T1071/)

### F5 — T1218 is not established by AppLocker block events

`Windows AppLocker Privilege Escalation via Unauthorized Bypass` counts AppLocker block-event codes above a threshold. The query identifies attempts blocked by application-control policy; it does not observe a trusted signed binary proxying execution. MITRE T1218 is System Binary Proxy Execution. The title and source description assert attempted bypass, but the event set alone does not establish this specific technique. Require evidence tying the events to a signed-binary proxy-execution method or hold the label. [MITRE ATT&CK T1218](https://attack.mitre.org/techniques/T1218/)

### F6 — T1550 is a contextual hypothesis for the RC4 TGT request

`Kerberos TGT Request Using RC4 Encryption` looks for Event 4768 with encryption type `0x17`. Its description says RC4 use may indicate OverPass-the-Hash, but the event condition alone does not show that stolen authentication material was used. MITRE T1550 covers use of alternate authentication material such as hashes, tickets, and tokens. Treat the tag as an upstream hypothesis pending corroborating evidence or narrower labeling. [MITRE ATT&CK T1550](https://attack.mitre.org/techniques/T1550/)

### F7 — T1552 depends on an unexpanded SharePoint keyword macro

`O365 SharePoint Suspicious Search Behavior` tags T1552 (Unsecured Credentials), while the search identifies suspicious terms through the unexpanded `o365_suspect_search_terms_regex` macro. If its terms specifically target credential material, the mapping may be reasonable; the pinned card does not include those terms or establish what matches. Without inspecting and pinning the macro definition, the sample does not independently support this tag. MITRE T1552 concerns searching compromised systems for insecurely stored credentials. Retain only as explicitly unverified source metadata until the macro is reviewed. [MITRE ATT&CK T1552](https://attack.mitre.org/techniques/T1552/)

The preceding findings are targeted AI spot checks, not adjudicated errors or a census of all tags. Other sampled mappings such as T1053.005 for scheduled task activity and T1190 for the multi-stage SD-WAN exploitation analytic appeared plausible from their observed conditions. Current ATT&CK defines T1685 as Disable or Modify Tools, which aligns broadly with the sample's Defender/PUA and audit-policy impairment detections; this targeted observation does not validate every T1685 label in the full corpus.

## Build-level evidence and limitations

The v3 source audit parsed 2,229 YAML files (2,114 production, 99 experimental, 16 deprecated) with no parse errors. Deterministic source screens selected 1,513 production rules; nine hash-bound review holds left 1,504 pipeline inputs. The final dataset has 1,471 records (1,320 train, 70 validation, 81 test), all from one source and one `detection-engineering` task family. All difficulty labels are `unclassified`.

The 33 pipeline rejections comprise five evaluation-CVE overlaps, four cross-split CVE overlaps, 22 configured near-duplicate removals, one PII finding, and one prompt-injection-like string. There are zero exact duplicates and zero configured one-bit cross-split findings. The broader shadow check reports 80 cross-split SimHash candidate pairs at two or three bits and six same-corpus MinHash candidates; these are not human-adjudicated duplicate decisions. The local 13-gram evaluation check reports no matches across 277,950 indexed n-grams. These lexical and fingerprint screens cannot establish semantic independence.

The Qwen3.5-0.8B tokenizer at pinned revision `2fc06364715b967f1860aea9cf38778875588b17` measured 841,352 canonical-text train tokens (p50 634, p90 791, p95 907, p99 1,141, max 1,696); 30/1,320 train records exceed 1,024 tokens. These counts exclude training templates and packing overhead. The full manifest has 12 unsupported-absolute-claim warnings and zero secret redactions; neither is a comprehensive correctness or privacy determination.

The corpus remains single-source, endpoint-heavy, unclassified for difficulty, and not reviewed by a human. SPL and macro behavior were not validated. It is not ready for production deployment or high-confidence ATT&CK-supervised training. The 40-record AI sample review does not satisfy the manifest's 200-record human-review requirement and does not imply license approval.

## Reproduction

The pinned source build is recorded in `configs/dataset_splunk_detection_engineering_v3.yaml`. The review sample can be recreated with:

```bash
.venv/bin/python scripts/audit_dataset.py \
  --dataset data/processed/splunk-detection-engineering-v3 \
  --review-out data/processed/splunk-detection-engineering-v3/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
```

This report was generated by AI from the hash-bound sample, archive, source and pipeline evidence. It did not execute or deploy detections; no human or legal reviewer participated; no training or evaluation run occurred.
