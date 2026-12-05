# Dataset audit — falco-detection-engineering-v6

Dataset version: `cyberlite-data-2.0.0-fc114e139d5d`

## Counts

| Metric | Value |
|---|---:|
| Total records (accepted + rejected) | 39 |
| Accepted | 38 |
| Rejected / quarantined | 1 |
| train | 35 |
| validation | 2 |
| test | 1 |

## Source distribution

| Source | Records |
|---|---:|
| falco_rules | 38 |

## Task distribution

| Task | Records |
|---|---:|
| detection-engineering | 38 |

## License distribution

| License | Records |
|---|---:|
| Apache-2.0 | 38 |

## Rejection reasons

| Reason | Records |
|---|---:|
| duplicate | 1 |

## Duplicates and leakage

| Check | Result |
|---|---:|
| Exact duplicates | 0 |
| Near-duplicate candidates (not adjudicated) | 3 |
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
| 513 | 674 | 703 | 767 | 767 | 0 |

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

Samples: `data/processed/falco-detection-engineering-v6/review_samples.jsonl`
Template: `docs/reports/falco-detection-engineering-v6-audit/review_template.md`

## File inventory

| File | Bytes | SHA-256 |
|---|---:|---|
| train.jsonl | 159042 | `98ccdffff458d5013e753953740b1b148fbe49c7b3e12a52984e1a8f7be62071` |
| validation.jsonl | 8956 | `fb3dcc108d8a00db9bb1278d0a6c3ca97b05bddf2607a17f34cd0b4089cfc8bc` |
| test.jsonl | 4527 | `41d4499317eca91cd837a42881a600b3ef8bfac73e1a9a9276421c69dcc50053` |
| quarantine.jsonl | 126 | `d2bb7ff0899df65f0b8157749a14b1e7496bc6100068a4e4cee37aa30d462ceb` |
| manifest.json | 15794 | `621e539d5d0a48566835a874a79d7694cac2fd3abd92602d8555d4abb2f88926` |

## Limitations

- Quality gates are heuristics and can reject useful text or accept questionable text.
- The 13-gram screen does not detect paraphrase, translation, or conceptual overlap.
- Token counts are a length signal, not a quality or factuality measure.
- Manual review is pending; no record is described as human-verified.
