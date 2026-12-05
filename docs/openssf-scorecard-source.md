# OpenSSF Scorecard checks pilot

This exploratory collection extracts a single, generated documentation page
covering 20 Scorecard checks. It is not a representative security corpus or an
approved training mixture. Its scores describe the tool's checks at the pinned
revision, not universal measures of software security or guarantees that a
project is secure. The page itself says checks change.

The selected [OpenSSF Scorecard page](https://github.com/ossf/scorecard/blob/4c48271472229429091d1e65621856a377c13982/docs/checks.md)
is pinned to `4c48271472229429091d1e65621856a377c13982` and has SHA-256
`19984eb3688ff0f676bddcc4a3ee8406f1214b596ce7a9b4eed2bde110994d49`
(46,550 bytes). It is generated from project material; the file has no separate
licence notice identified during inspection. The repository's
[Apache 2.0 licence](https://github.com/ossf/scorecard/blob/4c48271472229429091d1e65621856a377c13982/LICENSE)
covers the selected first-party material. Retain the licence and applicable
notices and mark changes on redistribution. Links to third-party websites are
not acquired, and their rights have not been assessed. This is not a legal
opinion. Some source material and links may overlap public benchmarks; no such
independence has been established.

The original v1 build reported 19 train records: 18 check topics and an
introduction. The parser dropped substantive `Contributors` and `License`
headings as generic boilerplate. A new opt-in, source-specific heading
preservation setting keeps those two headings while retaining the default
filter for all other sources. The v2 allowlist contains all 20 substantive
check headings and excludes the introduction; historical v1 manifests remain
unchanged. Both versions are withheld from training pending review.

```bash
python scripts/prepare_dataset.py --config configs/dataset_openssf_scorecard_v2.yaml
pytest -q tests/test_markdown_ingest.py tests/test_sources.py
```

V2 reports 20 accepted train records, zero validation or test records because
all records share a single document group, no quarantines, zero detected exact
or SimHash duplicates, and no local 13-gram benchmark matches. The pipeline
reported one unsupported-absolute-claim warning. Estimated token lengths used
`chars/4` rather than the requested Qwen tokenizer; one of 20 was estimated to
exceed 1,024 tokens. Do not treat the estimate as a measured token count. The
normalizer drops link destinations; some remediation steps refer to missing
links, and tool-specific version, platform, completeness, and factual claims
need technical review. Screening cannot detect unknown benchmark contents,
semantic overlap, all secrets, or every accuracy error. Manual review has not
been performed. Do not use held-out benchmark examples as source or generation
seeds, and do not use v1 or v2 as training material until reviewed.

Subsequent v3 and v4 experiments added opt-in HTTPS link retention and fixed a
split-heading allowlist issue. V4 contains 20 accepted train records and one
link-heavy quarantine: one part of Branch-Protection was removed while another
part was kept. That topic is incomplete. V4 has not received independent
technical review and must remain withheld, including the surviving fragment.
The v2 independent AI ledger recommends 19 records for revision and one for
acceptance; those decisions bind to v2 hashes and do not automatically apply to
v4. None of the versions has human review.
