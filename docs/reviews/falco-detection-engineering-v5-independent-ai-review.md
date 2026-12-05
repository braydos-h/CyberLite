# Falco detection-engineering v5 — independent AI review

**Review status: AI-only review. This is not human technical review, legal review, Falco runtime validation, or training approval.** I reviewed the complete 39-record accepted collection and compared it with the pinned Falco source. I did not modify dataset files or configuration, run tests, or execute Falco rules.

## Hash binding

| Artifact | SHA-256 |
|---|---|
| Review sample, `data/processed/falco-detection-engineering-v5/review_samples.jsonl` | `773fa11786278cf104e7d719bb07b100e7a86947dd665e47b0b3bc9549772528` |
| Registered manifest, `data/manifests/falco-detection-engineering-v5/manifest.json` | `ff270e2835136ecf669fe876e141deecfffc54e8f02de10190ece01b37bb185c` |
| Source audit, `docs/reports/falco-rules-source-audit-v5.json` | `3b17ca76d627ffeba20524cd04c90b3ad3423308199ca5317a11f844f14384c4` |
| Build config, `configs/dataset_falco_detection_engineering_v5.yaml` | `e5d3042227323f78ca76c84814949bcfd05b173279643e6ebf4245868886ff6a` |
| Pinned archive, `data/cache/archives/falco-rules-e7b066bf.tar.gz` | `9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268` |
| Dataset audit, `data/processed/falco-detection-engineering-v5/audit.json` | `f8ce733546b8c7043f7e5957c79dfb8749923dfba6faee6cac5ef69688ce9c48` |
| Contamination report, `data/processed/falco-detection-engineering-v5/contamination_report.json` | `5db172d7258029ec84212aa687e1e2b7055453ac971c32701c28af0948ab7fbb` |
| License report, `data/processed/falco-detection-engineering-v5/license_report.json` | `76c87d2bdb777da208c478416033f810e4d9d31334f1e7db1164a453299b275f` |
| Existing Falco/Splunk overlap report v5, `docs/reports/falco-splunk-cross-source-overlap-v5.json` | `9e81cc0bbe1dfc67592f7ff0623964448446a99e60dab975fd2420d6686499d0` |

The pinned source is Falco Rules commit [`e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428`](https://github.com/falcosecurity/rules/tree/e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428). The v5 config also binds the four earlier reviews by report hashes: v1 `f9fc81ac3a9021a02901d01cdf272498ac8e79ab0f9e191afe43b26cd2096588`, v2 `1a71539c69e47e806c34140c3aa08593cee8f1ae514331767c7434a6260a6b5f`, v3 `955f71471cd2a56ad3254b2178215e7107a76b7f2e11d8770f0d40ce7b529307`, and v4 `e79aa40c1f0f59ad3c65ddffe177af23f317029c60402676746d9cb5c2f795d3`.

## Record counts, source grounding, and prior holds

The sample has **39 records: 36 train, 2 validation, 1 test**. It covers the full accepted split set; all 39 sample IDs equal the union of the three accepted splits. Every row is `automated-screened` and `human_reviewed: false`.

I reconstructed candidate cards using the configured normalizer and the pinned archive. It generated 40 eligible source records before the build's near-duplicate removal. All **39/39 accepted records** and **39/39 sample rows** match their reconstructed source record on prompt, response, task, source URL, source, license, kind, and all normalized source metadata. The response text matches each rule's source description, condition, output template, priority, maturity, tags, selected-file requirements, and direct macro/list references. This is extraction and provenance evidence, not proof of rule correctness or runtime behavior.

The source audit reports **57** enabled stable/incubating candidates, **51** after deterministic screens, and **40** after eleven review holds. Its `candidates_after_review_holds: 46` is the pre-screen count (57 minus 11); the post-screen accepted candidate count is 40. The preparation manifest records **40 input records, 39 accepted records**, and one rejected near duplicate.

All eleven report-hash-bound v1-v4 holds are absent from the review sample, accepted train/validation/test splits, and quarantine:

| Held rule | Reason code |
|---|---|
| `falco-incubating_rules.yaml:Launch Suspicious Network Tool on Host` | `source_description_condition_conflict` |
| `falco_rules.yaml:Contact K8S API Server From Container` | `unsupported_attack_mapping` |
| `falco-incubating_rules.yaml:Unexpected UDP Traffic` | `unsupported_attack_mapping` |
| `falco-incubating_rules.yaml:DB program spawned process` | `unsupported_attack_mapping` |
| `falco_rules.yaml:Run shell untrusted` | `source_description_overclaim` |
| `falco-incubating_rules.yaml:Backdoored library loaded into SSHD (CVE-2024-3094)` | `condition_claim_mismatch` |
| `falco-incubating_rules.yaml:BPF Program Not Profiled` | `source_scope_requires_bounded_interpretation` |
| `falco-incubating_rules.yaml:Network Connection outside Local Subnet` | `unsupported_attack_mapping` |
| `falco_rules.yaml:Packet socket created in container` | `source_scope_requires_bounded_interpretation` |
| `falco-incubating_rules.yaml:Create files below dev` | `unsupported_attack_mapping` |
| `falco-incubating_rules.yaml:Program run with disallowed http proxy env` | `unsupported_attack_mapping` |

The v5 config applies those eleven holds and cites the exact v1-v4 review hashes. This confirms those exclusions for the selected pinned source files. It does not correct upstream content or validate all remaining ATT&CK tags.

## New high-confidence issue

One additional rule in the accepted collection should be held from bounded training use until its ATT&CK mapping is validated or corrected:

- **`Launch Package Management Process in Container`** (`falco_rules-4520ea4c9622963c`; `falco-incubating_rules.yaml`) — **`unsupported_attack_mapping`**. The rule is tagged `T1505` (Server Software Component). Its description and condition cover a package-management process launched in a container with exceptions; they do not establish use or modification of an extensible server component, nor persistence through such a component. MITRE defines T1505 as abusing server extensibility features to establish persistent access: [MITRE ATT&CK T1505](https://attack.mitre.org/techniques/T1505/). Keep the observed package-manager behavior but do not present T1505 as supported without further evidence. This hold is a recommendation in this AI report only; it is not in the v5 config and was not applied to the data.

No other new high-confidence source-description/condition mismatch was found in the bounded 39-record review. This does not constitute exhaustive validation of every rule's operational semantics.

## Lower-confidence concerns

- **`Disallowed SSH Connection Non Standard Port`** (`falco_rules-6cc4ed41912809e7`), **`Launch Suspicious Network Tool in Container`** (`falco_rules-3c81be3c7e461455`), and **`System procs network activity`** (`falco_rules-e65e3f4e1ff58936`) carry `T1059`. Their conditions observe an outbound SSH connection, network-tool process creation, or network activity by selected processes; they do not directly establish command-interpreter abuse. The descriptions provide possible shell or reverse-shell context for some cases, so I leave these as mapping-review questions rather than high-confidence holds.
- **`Create Symlink Over Sensitive Files`** (`falco_rules-28c04de756a9689c`) and **`Create Hardlink Over Sensitive Files`** (`falco_rules-94ffd8aa7121f0ee`) carry `T1555`; their conditions observe link creation rather than credential reads. The unexpanded sensitive-file lists may include credential stores, so validate the mappings against those list definitions before treating them as confirmed.
- **`Read ssh information`** still includes the upstream wording typo “rule smatching.” It does not change the observed behavior but should be cleaned in a reviewed derivative rather than silently taught as correct source prose.

All ATT&CK tags remain marked as upstream and not independently verified in the cards and source audit.

## Runtime context, quality, overlap, and token lengths

Selected files declare engine version `0.57.0` and container plugin `0.4.0`. Cards correctly state that these are **selected-file** requirements, not per-rule requirements. Direct macro and list references are included but not expanded; external or transitive dependencies may be missing. Falco expressions, fields, exclusions, plugins, and event behavior were not executed or validated.

The manifest reports **0 exact duplicates** and **1 near duplicate removed/quarantined** (`falco_rules-2e201f74a634b703`). The separate dataset audit reports **3 SimHash near-duplicate candidates** among 39 accepted records (threshold 3; 7.69%), not adjudicated. Its within-dataset cross-split leakage list is empty. The configured 13-gram evaluation screen reports zero matches/removals and the exact-CVE screen reports zero; these do not detect conceptual or paraphrased overlap.

There is no v5-specific Falco/Splunk overlap report in the inspected artifacts. The available `falco-splunk-cross-source-overlap-v5.json` is bound to Falco **v4** split hashes and Splunk v9, so it cannot establish v5 cross-source overlap. That older report reports zero cross-source exact/near pairs but also 76 combined cross-split near findings without record IDs; its MinHash screen reports zero cross-split pairs. The 76 are unresolved for the combined v4/Splunk inputs and do not describe v5.

The manifest contains Qwen3.5-0.8B length metrics for **39 accepted records**: mean 444 tokens, median 427, p90 562, maximum 628; six records exceed 512 and none exceed 1,024. These are corpus-wide manifest counts, not a standalone train-only token report. Template overhead and packing are excluded; length does not measure quality.

The sample is static rule text and output templates, not captured event logs. I observed no actual credentials, personal records, live target details, or operational exploit payloads. Outputs include placeholders for user names, command lines, file paths, and process ancestry, which can expose sensitive values when populated with real telemetry; no values are present here. Automated secret/PII screening and zero secret-redaction counts do not replace privacy review.

Accepted records are marked Apache-2.0 with pinned source and attribution metadata. The license report records training and redistribution as permitted with notices and license text, and says not to imply Falco/CNCF endorsement. This is repository evidence, not legal clearance. Human review remains incomplete: the audit reports **0 human-reviewed records**, and the license report says no record is approved for the balanced master.

## Recommendation and limits

Keep v5 research-only. Add the package-management rule to the review-hold registry before any training promotion; validate the lower-confidence ATT&CK mappings; produce a v5-specific overlap report; adjudicate the three SimHash candidates; and obtain human technical/privacy review. No Falco runtime validation, legal clearance, or training readiness is claimed.

