# OSV schema source assessment: quarantined

The [OpenSSF OSV schema repository](https://github.com/ossf/osv-schema) is a
candidate for teaching vulnerability record interpretation, including aliases,
affected version ranges, severity and withdrawn records. This assessment is
discovery, not source approval or an integrated training dataset.

- Pinned commit: `513e3de15bd86e681d9eae40d43cc2ee686faaee` (2026-12-02).
- Candidate file: [`docs/schema.md`](https://github.com/ossf/osv-schema/blob/513e3de15bd86e681d9eae40d43cc2ee686faaee/docs/schema.md),
  specification version 1.9.3. Downloaded file size: 97,847 bytes; SHA-256:
  `d76b0a92a0e10efb93bef396fcce41b26324c9ea39536d5420e74efb039dd4b9`.
- The repository root [LICENSE](https://github.com/ossf/osv-schema/blob/513e3de15bd86e681d9eae40d43cc2ee686faaee/LICENSE)
  is Apache-2.0. Its conditions include license and applicable notice retention
  and identifying modifications. The recursive GitHub tree listed only that
  `LICENSE` and no `NOTICE` path at this revision. The tree listing and root
  license do not establish rights for every embedded third-party example.
- A local count found 63 Markdown headings, 68 code fences, 54 Markdown links,
  11 CVE-identifier mentions and 9 email-like mentions. These are regex counts,
  not unique records, validated credentials, or evidence of individual harm.
  The document includes named contacts and examples based on actual
  vulnerability entries. Neither raw content nor normalized examples have been
  committed or promoted to training.
- Schema interpretation is relevant but its examples can overlap vulnerability
  corpora and benchmarks. A future adapter needs a carefully reviewed allowlist
  of first-party field descriptions, preserved context and attribution, contact
  handling, identifier-aware cross-split and benchmark checks, and technical
  review of version-range semantics. It must not silently strip essential links
  or treat schema examples as independent facts. Training, redistribution and
  third-party embedded-example rights remain under review.

The publisher's repository license is evidence of the project's stated terms,
not a completed legal or privacy review. Follow the existing candidate approval
policy before acquisition for a training build. No benchmark or model evaluation
was performed for this assessment.
