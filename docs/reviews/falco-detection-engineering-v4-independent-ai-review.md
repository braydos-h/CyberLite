# Falco detection-engineering v4 — independent AI review

**Status: independent AI review only. This is not human technical review, legal review, Falco runtime validation, or training approval.** I reviewed all 40 sampled rows and the pinned source artifacts. No dataset, source adapter, or configuration was changed, no Falco rules were executed, and no tests were run. The two new rule holds below are review recommendations only; they are not registered or applied in v4.

## Hash binding

| Artifact | SHA-256 |
|---|---|
| Review sample, `data/processed/falco-detection-engineering-v4/review_samples.jsonl` | `c2d36123b21fbcb82e90b08f21b7e7f30db65be08b4a820284c164867be58be1` |
| Registered manifest, `data/manifests/falco-detection-engineering-v4/manifest.json` | `6949a0f57fe3a7c8889bd1fffdce4ac8f7ad7d6f91cf79a420caad7fe66d7a78` |
| Source audit, `docs/reports/falco-rules-source-audit-v4.json` | `1263fb210a4e058f3de4971f8c4e190cfd4dcfe5ec87330e1be3e1449e4fb40a` |
| Build config, `configs/dataset_falco_detection_engineering_v4.yaml` | `d3f0c4d4c98d646a61d8d057761d0c211f15e31314c5a63abd296930db385562` |
| Pinned Falco source archive | `9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268` |
| Dataset audit, `docs/reports/falco-detection-engineering-v4-audit/audit.json` | `f1d02bf55c299cdeba748349a4a77a83c22c248074c47af2420aba618913cb7d` |
| Quality report, `data/manifests/falco-detection-engineering-v4/quality_report.json` | `2db508dce6ebcff39ab50b02a86f4c87bb8b95aabd89167fadf09548ebd8ed69` |
| Contamination report, `data/manifests/falco-detection-engineering-v4/contamination_report.json` | `556b9dcb6f7aced2e75f07e039b26d824bbe66307587b07d45dc319ddbc8711f` |
| License report, `data/manifests/falco-detection-engineering-v4/license_report.json` | `65c009c7e6511b15ae4115b24080b19f5f722ab1bd03989080f2105a75672f2a` |
| Train-token report, `docs/reports/falco-detection-engineering-v4-train-token-measurement.json` | `99f3651fcd5e457f58750daac20fcae1d5235476433d29d8051b00c059e6e36c` |
| Falco/Splunk overlap report v5, `docs/reports/falco-splunk-cross-source-overlap-v5.json` | `9e81cc0bbe1dfc67592f7ff0623964448446a99e60dab975fd2420d6686499d0` |

The pinned source is Falco Rules commit [`e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428`](https://github.com/falcosecurity/rules/tree/e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428), archive SHA-256 shown above.

## Sample, source correspondence, and accumulated holds

The sample has **40 rows: 37 train, 2 validation, 1 test**. All 40 rows are `automated-screened` and `human_reviewed: false`. I reconstructed the cards from the pinned archive using the configured normalizer. All **40/40** matched the normalized source prompt, response, task, URL, source, license, kind, and source-derived metadata, including the rule description, condition, output template, priority, maturity, upstream tags, selected-file requirements, direct macro/list references, revision, and archive digest. This establishes extraction correspondence, not correctness or runtime behavior.

The v4 config and source audit contain the nine accumulated hash-bound holds from the v1, v2, and v3 AI reviews. All nine are absent from the sample, accepted train/validation/test splits, and quarantine:

| Held rule | Reason code |
|---|---|
| `Launch Suspicious Network Tool on Host` | `source_description_condition_conflict` |
| `Contact K8S API Server From Container` | `unsupported_attack_mapping` |
| `Unexpected UDP Traffic` | `unsupported_attack_mapping` |
| `DB program spawned process` | `unsupported_attack_mapping` |
| `Run shell untrusted` | `source_description_overclaim` |
| `Backdoored library loaded into SSHD (CVE-2024-3094)` | `condition_claim_mismatch` |
| `BPF Program Not Profiled` | `source_scope_requires_bounded_interpretation` |
| `Network Connection outside Local Subnet` | `unsupported_attack_mapping` |
| `Packet socket created in container` | `source_scope_requires_bounded_interpretation` |

The source audit starts from **57** enabled stable/incubating candidates, with **51** remaining after deterministic screens and **42** after nine holds. Its separate `candidates_after_review_holds: 48` count is the 57 pre-screen candidates minus the nine holds; 42 is the post-screen eligible count. The adapter supplied 42 eligible records to the build; one near duplicate was quarantined, leaving **41 accepted records: 38 train, 2 validation, 1 test**.

## New rule-level holds

Two additional rules should be held from bounded training use until their ATT&CK tags are validated or corrected:

1. **`Create files below dev`** (`falco_rules-75cb81d929b55fad`; `falco-incubating_rules.yaml`) — **`unsupported_attack_mapping`**. The condition detects creation of a file under `/dev`, subject to process, path, and activity exceptions. The card carries `T1543`, Create or Modify System Process. MITRE defines T1543 around creating or modifying system-level processes such as services, daemons, or agents for repeatable execution; this event does not detect one of those operations. See [MITRE ATT&CK T1543](https://attack.mitre.org/techniques/T1543/). The source description's possible rootkit context does not substantiate this mapping by itself.

2. **`Program run with disallowed http proxy env`** (`falco_rules-f2f169c3ee9f21b3`; `falco-incubating_rules.yaml`) — **`unsupported_attack_mapping`**. The condition detects a spawned curl/wget process with `HTTP_PROXY` set and an allowlist exception. It carries `T1204`, User Execution, but it does not establish a user action or execution chain. MITRE describes T1204 as relying on specific user actions to gain execution; a process/environment observation alone does not establish that behavior. See [MITRE ATT&CK T1204](https://attack.mitre.org/techniques/T1204/). Keep the proxy-redirection risk as a possible context, and do not present the tag as validated.

Other mapping questions remain unverified rather than formal holds in this report. **`Disallowed SSH Connection Non Standard Port`** (`falco_rules-6cc4ed41912809e7`) carries `T1059`, while its condition only observes outbound SSH over configured non-standard TCP ports; the description says such traffic may be part of a reverse shell, but the rule does not test shell I/O. **`Create Symlink Over Sensitive Files`** (`falco_rules-28c04de756a9689c`) and **`Create Hardlink Over Sensitive Files`** (`falco_rules-94ffd8aa7121f0ee`) carry `T1555`, while their conditions detect link creation and do not themselves observe credential reads. The unexpanded sensitive-file lists could include credential stores; validate the mappings against those definitions before teaching them as confirmed behavior. These tags remain explicitly marked unverified in every card.

## File-scope requirements and technical usefulness

The cards correctly scope engine version `0.57.0` and container plugin `0.4.0` to the **selected rule files**, not to every rule. Direct macro/list references are named but not expanded. The card text warns that external/transitive dependencies may be missing and that a match is only a detection signal. This improves context but does not verify plugin compatibility, event fields, kernel/driver behavior, exceptions, or rule execution. No Falco runtime or event simulation was performed.

The corpus is useful as compact reference cards for source rule semantics and configuration names. The cards use one repeated prompt and primarily reproduce upstream description, condition, and output template. They do not give worked alert triage, expected event examples, validation steps, or deeper uncertainty handling. All records belong to one defensive detection task family; difficulty is unclassified. The v4 pilot therefore does not demonstrate broad detection-engineering reasoning or a balanced training mixture.

## Quality, duplication, overlap, length, privacy, and licensing

The registered manifest and dataset audit report **0 exact duplicates** and **1 near duplicate quarantined**. The post-build audit reports **4 SimHash near-duplicate candidates** among 41 accepted records (threshold 3; 9.76%), not adjudicated. The dataset's cross-split leakage list is empty, and the configured 13-gram evaluation-contamination check reports no matches; these checks do not detect all semantic or paraphrased overlap.

The combined Falco/Splunk v5 report reports **0 exact duplicates** and **0 cross-source near-duplicate pairs**. It also reports 76 combined cross-split near findings without record IDs, while its MinHash screen reports zero cross-split pairs. Those 76 findings remain unresolved and cannot be assigned to Falco from the report. The report's screens are approximate and do not establish semantic uniqueness or clean cross-split separation across the combined corpora.

The Qwen3.5-0.8B token report covers **38 train records / 16,808 tokens**: mean 442.32, median 425, p90 562, maximum 628; six records exceed 512 tokens and none exceeds 1,024. Counts use the pinned tokenizer revision and exclude training-template overhead and packing. They are length measurements, not quality or readiness evidence.

The sample contains static rule descriptions, expressions, and output placeholders, not captured host telemetry. I observed no actual credentials, personal data, or live target details. Some output templates expose fields such as `%proc.env`, `%proc.cmdline`, and `%user.name`; if populated with real events, those fields could carry secrets or personal information. In this sample they remain placeholders. The source audit's automated secret/PII screens and zero-secret-redaction count are useful checks but do not replace privacy review. The rules describe defensive monitoring; no operational exploit payloads were observed.

All accepted records are registered as Apache-2.0 and preserve the pinned source/revision and attribution data. The license report records training and redistribution as permitted with notices and license text, and advises against implying Falco/CNCF endorsement. This is repository evidence, not legal clearance. The license report also records human technical review and ATT&CK verification as pending; no record is marked human-reviewed or approved for the balanced master.

## Recommendation

Keep v4 research-only. Register and apply the two new holds before training consideration, validate the other mapping questions against the source-defined dependencies and a pinned ATT&CK matrix, adjudicate the four SimHash candidates and the un-attributed combined cross-split findings, and obtain independent human technical/privacy review. Runtime behavior and training readiness remain unestablished.

