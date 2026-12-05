# Dataset audit — splunk-detection-engineering-v10

Dataset version: `cyberlite-data-2.0.0-5bd7c7cea3ec`

## Counts

| Metric | Value |
|---|---:|
| Total records (accepted + rejected) | 1463 |
| Accepted | 1430 |
| Rejected / quarantined | 33 |
| train | 1285 |
| validation | 66 |
| test | 79 |

## Source distribution

| Source | Records |
|---|---:|
| splunk_security_content | 1430 |

## Task distribution

| Task | Records |
|---|---:|
| detection-engineering | 1430 |

## License distribution

| License | Records |
|---|---:|
| Apache-2.0 | 1430 |

## Rejection reasons

| Reason | Records |
|---|---:|
| benchmark_identifier_overlap | 5 |
| cross_split_cve_overlap | 4 |
| duplicate | 22 |
| quality | 2 |

## Duplicates and leakage

| Check | Result |
|---|---:|
| Exact duplicates | 0 |
| Near-duplicate candidates (not adjudicated) | 155 |
| Near-duplicate SimHash threshold | 3 bits |
| Cross-source duplicates | 0 |
| Cross-split leakage findings | 0 |
| Group split violations | 0 |

## Contamination

Verified in this audit: **True**

Indexed evaluation n-grams: 277950

| Benchmark | Items | N-grams | SHA-256 | Version | Matched |
|---|---:|---:|---|---|---:|
| baseline-probe-v1 | 36 | 594 | `f5a7055c5168e77529b52e0d572cf8f987c60d15e6e5c49a0d3099b70857baf4` | v1 | 0 |
| cyberlite_eval_factual_v1 | 55 | 7250 | `4f098917af536c3cfbcef6e47aa95a8a72433e1977833b92bdf877622ca88ed0` | unknown | 0 |
| cyberlite_eval_logs_ir_v1 | 55 | 15873 | `27f26ed40fc30b1e78a12bc8e08987076bf6cebf44beaf8fb79b6f4671f47b26` | unknown | 0 |
| cyberlite_eval_vulnerability_v1 | 55 | 13312 | `3ce6fd0c14bc0ef42c571beede7e62835df54232e643b143e439939a23803cff` | unknown | 0 |
| seceval | 2182 | 240755 | `6ae74b2c9c45d1024f99453be00ae82d00567f0b5f1ffa1cc4109a2fa4ef1c03` | 205dab7b0888a06f4b53ca7d9c7093e1326683e1 | 0 |
| smoke-eval | 8 | 166 | `111132beb36f65d9bc57bdb42efe9d801d5971d0f355f23b08723e7b6be5fc3d` | v1 | 0 |

Verified removals across splits: 0

## Token lengths

Tokenizer: `heuristic(chars/4)`

| p50 | p90 | p95 | p99 | max | over limit |
|---:|---:|---:|---:|---:|---:|
| 776 | 942 | 1019 | 1239 | 1530 | 63 |

## Missing provenance

| Field | Missing records |
|---|---:|
| id | 0 |
| source | 0 |
| source_url | 0 |
| source_version | 0 |
| license | 0 |
| task | 0 |
| upstream_id | 0 |

## Manual review

**Not completed.** A deterministic stratified sample and review template have been generated. No human review is recorded by this audit.

Samples: `data/processed/splunk-detection-engineering-v10/review_samples.jsonl`
Template: `docs/reports/splunk-detection-engineering-v10-audit/review_template.md`

## File inventory

| File | Bytes | SHA-256 |
|---|---:|---|
| train.jsonl | 7363471 | `25cb55a162603a0541c4f49cf92e83260bad709450e47d3cd33cf525f1f068fc` |
| validation.jsonl | 382577 | `feca8bb4a18dd5367d3d4b87ab59ff910a2e79081e494e93413334a557d15d24` |
| test.jsonl | 454824 | `10c97b70a2916711284478b1944d29cbacffb3e474ded64fa9a64539b631f6d7` |
| quarantine.jsonl | 4302 | `29295e228476870173424e69744e2fc7e0174f8588b26c590d1fccd203db27ee` |
| manifest.json | 21406 | `6b3a09540f8c726772ac6a46c3ac6078ef2451ecba60f5cb7c8754ab4de05361` |

## Limitations

- Quality gates are heuristics and can reject useful text or accept questionable text.
- The 13-gram screen does not detect paraphrase, translation, or conceptual overlap.
- Token counts are a length signal, not a quality or factuality measure.
- Manual review is pending; no record is described as human-verified.
