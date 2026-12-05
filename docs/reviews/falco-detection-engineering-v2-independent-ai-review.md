# Falco detection-engineering v2 — independent AI review

**Status: AI review only; not human review, legal review, Falco runtime validation, or training approval.** I reviewed the bounded sample against the specified pinned Falco source and local reports. No rules were executed, no tests were run, and no dataset, report, config, or adapter was changed.

## Hash binding

| Artifact | SHA-256 |
|---|---|
| Review sample, `data/processed/falco-detection-engineering-v2/review_samples.jsonl` | `457a465b8d4f928ef36efc275a9dee4636279ba99058372faec08a44f7cb5a43` |
| Registered manifest, `data/manifests/falco-detection-engineering-v2/manifest.json` | `97cfa60f5b2c886604c3d2e4bd491b7fdf6d15726e453737b32cc7a80931336a` |
| Source audit, `docs/reports/falco-rules-source-audit-v2.json` | `e009e9357d2f4bb9b0ee18c52566839ec084f951089f02e395f41b29d4b31069` |
| Config, `configs/dataset_falco_detection_engineering_v2.yaml` | `8337cfa00cd027bf84385366e4313013e713ead38a721712b0c07dc865d685b0` |
| Pinned archive, `data/cache/archives/falco-rules-e7b066bf.tar.gz` | `9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268` |
| Token report, `docs/reports/falco-detection-engineering-v2-train-token-measurement.json` | `7fe9520eb8b342e1f2423dca7e3ee3ec02bbc7736e0f9bd0afa650364cba399b` |
| Falco/Splunk overlap report v3, `docs/reports/falco-splunk-cross-source-overlap-v3.json` | `5dbd7acb3f4185c590edc6a0c2188abea1051896aa6b84deadfe992265667562` |

The source is Falco Rules commit [`e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428`](https://github.com/falcosecurity/rules/tree/e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428). All **40** sample records matched their pinned YAML rule on source description, condition, output template, priority, maturity, tags, file-level requirements, direct macro/list references, source URL, revision, license and archive hash. This confirms extraction correspondence, not that a rule behaves correctly at runtime.

## Counts and prior v1 findings

The processed v2 pilot has **47 accepted records (43 train, 2 validation, 2 test)**. The review sample contains **40 records (36 train, 2 validation, 2 test)**; all have pending review fields and `human_reviewed: false`. The source audit reports 57 enabled stable/incubating candidates, 51 remaining after deterministic screens, then 48 after review holds. The screen counters are 4 common-TLD hostname, 2 IPv4 and 2 URL flags; the eight flags correspond to six net screen exclusions. Preparation then quarantined one near duplicate, leaving 47 accepted records. The audit’s accepted maturity mix is 19 stable and 28 incubating.

The three v1 findings are now registered as holds against the pinned revision and prior review hash `f9fc81ac3a9021a02901d01cdf272498ac8e79ab0f9e191afe43b26cd2096588`:

- **Launch Suspicious Network Tool on Host** — source description says “within containers” while the condition excludes containers.
- **Contact K8S API Server From Container** — unsupported ATT&CK mapping flagged in v1.
- **Unexpected UDP Traffic** — unsupported ATT&CK mapping flagged in v1.

All three are absent from both the v2 review sample and processed splits. The hold is an exclusion, not an upstream correction or a completed human/ATT&CK review.

## Improvements and remaining technical concerns

V2 improves the v1 cards by labeling engine and plugin requirements as declarations of the **selected Falco rule files**, not per-rule requirements. The cards now carry the file-scoped `0.57.0` engine version and `container 0.4.0` plugin version, plus direct macro/list references from the selected files. The 40 sampled dependency lists matched the pinned YAML. The wording correctly says definitions are not expanded and external/transitive dependencies may be missing. Keep the file-level scope: the records do not establish that every individual rule uses the container plugin. A rule description’s optional suggestion to correlate with `k8saudit` logs, for example, is not the same as a required plugin declaration.

Runtime readiness remains unverified. Conditions were not compiled, simulated or executed; macro/list values and exceptions are not expanded; kernel/driver, event-field, container metadata and deployment behavior are not checked. The cards’ generic matching-event caveat is appropriate, but they do not provide a validated alert-triage procedure. Prompts still ask for a behavior/configuration/triage explanation while responses mainly quote upstream descriptions, conditions and output templates, followed by dependency names and a generic warning. This is a source-reference task, not yet a grounded reasoning or operational troubleshooting example.

New findings in the reviewed sample:

- **DB program spawned process** (`falco_rules-22e161141da22a58`; `falco-incubating_rules.yaml:DB program spawned process`) carries `mitre_execution` with `T1190`. That technique is generally associated with Initial Access, so this pairing needs checking against a pinned ATT&CK matrix. Its condition detects a database-server child process; it does not establish SQL injection, which the source description gives as a possible context.
- **Run shell untrusted** (`falco_rules-b7d555f8612b17b2`) describes the behavior as “universally relevant to catch general RCE.” Its condition detects selected shell processes below configured non-shell parents, with many exceptions; it does not detect RCE generally. Keep coverage claims bounded to that behavior.
- **Backdoored library loaded into SSHD (CVE-2024-3094)** (`falco_rules-20b8ded276d9198a`) is conditioned on `open_read` of the named `liblzma` paths by `sshd`. This can be a useful indicator, but does not by itself prove a library was loaded or the CVE exploited. The upstream word “possible” and the card’s non-confirmation warning should be retained in any summary.
- **BPF Program Not Profiled** (`falco_rules-fa2e7a17e021ff44`) discusses BPF misuse “like Linux Kernel Module Injection,” but its condition is a BPF `PROG_LOAD` event, not a module-load condition. Do not paraphrase this as a module-injection detector; the BPF event can also fail, as the source description acknowledges.
- **Read ssh information** (`falco_rules-33f8db250fda103d`) contains the source typo “rule smatching.” It is not a technical behavior error, but a small source-cleanup issue carried into the card.

Tags remain explicitly marked unverified. The source audit confirms it did not validate ATT&CK mappings. The `DB program spawned process` pairing above is an additional review flag beyond the three v1 holds; other tags should not be treated as independently confirmed by this report.

## Deduplication, overlap, tokens, and privacy

The preparation manifest reports **0 exact duplicates and 1 near duplicate removed/quarantined** (`falco_rules-2e201f74a634b703`, `other_source: falco_rules`). The separate dataset audit reports **6 SimHash near-duplicate candidates** (threshold 3; not adjudicated) among 47 accepted records; it does not list pair IDs. The dataset-only cross-split report is empty, but these six candidates and the lack of pair-level adjudication leave residual duplicate risk.

The combined Falco/Splunk v3 report finds **0 exact cross-source duplicates and 0 near cross-source pairs/removals** (`near_duplicates_cross_source: 0`, MinHash `cross_source_pairs: 0`, candidate cap not hit). It also reports 163 near duplicates in global same-source dedup and 76 cross-split SimHash findings across the combined supplied corpora; the report provides no IDs to attribute those 76 findings. MinHash reports zero cross-split pairs, but it is a different approximate screen. The 76 findings therefore remain unadjudicated and should not be presented as a clean cross-split result. The configured 13-gram and exact CVE screens report no matches, with known limits for semantic or paraphrased overlap.

The token report covers 43 train records and **19,480 tokens**: mean 453.02, median 427, maximum 983; 7 records exceed 512 tokens and none exceeds 1,024. Counts use the pinned Qwen tokenizer, but exclude training-template overhead and packing, so the 983-token example has limited headroom.

The sample contains rule text and telemetry placeholders such as `%user.name`, `%proc.cmdline`, paths and container fields, not captured host logs, real credentials or personal records. Source/quality reports include literal, secret and email screens, and the manifest reports zero secrets redacted; these automated checks do not establish absence of all sensitive content. The rules describe defensive monitoring of credential access, persistence, container escape, process execution and network behavior; no exploit payloads or real target details were observed in this sample.

All sampled and accepted records are marked Apache-2.0 and retain the pinned source commit, file URL, archive hash and license/terms references. The license report permits training and redistribution subject to notices and license text; this is a source signal, not legal review. The source audit’s registry-path mismatch concerns an excluded deprecated file; the selected files match their registry paths.

## Recommendation

V2 is materially better grounded than v1 on provenance and file-level dependency context, and its three registered holds remove the previously flagged records. Keep the pilot experimental: resolve the new ATT&CK and coverage-claim flags, adjudicate the remaining SimHash candidates and combined cross-split findings, and obtain human technical/privacy review before training promotion. No human review, legal clearance, or runtime validation is claimed here.
