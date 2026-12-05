# Falco detection-engineering v6 — independent AI review

**Review status: AI-only. This is not human technical review, legal review, Falco runtime validation, or training approval.** I reviewed all 38 accepted records against the pinned Falco archive and the hash-bound v1-v5 review holds. I did not modify data or configuration, run tests, or execute Falco rules.

## Hash binding

| Artifact | SHA-256 |
|---|---|
| Review sample, `data/processed/falco-detection-engineering-v6/review_samples.jsonl` | `74195ec01d1be7cc32c3f6b4a83fed071e6177e42a39046db16b62da95c05278` |
| Registered manifest, `data/manifests/falco-detection-engineering-v6/manifest.json` | `ca6aa572ebdbe610497c0278929428548de0c2a43a73bd040df467d4150f6ad5` |
| Source audit, `docs/reports/falco-rules-source-audit-v6.json` | `f78a10b4367bd76a9d3a32867f1d7ec3085aa1e33e9887eced86551fdd7b2d75` |
| Build config, `configs/dataset_falco_detection_engineering_v6.yaml` | `18a94287b85fbef22b5df0f7de0e63197869aec1886878b3581d114b4a622dd0` |
| Pinned Falco archive, `data/cache/archives/falco-rules-e7b066bf.tar.gz` | `9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268` |
| Dataset audit/quality report, `docs/reports/falco-detection-engineering-v6-audit/audit.json` | `c7c013972450db0cc2a7d72a8c31702224ca22386d81789474dd3bb478154e0d` |
| Train-token report, `docs/reports/falco-detection-engineering-v6-train-token-measurement.json` | `627d4d381d744fec5fe25a448ebe1c8bff08de49c6674e78ae3877cd9984d1c6` |
| Contamination report, `docs/reports/falco-detection-engineering-v6-audit/contamination_report.json` | `a7b6a6ac6c7b397e537872dc572bdbe2db199fcd6497976da364bd37c1a6db58` |
| License report, `docs/reports/falco-detection-engineering-v6-audit/license_report.json` | `417cf8b92b0ff1b75fa91f43968632d2b699000cd2034c7fd84c37ec85b80f2f` |
| Existing overlap report v6, `docs/reports/falco-splunk-cross-source-overlap-v6.json` | `bd9f87a87f6d33400622774b26e45c26ce137d4092a358909b7c28e50a14d1c1` |

The source is Falco Rules commit [`e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428`](https://github.com/falcosecurity/rules/tree/e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428). The v6 config binds the preceding reviews by hashes: v1 `f9fc81ac3a9021a02901d01cdf272498ac8e79ab0f9e191afe43b26cd2096588`, v2 `1a71539c69e47e806c34140c3aa08593cee8f1ae514331767c7434a6260a6b5f`, v3 `955f71471cd2a56ad3254b2178215e7107a76b7f2e11d8770f0d40ce7b529307`, v4 `e79aa40c1f0f59ad3c65ddffe177af23f317029c60402676746d9cb5c2f795d3`, and v5 `3f58c39e226da92a5b5ea64d8da3828d7812bbc7a9380b581b86c29a1e3e38a1`.

## Counts, source grounding, and accumulated holds

The review sample contains **38 records: 35 train, 2 validation, 1 test**. It is the full accepted set: sample IDs equal the union of train, validation, and test. All rows are `automated-screened` and `human_reviewed: false`.

Using the configured normalizer against the pinned archive produced 39 candidates before near-duplicate removal. All **38/38 accepted records** and **38/38 sample rows** match the normalized source record on prompt, response, task, URL, source, license, kind, and normalized source metadata. This includes the source description, condition, output, priority, maturity, tags, selected-file requirements, direct macro/list references, revision, and archive digest. This confirms extraction correspondence, not operational correctness.

The source audit records **57** enabled stable/incubating candidates, **51** remaining after deterministic screens, and **39** after the twelve review holds. The separate `candidates_after_review_holds: 45` is the pre-screen count (57 minus 12). The build receives 39 records, then quarantines one near duplicate, leaving **38 accepted records**.

All twelve hash-bound holds from v1-v5 are absent from the review sample, accepted splits, and quarantine:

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
| `falco-incubating_rules.yaml:Launch Package Management Process in Container` | `unsupported_attack_mapping` |

The v5 hold on `Launch Package Management Process in Container` removes the only new high-confidence issue found in the previous review. V6 contains the same accepted record content as v5 minus that rule; the remaining 38 accepted records are unchanged.

## New high-confidence technical findings

**None found in the 38 accepted records.** The source-derived descriptions and conditions matched the pinned source, and the three prior v4-v5 high-confidence hold recommendations are now excluded. This is a bounded static review, not exhaustive runtime validation or independent validation of all remaining upstream ATT&CK tags.

## Runtime, quality, contamination, licensing, and limits

The cards correctly label engine `0.57.0` and container plugin `0.4.0` as declarations for the **selected rule files**, not per-rule requirements. Direct macro/list references are included but not expanded; external or transitive dependencies may be missing. Conditions, event fields, plugins, exceptions, kernel/driver behavior, and runtime semantics were not executed or validated.

The manifest reports **0 exact duplicates** and **1 near duplicate removed/quarantined**. The audit reports **3 SimHash near-duplicate candidates** among 38 accepted records (threshold 3; 7.89%), not adjudicated. Within-dataset cross-split leakage is empty. The configured 13-gram screen reports zero findings/removals; this is not a semantic or paraphrase-contamination guarantee.

The pinned Qwen3.5-0.8B train-token report covers **35 train records / 15,568 tokens**: mean 444.8, median 425, p90 562, maximum 628. Six records exceed 512 tokens and none exceeds 1,024. It excludes training-template overhead and packing; token length is not a quality measure.

The existing `falco-splunk-cross-source-overlap-v6.json` is not bound to v6: its inputs are Falco v4 and Splunk v10 split hashes. It therefore provides no v6 cross-source overlap result. It reports zero cross-source exact/near pairs for those older inputs, alongside 76 unresolved combined cross-split near findings with no record IDs; those findings cannot be attributed to v6.

The sample contains static rule descriptions, expressions, and output templates, not captured host events. I observed no real credentials, personal records, live targets, or operational exploit payloads. Placeholders such as `%user.name`, `%proc.cmdline`, and file paths could contain sensitive values if populated from real telemetry; they remain placeholders here. Automated secret/PII checks and zero redactions do not replace privacy review.

All 38 accepted records are registered Apache-2.0 with pinned source provenance and attribution metadata. The license report records training and redistribution as permitted with notices and license text, while warning against implying Falco/CNCF endorsement. This is repository evidence, not legal clearance. Manual technical review remains pending: **0 records have human review** and none is approved for the balanced master.

