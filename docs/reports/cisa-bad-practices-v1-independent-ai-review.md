# Independent AI review: CISA Bad Practices v1

**Review date:** 2026-12-05. **Reviewer:** AI agent separate from the source
adapter author, but participating in the broader mission. This is not human
review. Scope: all three accepted train records, the adapter, the pinned README
and licence, and the listed sample/rebuild artifacts. No validation or test
records exist in this build. No record, configuration, or historical manifest
was changed by this review.

The reviewed source is [CISA's pinned README](https://github.com/cisagov/bad-practices/blob/fd26f25ccac916898fc918be0aa34345d7b26481/README.md),
SHA-256 `f8ee9f4c6f45e2112c415fef7b98f514d0a0823ead60305b861936084e91c6a1`.
Its three numbered paragraphs match the adapter's `source_quote` values and
responses after whitespace normalization. Each response retains CISA's
critical-infrastructure and National Critical Functions context and its
internet-accessible-systems qualification. The accompanying language says the
entry does not establish a finding on a particular system. These are general
risk statements, not verified findings about any particular asset, an exhaustive
catalog of bad practices, or complete remediation instructions.

| Record ID | Response SHA-256 (UTF-8) | AI review and limitations |
|---|---|---|
| `cisa_bad_practices-f3034611817fd79b` | `b532c8e20cabf6d0cb9aec0f224832aefb45cd35359848489a3b5aba27d3fc9f` | Unsupported/end-of-life software: quotation matches; actual priority requires product, support, exposure and compensating-control context. |
| `cisa_bad_practices-6459cf1c59455630` | `720646542c6fa2961dbe5ad83887a57f9e0f4cad186601875c9fb56213fc841b` | Known/fixed/default credentials: quotation matches; no actual credential or asset is identified. Remediation depends on the system and deployment. |
| `cisa_bad_practices-026f9d92d6d8c505` | `71fa9921d33a75d5b69672c93880a3477a1acde50f8d7a39f146c013f15a8c74` | Single-factor authentication for remote **or** administrative access: quotation preserves that scope. It does not assess an actual authentication path or specify a complete MFA deployment. |

All three carry the source revision and URL, CC0-1.0, source-derived origin,
deterministic generation method, adapter-assigned foundational difficulty,
`automated-screened` status, and `human_reviewed: false`. The metadata describes
an automated screen and must not be promoted to human review. No real secret or
personal information was observed in the three records. This small direct
source extract does not demonstrate broader corpus quality or model capability.

The pinned README states that the project is worldwide public domain under CC0
1.0, and the pinned [LICENSE](https://github.com/cisagov/bad-practices/blob/fd26f25ccac916898fc918be0aa34345d7b26481/LICENSE)
was fetched independently: its SHA-256 is
`36ffd9dc085d529a7e60e1276d73ae5a030b020313e6c5408593a6ae2af39673`,
and the file contains CC0 1.0 Universal. This supports the declared terms for
the selected first-party text; it is not an opinion on linked third-party
material or a legal opinion.

## Reproduction and evidence limits

The current configuration SHA-256 is
`6fbacf303249b578b601a51ead9a855b804cc9bb3b98cba3401101d7ab68feec`.
The frozen manifest SHA-256 is
`5184b65a1c9fc401aa17ecee142b4e77589fe2b5f0fe015affea427c5f9712b4`;
the separate audit SHA-256 is
`3ebdb9d9615c72a18cee8b60b1c30cf99af4fad08cf5a8821541f14816eaab69`,
and the token report SHA-256 is
`8e400273bcacf4c8d2c286bdc54839448efa36f62f6a9c80ce09a35febb30a6c`.
The `6fbacf…` value hashes the raw YAML bytes; it is not directly comparable
to the manifest's canonical effective-configuration hash. Loading the current
YAML using `DatasetConfig.load`, then setting `download=True` and
`include_sources=["cisa_bad_practices"]` to match the original CLI overrides,
produces the canonical SHA-256 recorded by the frozen manifest and audit:
`c83f0483c3f94f5a312a1d793673550777b5117fe1523ee9111311b1ee2a61d3`.
The manifest's recorded reproduction command omits those overrides, so it does
not by itself reconstruct that effective configuration. The canonical hash
intentionally excludes `download`, `offline` and output paths; it includes
the source selection. Matching the canonical hash does not independently
establish the original network state, exact CLI invocation or full environment.

Using the current configuration and pinned cached source, an offline rebuild
into a separate scratch directory reproduced the original train, validation,
test and quarantine split bytes. The train SHA-256 was
`ce7e4bedbeb894a4a6bdf5b4898746a6771a6eb87f7cc66856ec505803f2980e`;
the other three files were empty. Running a new audit with seed 42 and sample
size three produced a review sample with SHA-256
`acf695f639c041db1b5bbc2f48ea7f693152d7d9a774501ef2aa77bded5d1d8a`,
matching the existing sample. The rebuild produced a different dataset-version
identifier, so byte equality of the splits and sample should not be presented
as equality of the historical manifests or full build environments.

```bash
python scripts/prepare_dataset.py --config configs/dataset_cisa_bad_practices_v1.yaml --offline --out /workspace/scratch/cisa-bad-practices-review-build --manifest-dir /workspace/scratch/cisa-bad-practices-review-report
python scripts/audit_dataset.py --dataset /workspace/scratch/cisa-bad-practices-review-build --out /workspace/scratch/cisa-bad-practices-audit-review --review-out /workspace/scratch/cisa-bad-practices-review-sample.jsonl --review-size 3 --seed 42 --eval-dir data/evaluation
```

The audit sample contains all three train records; it is not an independent
held-out test. Lexical contamination and privacy checks are incomplete and no
human review or training-readiness gate is satisfied by this AI review.
