# RustSec advisory-db source assessment — AI review

**Decision: BLOCKED for CyberLite ingestion pending provenance and attribution review.** This is an independent AI source assessment, not legal advice, human technical review, or training approval. No source data or repository configuration was changed.

## Snapshot and sources

- Repository: [RustSec/advisory-db](https://github.com/RustSec/advisory-db)
- Pinned revision: [`7720381ba9643c278c87f0a39c94c5e129d1522d`](https://github.com/RustSec/advisory-db/commit/7720381ba9643c278c87f0a39c94c5e129d1522d), dated 2026-12-04.
- Reviewed upstream guidance: [README](https://github.com/RustSec/advisory-db/blob/7720381ba9643c278c87f0a39c94c5e129d1522d/README.md), [LICENSE.txt](https://github.com/RustSec/advisory-db/blob/7720381ba9643c278c87f0a39c94c5e129d1522d/LICENSE.txt), [MAINTAINERS_GUIDE.md](https://github.com/RustSec/advisory-db/blob/7720381ba9643c278c87f0a39c94c5e129d1522d/MAINTAINERS_GUIDE.md), [CONTRIBUTING.md](https://github.com/RustSec/advisory-db/blob/7720381ba9643c278c87f0a39c94c5e129d1522d/CONTRIBUTING.md), and [EXAMPLE_ADVISORY.md](https://github.com/RustSec/advisory-db/blob/7720381ba9643c278c87f0a39c94c5e129d1522d/EXAMPLE_ADVISORY.md).
- Pinned codeload archive SHA-256: `6cb4505ddd7815722d3a7da96d1271f65b98a4c942a6803e935c446134f7d142`.

## Evidence and assessment

The pinned archive contains **1,597 advisory Markdown records**; all 1,597 front-matter TOML blocks parsed in a metadata-only audit. RustSec declares repository data CC0-1.0 by default and GHSA-imported additions CC BY 4.0. Its README/schema says CC-BY records must identify the license and link the original GHSA in `advisory.url`; the license file says the same. CC0 and CC BY do not state a non-commercial restriction, but the source has no training-specific grant, and downstream use must honor attribution for CC-BY material. This is not a legal determination that model weights or every transformed export satisfy those terms.

The exception handling is not clear enough to accept the full corpus. The maintainer guide says GHSA material is CC BY 4.0, but instructs maintainers to use only associated CVE material or obtain a release of the advisory contents into the public domain. These pathways may apply to different provenance cases, but the snapshot does not make that distinction auditable. The metadata audit found **28 CC-BY-4.0 records**; only **1 of 28** has a `url` field that directly identifies a GHSA advisory URL, despite the README/license requirement. Four records have a GHSA URL in `references`; this does not match the documented `url` field rule. A further **1,020 CC0 records carry GHSA aliases**. An alias alone does not prove text was copied from GHSA, but it is insufficient to establish source lineage. Do not assume the repository-wide CC0 declaration cures record-level upstream exceptions.

The content is highly relevant to Rust secure coding and dependency vulnerability intelligence. Records contain crate IDs, affected/fixed version ranges, CVE/GHSA aliases, references, categories and concise advisory narratives. The metadata audit counted 244 `unsound`, 293 `unmaintained`, 7 `notice`, and 26 withdrawn records; these need explicit treatment rather than being treated as equivalent confirmed, current vulnerabilities. The contribution guide calls for upstream reporting, maintainer confirmation and coordinated disclosure where applicable. That is useful curation evidence, but it is not independent CyberLite review of all entries. Some records are informational or disputed by maintainers, as the maintainer guide itself anticipates.

Identifier-only overlap screening against local CyberLite data found **3 shared CVE IDs and 2 shared GHSA IDs** between this snapshot and `data/processed/go-vulndb-experimental-v8` (all matching Go-vulndb records are in its train split). This indicates deduplication is needed; it does not establish text duplication. No processed NVD corpus was present in the checked-out workspace, so NVD overlap was not measured. The Go-vulndb collection is CyberLite's available OSV-derived comparison. For additional context, no CVE or GHSA IDs overlapped `data/processed/cisa-kev-v6` in this check.

Content-risk screening was limited to metadata and aggregate body features, not a technical or privacy review of every advisory. The archive had 111 records with Markdown code fences and six email-pattern matches. This is not a secret/PII scan and does not establish that fenced snippets are harmless; advisory narratives may contain actionable vulnerability details, malicious-crate notices or contact information. Do not execute source examples. Exclude or quarantine records with exploit payloads, credentials, personal data, or unclear disclosure status before any approved use.

## Required remediation before reconsideration

1. Obtain source-owner/legal review of the CC0/CC-BY and maintainer-guide exception rules, including training and dataset/model redistribution.
2. Resolve provenance and documented attribution for every CC-BY record; specifically explain the 27 records whose `url` field does not directly identify GHSA. Do not silently substitute aliases or references for the documented rule.
3. Establish per-record source lineage for GHSA-associated CC0 records and exclude records whose copied text cannot be shown to qualify for CC0 or another approved basis.
4. Build a pinned, reproducible importer that preserves license, source URL, aliases and source revision; deduplicate against Go/OSV and any acquired NVD snapshot; handle withdrawn/informational records explicitly.
5. Run independent technical, privacy, secret and content-risk review on the candidate records. Keep AI/automated review labeled as such; do not claim human review unless a human reviewer records evidence.

Until these issues are resolved, RustSec is a promising research candidate but **not approved for training or redistribution**. This assessment did not modify the source registry, corpus, or any training gate.
