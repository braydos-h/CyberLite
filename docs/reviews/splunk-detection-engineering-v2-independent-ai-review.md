# Splunk Detection Engineering v2: Independent AI Review

**Review date:** 2026-12-05  
**Review type:** Independent AI technical review; not human review, legal advice, or training approval.

## Scope and decision

I reviewed the deterministic 40-record sample from the train, validation, and test splits, the pinned source audit and archive, the adapter, and the build reports. The sample is grounded in its pinned upstream YAML and the v2 wording correctly marks ATT&CK tags as upstream and unverified and qualifies upstream statements that no false positives are known.

This review does **not** clear the corpus for high-confidence ATT&CK-labelled training. Spot checks found plausible unsupported or overly specific mappings, and the full collection remains single-source, entirely unclassified for difficulty, and pending human review. Preserve the current mapping caveats; add targeted review holds or remove the affected ATT&CK labels from training targets until independent review resolves them. The quoted searches are for defensive interpretation only: none were executed or syntax-validated.

## Hash-bound artifacts

Hashes below identify the artifacts reviewed. The final registered manifest and processed-side manifest are both listed because they serve different audit purposes.

| Artifact | SHA-256 |
|---|---|
| `data/processed/splunk-detection-engineering-v2/review_samples.jsonl` | `f039918d47f709e169e4d8f1aa2e0cd0d8bb7f67eb172e08a54667aca36a0963` |
| `data/manifests/splunk-detection-engineering-v2/manifest.json` (final registered manifest) | `887befb7f2b3e7d017e52e37ac3d302621a8dcee58a78364a0ee3414fc46873b` |
| `data/processed/splunk-detection-engineering-v2/manifest.json` | `6441974b99b121bf4a575129d8ec00232d722b6a24fcaf7f3bd4559ed1839c82` |
| `data/processed/splunk-detection-engineering-v2/train.jsonl` | `70b134740e56d4c08bbac3b73ca2f6cd9eb3b1787044ecd26845f010b36b74cf` |
| `data/processed/splunk-detection-engineering-v2/validation.jsonl` | `135a041026012748444fb496de3031f0cda4e1cd65c8141f622d37109d6014c1` |
| `data/processed/splunk-detection-engineering-v2/test.jsonl` | `69bed8bc42238b66dba9f9108ef527f01354465294e76140cf66731a34766e57` |
| `docs/reports/splunk-security-content-source-audit-v2.json` | `8c28a76441579608027f3580036c735d74c8e43c5cba404696c990953a336ec0` |
| Pinned source archive, `data/cache/archives/splunk-security-content-689e177.tar.gz` | `c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e` |
| `data/manifests/splunk-detection-engineering-v2/quality_report.json` | `2c63d76e1b38d3b05432c153eef0a548a6ac6ccf3a2b11d8d42698c31f474dc2` |
| `data/manifests/splunk-detection-engineering-v2/contamination_report.json` | `5cf3da02e9bb698424a29cd5f39c490ed9d3287a39599bd75da5f24bd310f757` |
| `data/manifests/splunk-detection-engineering-v2/license_report.json` | `2dcc27eddc248f8c7e5f8e01aab2fdcfcf316e5d91429e613b3bdb234b98dc35` |
| `configs/dataset_splunk_detection_engineering_v2.yaml` | `53bdfed4bb00684ce365f662b57caabe512f4e40e26cfbdc8b9fe32bbdab84d6` |
| `cyberlite/data/sources.py` | `b4caf481d3cee250cb5da7706dfd44e15082614f4fc72289c7b49b313b4368ad` |
| Retained source `LICENSE` copy | `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4` |

The dataset version in the final manifest is `cyberlite-data-2.0.0-d7d927c2e175`. The source is pinned to Splunk Security Content commit `689e177da0c31da9154b51d3dbdd2af40462a03c`.

## Methods

- Parsed all 40 sample records (32 train, 6 test, 2 validation) and compared each against its corresponding YAML file in the extracted archive whose hash matches the pinned archive. Under whitespace normalization, the rule ID, name, purpose, search excerpt, implementation guidance, false-positive note, ATT&CK tags, data sources, and parsed macro references matched for all 40.
- Confirmed that each sample record is present in its current accepted split and matches that split record outside the review annotation.
- Checked the current adapter and config. `card_text_version: 2` is explicit in the config, and all 40 sampled records carry `generation_method: deterministic-splunk-production-detection-card-v2`.
- Checked for the revised ATT&CK and false-positive caveats in all 40 responses; both appear in every record. All 40 remain `automated-screened`, `human_reviewed: false`, and pending review.
- Checked all accepted v2 splits for the four v1-held CyberLite record IDs. None is present: `splunk_security_content-45e2f1c68c39b0bd`, `splunk_security_content-a7423979f0578a2e`, `splunk_security_content-aa5a6b2f99cf829c`, and `splunk_security_content-a7ed0a0979dbaa50`.
- Reviewed the response and query presentation and used a static text scan for obvious search-time action operators and simple credential/PII patterns. No search was run. The scan cannot establish SPL validity, macro behavior, or absence of all sensitive data.
- Spot-checked candidate ATT&CK mappings against the current official MITRE ATT&CK technique pages listed below. The Splunk source audit does not pin an ATT&CK revision, and this was not a complete mapping review.

## Findings

### Resolved in this rebuild

- The previous sample's generation-method version mismatch is resolved: the source config explicitly sets card text version 2, and all 40 sampled records report the v2 deterministic generation method.
- The four v1-held records are absent from every v2 accepted split. The v2 source audit records four applied review-hold exclusions for unsupported mappings.
- The response now says ATT&CK tags are source-provided and not independently verified. It also states that an upstream “no false positives identified” status does not guarantee zero false positives and calls for local validation and tuning. This is a material improvement in attribution and uncertainty handling.

### Technical mapping concerns

The v2 caveat is accurate, but a caveat does not make a weak label a reliable target. The following sampled records need source-level mapping review before their tags are taught or evaluated as correct labels:

- `splunk_security_content-04df7cdf2ac50840` and `splunk_security_content-ad9041f66aab4833`: each detects weak-password-policy alerts but carries `T1110` (Brute Force). MITRE defines T1110 around repetitive credential guessing or related brute-force behavior; a policy-weakness alert does not by itself evidence such attempts. Add a mapping hold or omit this tag pending review. [MITRE ATT&CK T1110](https://attack.mitre.org/techniques/T1110/)
- `splunk_security_content-5209cedc7eb61b6d`: detects known vulnerable driver loads but carries `T1543.003` (Windows Service). The observed driver-load event is not by itself evidence of creating or modifying a Windows service. The relationship may be indirect, so hold this mapping for review rather than silently replacing it. [MITRE ATT&CK T1543.003](https://attack.mitre.org/techniques/T1543/003/)
- `splunk_security_content-231b67cb53f0cd50`: endpoint telemetry for an Office process creating an uncommon file is tagged `T1566.001` (Spearphishing Attachment). The sampled telemetry does not include email delivery or an attachment event, so the tag is contextual inference rather than directly grounded by the observed behavior. Require independent justification or hold the tag. [MITRE ATT&CK T1566.001](https://attack.mitre.org/techniques/T1566/001/)
- `splunk_security_content-7182f76774d33fbf`: tool execution is tagged with `T1564.004` (NTFS File Attributes), whose definition concerns hiding malicious data in NTFS attributes. The sample does not establish attribute or alternate-stream activity. Recheck this tag; the accompanying `T1222` mapping should also be justified from observed behavior rather than possible toolkit use. [MITRE ATT&CK T1564.004](https://attack.mitre.org/techniques/T1564/004/)

These are AI spot-check findings, not adjudicated errors. For the first three entries, the relationship to the tagged technique is weak enough to block use of the tag as a supervised truth label until reviewed. For the fourth, at minimum withhold `T1564.004` pending review. Any record retained in natural-language training should continue to identify its tags as upstream and unverified.

### Recurring quality and safety limits

- The sample is well-provenanced: its source fields and direct source-derived text match the pinned archive, and the record metadata contains source revision, file URL, archive hash, and Apache-2.0 license. The source audit reports a root Apache-2.0 license, no `NOTICE` file, and a retained license copy with matching SHA-256. Preserve attribution and notices and do not imply Splunk endorsement; this report is not legal approval.
- The source-provided false-positive notes are preserved, and the non-guarantee statement appears in all 40 records, including records whose upstream notes say no false positives are known. Several notes remain broad or environment-dependent, so local false-positive performance cannot be inferred from these cards.
- Sixteen of the 40 sampled records share the same implementation-guidance text; there are 18 distinct guidance strings in the sample. In `splunk_security_content-199b79ef6fe83644`, the listed Linux telemetry sources sit beside generic EDR/process-model guidance. That combination warrants a source-level check for practical compatibility. Repeated boilerplate lowers the value of this sample for detailed implementation training.
- No obvious action-oriented Splunk pipeline operator matched the static scan in the sampled excerpts. This is not a safety guarantee: 185 backtick macro references across these 40 records remain unexpanded, and neither the searches nor their macro expansions were executed or syntax-checked. Validate in an isolated, authorized Splunk test environment before deployment.
- The limited credential/PII pattern scan found no hits in the sample. The build manifest reports zero secret redactions and one PII rejection among full build inputs; neither result proves complete privacy screening.
- Every sampled record has `difficulty: unclassified`; all 1,476 accepted records are likewise unclassified. The collection is entirely one source and one task family, so it is a specialized detection-rule corpus, not a balanced master dataset. The full manifest reports 12 unsupported-absolute-claim warnings; the new wording qualifies false-positive claims but does not resolve every warning automatically.

## Build-level evidence and training readiness

The final manifest reports 1,509 input records, 1,476 accepted records, and 33 rejected records: 1,324 train, 71 validation, and 81 test. It records zero exact duplicates, 22 near-duplicate removals, no cross-split leakage finding, and zero matches for the configured 13-gram local-evaluation screen. These are measured results for the recorded checks; they do not establish semantic uniqueness or absence of all benchmark contamination.

The configured Qwen3.5-0.8B tokenizer revision was measured locally. At the configured 1,024-token sequence limit, 35/1,476 accepted records exceed the limit; p50 is 634, p95 is 907, and maximum is 1,696 tokens. Confirm the training collator's truncation or packing behavior before a training run.

The source-license report lists Apache-2.0 use as permitted under its notice and attribution conditions. Research readiness remains incomplete: the manifests state human review is pending, search syntax/macros are not verified, and this AI sample review cannot satisfy a human-review gate. Treat the pilot as **not ready for high-confidence ATT&CK-supervised training or production deployment**. The task was review-only; no training or repository tests were run.

## Limitations and reproducibility

This is a 40-record AI sample review, not a census-level semantic audit or a statistically representative estimate of quality. It did not execute SPL, expand macros, validate data-model compatibility, run the detections against representative telemetry, or independently validate every ATT&CK mapping. Pattern scans can miss secrets and personal data. The ATT&CK pages used for spot checks are live pages rather than a pinned ATT&CK snapshot. No human or legal reviewer participated, and this report must not be represented as human review or training approval.

The dataset rebuild command recorded in the manifest is:

```bash
python scripts/prepare_dataset.py --config configs/dataset_splunk_detection_engineering_v2.yaml --force
```

The rebuild should use the pinned archive hash listed above and the same cache for offline reproduction.
