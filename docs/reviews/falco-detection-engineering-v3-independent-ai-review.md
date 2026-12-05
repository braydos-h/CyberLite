# Falco detection-engineering v3 — independent AI review

**Review status: AI-only, source-bounded review. This is not human technical review, legal review, Falco runtime validation, or training approval.** I did not modify the dataset, configuration, source adapter, or reports, and did not run tests or execute Falco rules.

## Hash binding and scope

The findings below bind to these exact artifacts:

| Artifact | SHA-256 |
|---|---|
| 40-record review sample, `data/processed/falco-detection-engineering-v3/review_samples.jsonl` | `f96903eb2b8d28c1d9017be2fe9401af5ed0a5bcae91aafc775292cb364e0cc2` |
| Registered manifest, `data/manifests/falco-detection-engineering-v3/manifest.json` | `917ea39507213d9ba742e62f4441f8aa1bd072d4968fd92673178fbf06577052` |
| Source audit, `docs/reports/falco-rules-source-audit-v3.json` | `f11df61efd86931daf324edb90ef55dbaf27850324a1c155df5eba513d57adeb` |
| Dataset config, `configs/dataset_falco_detection_engineering_v3.yaml` | `8b1f7723a4763ad967cae0f12e2d9878f34d9f32e462298764d0c013333de3b2` |
| Train-token report, `docs/reports/falco-detection-engineering-v3-train-token-measurement.json` | `b94ce432031ab366a224c1e7ec67b3c0a6f0d1dbc6c8c1b357ea0af598cdd48f` |
| Pinned source archive, `data/cache/archives/falco-rules-e7b066bf.tar.gz` | `9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268` |
| Falco/Splunk overlap report v4, `docs/reports/falco-splunk-cross-source-overlap-v4.json` | `c0b45d7c647f2ad926465ec09161183b0e29b7575dcb912b0bf7844d26feb122` |

The source is Falco Rules commit [`e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428`](https://github.com/falcosecurity/rules/tree/e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428). I compared the sampled cards with the selected YAML files in the pinned archive. All **40/40** sampled cards match their source rule's description, condition, output template, priority, maturity, tags, selected-file requirements, direct macro/list references, source URL, revision, license, and archive digest. This is extraction correspondence, not runtime correctness.

## Counts and accumulated holds

The source audit reports **57** enabled stable/incubating candidates, **51** after deterministic screens, and **44** after seven registered review holds. The build accepted **43** records after one near-duplicate was quarantined: **40 train, 2 validation, 1 test**. The AI review sample contains **40 records: 37 train, 2 validation, 1 test**. Every sample row remains pending review with `human_reviewed: false`; the manifest reports zero human-reviewed records.

All seven hash-bound v1/v2 holds are absent from the review sample and accepted train, validation, and test splits:

| Held source rule | Reason code |
|---|---|
| `falco-incubating_rules.yaml:Launch Suspicious Network Tool on Host` | `source_description_condition_conflict` |
| `falco_rules.yaml:Contact K8S API Server From Container` | `unsupported_attack_mapping` |
| `falco-incubating_rules.yaml:Unexpected UDP Traffic` | `unsupported_attack_mapping` |
| `falco-incubating_rules.yaml:DB program spawned process` | `unsupported_attack_mapping` |
| `falco_rules.yaml:Run shell untrusted` | `source_description_overclaim` |
| `falco-incubating_rules.yaml:Backdoored library loaded into SSHD (CVE-2024-3094)` | `condition_claim_mismatch` |
| `falco-incubating_rules.yaml:BPF Program Not Profiled` | `source_scope_requires_bounded_interpretation` |

The three v1 findings and four v2 findings are thus removed from this build. This confirms the exclusion rules are applied to this pinned source version; it does not mean upstream content or ATT&CK mappings were corrected or fully validated.

## File scope, runtime context, and technical usefulness

V3 retains the v2 scope clarification: engine version `0.57.0` and container plugin `0.4.0` are declarations for the **selected rule files**, not per-rule requirements. It lists direct macro/list references and explicitly says that definitions are not expanded and external or transitive dependencies may be missing. These fields matched the selected YAML in the sample. The cards do not validate that selected versions work with every rule, resolve runtime fields, test exceptions, or prove a rule fires on the stated event. No Falco engine, kernel driver, plugin, or event stream was exercised.

Cards are useful as compact source-reference material: they preserve the rule condition and output placeholders, name unexpanded configuration dependencies, retain provenance, and warn that a match is not confirmation of malicious activity. Their stated prompt asks for intent, configuration checks, and triage, but the answer is predominantly a source excerpt plus generic caveats. It does not provide a worked alert investigation, test steps, or calibrated uncertainty beyond the non-confirmation warning. All records are one source-derived task family, and difficulty is unclassified; this pilot alone does not establish broad detection-engineering reasoning coverage.

## New rule-level holds

Two new review holds are warranted for bounded training use. They concern interpretation of upstream content; they do not allege a source extraction mismatch.

1. **`Network Connection outside Local Subnet`** (`falco_rules-921534481900e683`; `falco-incubating_rules.yaml`) — **`unsupported_attack_mapping`**. The condition checks inbound/outbound traffic from a container, selected Kubernetes namespaces, and a destination outside a configured local subnet. That is a network-boundary signal; it does not by itself detect network-service enumeration. The upstream `mitre_discovery,T1046` tag should be checked or removed before presenting it as a supported mapping. MITRE describes T1046 as Network Service Discovery: [MITRE ATT&CK T1046](https://attack.mitre.org/techniques/T1046/). Preserve the rule's actual boundary condition in any summary.

2. **`Packet socket created in container`** (`falco_rules-d8ceebd406e74ed2`; `falco_rules.yaml`) — **`source_scope_requires_bounded_interpretation`**. The condition detects a container socket event whose domain contains `AF_PACKET`, subject to a process allowlist. The upstream description says packet sockets “could be used” for ARP spoofing and privilege escalation and cites CVE-2020-14386. The cited CVE concerns Linux kernel AF_PACKET memory corruption, but this generic socket-creation condition does not test kernel version, vulnerable behavior, or exploitation. NVD describes the issue as Linux-kernel memory corruption in AF_PACKET: [NVD CVE-2020-14386](https://nvd.nist.gov/vuln/detail/CVE-2020-14386). Keep the upstream possibility language and explicitly say this rule is not a CVE-specific or exploit detector.

The remaining sampled ATT&CK tags also remain upstream-provided and unverified. The overlap report and source audit do not independently validate mappings.

## Provenance, privacy, licensing, duplication, and length

Source provenance is strong for a small pilot: the cards identify the pinned revision, source file URL, upstream rule ID, archive digest, Apache-2.0 license, and transformation. The source audit confirms Apache-2.0 metadata for selected files; the license report records attribution/notices and license-text obligations and marks the source as permitted for training and redistribution. These are repository evidence and registry judgments, not legal clearance.

The sample contains static rule descriptions, expressions, and output templates with placeholders such as `%user.name`, `%proc.cmdline`, and network or filesystem fields. I observed no captured host logs, real credentials, personal data, live target details, or operational exploit payloads. Paths and rule names mention sensitive files and defensive monitoring behaviors, but are source indicators rather than collected user data. Automated secret/PII screens and the manifest's zero-secret-redaction count do not prove complete privacy review.

The preparation manifest reports **0 exact duplicates** and **1 near duplicate quarantined**. The dataset audit reports **5 SimHash near-duplicate candidates** among 43 accepted records (threshold 3; 11.63%); those candidate pairs are not adjudicated. The dataset's reported cross-split leakage list is empty. In the combined Falco/Splunk v4 report, exact cross-source duplicates and near cross-source candidate pairs are both zero. The same combined report has **76 cross-split near findings** without IDs to attribute them, while its MinHash screen reports zero cross-split candidate pairs. Treat those combined findings as unresolved and do not describe the combined corpus as having a clean cross-split result. These approximate screens cannot establish semantic uniqueness.

The Qwen3.5-0.8B tokenizer report measures **40 train records / 17,674 tokens**: mean 441.85, median 425, p90 556, maximum 628; six records exceed 512 tokens and none exceed 1,024. It excludes template overhead and packing, and measures length rather than quality. The source audit's lexical contamination screens report no matched evaluation records, with stated limits for paraphrase and conceptual overlap.

## Recommendation

Keep this pilot research-only. Register the two new holds above, preserve file-level requirement wording, adjudicate the five dataset SimHash candidates and the un-attributed combined cross-split findings, and seek independent human technical/privacy review. Improve the task design with evidence-based triage and configuration scenarios before treating these source-derived cards as reasoning examples. Training readiness and runtime behavior remain unestablished.

