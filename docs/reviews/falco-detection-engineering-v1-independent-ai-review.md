# Falco detection-engineering v1 — independent AI review

**Status: AI review only; not human review, legal review, Falco validation, or training approval.** Review is limited to the specified pinned source and artifacts. No rules were executed, no tests were run, and no corpus or configuration was changed.

## Hash binding

| Artifact | SHA-256 |
|---|---|
| Review sample, `data/processed/falco-detection-engineering-v1/review_samples.jsonl` | `03c163ef8f9f6a5bf3b1bac173134e51bad70cf4bf303e68678569f89267bb8c` |
| Manifest, `data/manifests/falco-detection-engineering-v1/manifest.json` | `82ca2aae6770fea4bd0021c354953b48c979585694837f695fff51dcfebffa5b` |
| Source audit, `docs/reports/falco-rules-source-audit-v1.json` | `f8f1ddbf5de5efbd8f6d81394ef1918a47d4a632dcac7f51fe9d744c8e7a139b` |
| Config, `configs/dataset_falco_detection_engineering_v1.yaml` | `9df97e07efdd7cadbfae15b9c25a7a37982138300b3d558d54aa5dfa89917aed` |
| Pinned source archive, `data/cache/archives/falco-rules-e7b066bf.tar.gz` | `9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268` |
| Falco/Splunk overlap report, `docs/reports/falco-splunk-cross-source-overlap-v1.json` | `a8552e0f5d54f60d99fe2a75a391a2c06508a608cd9032100377f6639238bcb7` |

The source is pinned to Falco Rules commit [`e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428`](https://github.com/falcosecurity/rules/tree/e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428). I matched all **40** records in the review sample to their rule in the pinned YAML. Source description, condition, output template, priority, maturity, tags, source URL, revision, license and archive hash matched for all 40. This establishes extraction correspondence, not runtime correctness.

## Scope, counts, and deduplication

The pilot contains **51 accepted records: 47 train, 2 validation, 2 test**. The review sample itself has **40 records (38 train, 2 test, no validation)**; all 40 still have pending, blank review fields and `human_reviewed: false`. The source audit reports 57 enabled stable/incubating policy candidates screened down to 51. Its literal-screen counters are 4 common-TLD hostname, 2 IPv4, and 2 URL flags; these sum to eight flags across six net excluded candidates. Preparation then accepted all 51 inputs with zero post-ingestion rejects.

The preparation manifest reports zero exact and zero near duplicates removed. The separate dataset audit and quality report report **5 near duplicates (9.8%)** among 51 records, while also reporting zero exact duplicates and zero cross-source duplicates. The distinction or discrepancy is unresolved; do not characterize the corpus as having zero near-duplicate candidates. The Falco/Splunk overlap report found **0 exact cross-source duplicates and 0 near cross-source pairs/removals** (`near_duplicates_cross_source: 0`, MinHash `cross_source_pairs: 0`, candidate cap not hit). That cross-source result does not settle the five within-Falco near-duplicate flags. The 13-gram contamination check reports no matched or removed records, but cannot detect conceptual or paraphrased overlap.

## Technical content and behavior

Cards mechanically quote the upstream description, condition, output, priority, maturity and tags, then append a common warning that macros/lists/runtime dependencies are unresolved and a matching event is not proof of malicious activity. The warning is sound. The prompt asks for an explanation of behavior, configuration dependencies and triage, but the response generally does not synthesize a triage workflow or enumerate the dependencies; it largely reproduces the source rule. This is useful as a compact source-reference task, but weak as a reviewed detection-engineering answer.

One clear source-content issue appears in **“Launch Suspicious Network Tool on Host”**: its description says tools are launched “within containers,” but its condition includes `not container` and the description itself calls it the host equivalent of the container rule. The card copies this mismatch verbatim. Correct or explicitly annotate that upstream wording before using it as a factual target. **“Contact K8S API Server From Container”** describes “non-profiled users,” while its visible condition filters container and user-known macros; since those macros are not expanded, the subject of the claim needs review rather than confident training. These examples show why source correspondence alone is not a correctness check.

The source audit selected only enabled stable/incubating rules: the 51 records comprise 21 stable and 30 incubating rules. Upstream guidance describes stable rules as expert-evaluated and included in the Falco release package; incubating rules are separately installed and more use-case-specific. Maturity is upstream guidance, not a guarantee for local environments or independent CyberLite validation. The sample has 18 stable and 22 incubating cards. None of the 40 has a calibrated difficulty, and none is human-reviewed.

The 40 cards preserve the source tag strings exactly and explicitly label them unverified. They should remain unverified: two apparent ATT&CK consistency flags are `mitre_discovery` paired with `T1565` on “Contact K8S API Server From Container,” and `mitre_exfiltration` paired with `TA0011` on “Unexpected UDP Traffic.” Validate both against a pinned ATT&CK matrix before representing them as correct mappings; this review did not perform a full ATT&CK mapping audit.

## Runtime and privacy limits

Both included source rule files declare `required_engine_version: 0.57.0`; that version requirement is not carried into individual cards. The rules also refer to file-level macros/lists and exception profiles (for example `user_known_*`, `*_procs`, `container`, and Kubernetes-related names). The selected files do not include those definitions in each record. Runtime behavior depends on Falco engine/driver support, available event fields and container metadata, rule loading, and local tuning. The card disclaimer signals these gaps but does not make records operationally self-contained. No rule compilation, event simulation, or condition execution was performed.

The cards contain source rule logic and telemetry placeholders such as `%user.name`, `%proc.cmdline`, file paths and container fields, not captured host logs or real credentials. The source audit screened literals and secret/email patterns; its recorded rejections are literal URL/host/IP indicators. That is a useful filter, not a complete privacy or secret review. The rules discuss sensitive paths and defensive behaviors such as credential-file access, process injection, container escape and data exfiltration; do not add real event logs or credentials to future examples.

## Provenance and licensing

All sample records identify Apache-2.0, the Falco Authors, the pinned commit, source file URL, pinned archive hash and license/terms URLs. The pinned repository `CONTRIBUTING.md` says rules are licensed Apache 2.0, and the source audit verified the root license file. CyberLite’s license report classifies training, research, commercial use and redistribution as permitted subject to Apache notices/license text and change attribution. Preserve those notices and provenance on any export. This is not legal advice or a legal review of downstream dataset/model redistribution.

The source audit notes a registry path mismatch for an excluded deprecated file; the two selected files and all sampled record URLs map to the pinned `rules/` paths. That mismatch does not affect these records, but it should remain visible in source-audit records.

## Recommendation

Keep this as an **experimental source-derived pilot**, not as independently validated training material. Before promoting records, reconcile the near-duplicate reports, correct or quarantine the host-rule description mismatch, validate ATT&CK tags against a pinned matrix, add the 0.57.0 runtime requirement and relevant macro/list context, and obtain separate human technical and privacy review. Do not mark the human-review requirement complete based on this AI assessment.
