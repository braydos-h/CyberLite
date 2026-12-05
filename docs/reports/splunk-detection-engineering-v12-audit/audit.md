# Dataset audit — splunk-detection-engineering-v12

Dataset version: `cyberlite-data-2.0.0-9deba270bf3f`

## Counts

| Metric | Value |
|---|---:|
| Total records (accepted + rejected) | 1452 |
| Accepted | 1419 |
| Rejected / quarantined | 33 |
| train | 1275 |
| validation | 65 |
| test | 79 |

## Source distribution

| Source | Records |
|---|---:|
| splunk_security_content | 1419 |

## Task distribution

| Task | Records |
|---|---:|
| detection-engineering | 1419 |

## License distribution

| License | Records |
|---|---:|
| Apache-2.0 | 1419 |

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
| Near-duplicate candidates (not adjudicated) | 154 |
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
| 778 | 942 | 1017 | 1239 | 1530 | 62 |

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

Samples: `data/processed/splunk-detection-engineering-v12/review_samples.jsonl`
Template: `docs/reports/splunk-detection-engineering-v12-audit/review_template.md`

## File inventory

| File | Bytes | SHA-256 |
|---|---:|---|
| train.jsonl | 7304662 | `8d7787b05a142c54dccf2423b40ca3fc55e34ee0f88e525a01ac521c076bf37d` |
| validation.jsonl | 376378 | `3e4ae1537addc764a7190f557127f960777188302d41142899043c59661d63e4` |
| test.jsonl | 454824 | `10c97b70a2916711284478b1944d29cbacffb3e474ded64fa9a64539b631f6d7` |
| quarantine.jsonl | 4301 | `7df572626eb64f8e0ad3bdbaef72df159805af51f9d0c708d815e908af8e5192` |
| manifest.json | 21404 | `82dd45ea4f3b6625ed1380eddb8ae00f432815ac671e9974eb81122c50650eee` |

## Limitations

- Quality gates are heuristics and can reject useful text or accept questionable text.
- The 13-gram screen does not detect paraphrase, translation, or conceptual overlap.
- Token counts are a length signal, not a quality or factuality measure.
- Manual review is pending; no record is described as human-verified.
