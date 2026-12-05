# Source candidate research — 2026-12-05

## Count and scope

The registries now contain **50 distinct external source keys**: 30 primary
registry entries plus 32 candidate entries, minus two duplicated keys and ten
project-only or synthetic entries. This is an inventory of distinct source
collections, not a claim that the sources have 50 independent publishers or no
content overlap. The repeated keys are `nist_800_61r3` and
`splunk_security_content`; the excluded project-only keys are `authorized_labs`,
`cyberlite_eval_holdout`, `cyberlite_smoke`, `cyberlite_synthesis`,
`defensive_workflows`, `project_examples`, `secure_coding`,
`security_tool_docs`, `teacher-distillation`, and `vulnerability_remediation`.

At this checkpoint, **21 external source keys have appeared with nonzero record
counts in local manifests**. This includes research profiles and sources still
subject to technical or license review; it is not a count of training-approved
sources. The target of 25 suitable integrated sources is not yet met. All
source-level counts should be read alongside the registries, per-version
manifests, and license reports.

The 50 external keys are:

`aws_security_hub_docs`, `azure_security_fundamentals`, `capa_rules`,
`cert_c_standard`, `cisa_bad_practices`, `cisa_directive_site_source`,
`cisa_kev`, `compliance_as_code_content`, `cpython_security_documentation`,
`cve_program_list_v5`, `d3fend_ontology_candidate`,
`docker_documentation_security`, `dolly15k_candidate`, `falco_rules`,
`gcp_security_framework`, `github_advisory_database_candidate`, `go_docs`,
`go_security_best_practices`, `go_vulndb_candidate`, `ietf_rfcs`,
`kubernetes_docs`, `kubernetes_rbac_practices`, `linux_man_pages`,
`mdn_web_security`, `misp_taxonomies`, `mitre_attack`, `mitre_cwe`,
`netfilter_nftables`, `nist_800_30`, `nist_800_53_guidance`, `nist_800_61r3`,
`nist_800_63b`, `nist_800_86`, `nist_nvd`, `nist_ssdf`, `oauth_security_bcp`,
`oci_runtime_spec`, `openssf_scorecard_checks`, `openssh_docs`,
`osv_multi_source_candidate`, `owasp_cheatsheets`,
`psf_advisory_database_candidate`, `rust_book`, `rust_by_example_result`,
`rustsec_advisory_db_candidate`, `sigma_rules`, `slsa_spec`,
`splunk_security_content`, `windows_authentication`, and
`windows_server_security`.

## Ten newly researched external sources

Repository-size values below are GitHub API repository metadata in KiB. They
are **not** downloaded archive sizes, normalized record counts, or measured
dataset sizes. No bulk repository archive was downloaded for these candidates.

| Source and pinned revision | License and redistribution | Size / relevance | Data-quality, privacy, and overlap risks | Disposition |
|---|---|---|---|---|
| [CISA Bad Practices](https://github.com/cisagov/bad-practices/tree/fd26f25ccac916898fc918be0aa34345d7b26481), `fd26f25ccac916898fc918be0aa34345d7b26481` | README and pinned LICENSE declare worldwide public domain / CC0 1.0; redistribution permitted. | README 4,495 bytes; three listed critical-infrastructure practices. | Narrow scope; deterministic extraction only; no benchmark or personal-data indicators found in the accepted output. | Integrated as a separate three-record fundamentals profile. No human review. |
| [CVE Program CVE List v5](https://github.com/CVEProject/cvelistV5/tree/7f05fbc9cd59ab2f00fbad2685a797b0d876154c), `7f05fbc9cd59ab2f00fbad2685a797b0d876154c` | Custom CVE Program Terms of Use rather than SPDX; required MITRE copyright and license notices. Keep quarantined pending a rights/attribution decision. | GitHub repository metadata: 3,563,839 KiB. NVD-adjacent vulnerability descriptions. | Variable CNA detail; extensive NVD/OSV overlap, contact data, withdrawn records, and benchmark identifier overlap. | Investigated and quarantined; not acquired. |
| [GitHub Advisory Database](https://github.com/github/advisory-database/tree/601dd2b0d6370c5f45e4904fcd004de3d2d37502), `601dd2b0d6370c5f45e4904fcd004de3d2d37502` | CC BY 4.0; attribution and change indication required. | GitHub repository metadata: 3,610,900 KiB. High package-vulnerability relevance. | Heavy NVD/OSV overlap; per-advisory provenance, withdrawal, privacy, and benchmark screens needed. | Candidate recorded; selective adapter and record audit required. |
| [PSF Advisory Database](https://github.com/psf/advisory-database/tree/888015b3259f27b08439109e29c6ea8d2eaf0c8a), `888015b3259f27b08439109e29c6ea8d2eaf0c8a` | Pinned root LICENSE declares CC BY 4.0; attribution and change indication required. Historical CVE-derived text rights remain unresolved. | Acquired archive 123,879 bytes; 199 Python advisories / 540,543 uncompressed source bytes. | 78 records contain email-shaped strings; adapter omits matching references and redacts contact strings. 60 CVEs overlap NVD v3 and 14 matched record pairs cross splits. README says some historical entries were converted from CVE records. | Integrated as an isolated, disabled-by-default profile: 194 accepted / 5 rejected; independent AI source reconstruction completed. Keep out of mixed training pending provenance-rights and CVE split reconciliation. |
| [OSV data documentation](https://github.com/google/osv.dev/blob/fc447d846f66763c390bddf529584dc4d9efbd1c/docs/data.md), `fc447d846f66763c390bddf529584dc4d9efbd1c` | Underlying feed licenses vary by owner: CC0, CC BY, MIT, Apache 2.0, CC BY-SA, and restricted terms are documented. | GitHub repository metadata: 107,732 KiB for the OSV service repository, not the rolling vulnerability feeds. | Aggregator commit does not pin all source feeds; high CVE overlap, privacy, withdrawals, and attribution complexity. | Quarantined pending per-source license and revision allowlist. |
| [ComplianceAsCode content](https://github.com/ComplianceAsCode/content/tree/d8ea2dafcfd02961e0d509608974ed0602eaf3e4), `d8ea2dafcfd02961e0d509608974ed0602eaf3e4` | Root LICENSE identifies BSD 3-Clause; per-file and third-party terms still need review. | GitHub repository metadata: 131,625 KiB. SCAP and configuration-hardening coverage. | Platform/version-specific assertions need expert review; no repository scripts or rules should be executed. | Candidate recorded; no acquisition pending file-level license and accuracy audit. |
| [CISA Cyber Directives site repository](https://github.com/cisagov/cyber.dhs.gov/tree/6757942f1bc6a6b4528ea7c8bfeb094aba0676d7), `6757942f1bc6a6b4528ea7c8bfeb094aba0676d7` | Pinned README states worldwide public domain via CC0 1.0. Check embedded/linked documents separately. | GitHub repository metadata: 21,963 KiB; tree contains 216 paths and 50 document-like paths. | This is website source, not a normalized directive collection; document version and supersession relationships need review. | Investigated, not integrated; curate specific directive records first. |
| [Docker documentation](https://github.com/docker/docs/tree/183a94a67c3f632ac8c7ab28efbcd03cccd68c55), `183a94a67c3f632ac8c7ab28efbcd03cccd68c55` | Apache 2.0; retain LICENSE/NOTICE and mark modifications. | GitHub repository metadata: 747,082 KiB. Container and engine security documentation. | Full-site acquisition is unnecessary; linked third-party content and version-specific behavior need review. | Candidate recorded; select a security-page allowlist before acquisition. |
| [CPython documentation](https://github.com/python/cpython/tree/730a529bcdbcf977581f93cfc771fdb73d6b299d/Doc), `730a529bcdbcf977581f93cfc771fdb73d6b299d` | Pinned `Doc/license.rst` says Python documentation uses PSF License Version 2; documentation examples and recipes are additionally dual-licensed under Zero-Clause BSD. | GitHub repository metadata: 922,020 KiB. Relevant to Python APIs, security warnings, and cryptographic usage. | Repository API reports NOASSERTION; selected pages and code snippets require per-file/version review. | Candidate recorded; curate selected docs only. |
| [MITRE D3FEND ontology](https://github.com/d3fend/d3fend-ontology/tree/d8fefc472829515d85927d23154e2a80133351fc), `d8fefc472829515d85927d23154e2a80133351fc` | Pinned `LICENSE.md` and GitHub metadata identify MIT. Keep quarantined until ontology scope and MITRE site terms are reviewed. | GitHub repository metadata: 50,499 KiB; ontology files and extensions. | Graph-to-text adaptation could imply unsupported equivalence; ATT&CK conceptual overlap creates benchmark contamination risk. | Candidate recorded; no acquisition pending license and graph-semantics review. |

The additional source metadata and dispositions are registered in
[`data/synthesis/source_candidates.yaml`](../../data/synthesis/source_candidates.yaml)
and [`data/sources.yaml`](../../data/sources.yaml). The CISA README and license
were acquired from the pinned raw URLs, hashed, and normalized; no large source
archives, model weights, evaluation-only data, or restricted corpora were
downloaded. The small PSF archive and its license/README evidence were acquired
separately at the pinned commit and remain in the ignored cache; only the
license text and count-only reports are tracked.

## CISA Bad Practices v1 result

- Source README SHA-256: `f8ee9f4c6f45e2112c415fef7b98f514d0a0823ead60305b861936084e91c6a1` (4,495 bytes).
- Source license SHA-256: `36ffd9dc085d529a7e60e1276d73ae5a030b020313e6c5408593a6ae2af39673` (6,555 bytes).
- Accepted: 3; rejected: 0. All three are in train because the group-aware splitter does not manufacture empty validation/test examples for a three-record profile.
- Tokenizer measurement: 439 Qwen3.5-0.8B tokens across 3 training records; canonical record text only.
- Exact duplicates: 0; detected PII/secret findings: 0; validation/test cross-split checks are vacuous because those splits are empty.
- Review status is automated-screened. No human review or model-training approval is claimed.
- Build command: `python scripts/prepare_dataset.py --config configs/dataset_cisa_bad_practices_v1.yaml --include cisa_bad_practices --download cisa_bad_practices`.
- Audit command: `python scripts/audit_dataset.py --dataset data/processed/cisa-bad-practices-v1 --out docs/reports/cisa-bad-practices-v1-audit --review-out data/processed/cisa-bad-practices-v1/review_samples.jsonl --review-size 3 --seed 42`.
- Token command: `python scripts/measure_dataset_tokens.py --input data/processed/cisa-bad-practices-v1/train.jsonl --out docs/reports/cisa-bad-practices-v1-train-token-measurement.json --tokenizer Qwen/Qwen3.5-0.8B --revision 2fc06364715b967f1860aea9cf38778875588b17 --max-seq-len 512`.

## PSF Advisory Database v1 result

- Pinned commit: `888015b3259f27b08439109e29c6ea8d2eaf0c8a`; archive SHA-256
  `5c67064e207c59f4abcd751dff7d83173340fc6807adf5b4bc84ce4ff6931180`
  (123,879 bytes).
- The pinned root license is CC BY 4.0 (18,657 bytes, SHA-256
  `9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411`).
  The 1,310-byte README describes historical advisories converted from CVE
  records; licensing of that underlying historical text has not been resolved.
- Source-wide audit found 199 advisories, 80 missing summaries, two missing
  references, 78 advisories containing email-shaped strings, and no withdrawn
  records. The adapter redacts contact-shaped text, omits email-containing
  references, and labels Git commit events as events rather than verified
  release fixes.
- Accepted: 194 (176 train, 11 validation, 7 test); rejected: 5 (four
  cross-split CVE identifiers and one duplicate). The audit reports zero exact
  duplicates, zero within-profile cross-split identifier leakage, no local
  evaluation-index matches, and five threshold-3 SimHash candidates that remain
  unadjudicated. These are automated checks.
- Train canonical text measures 103,309 Qwen3.5-0.8B tokens. No synthetic
  expansion or remediation inference was added. The 40-record independent AI
  review reconstructed all sampled records and confirmed the archive and CC BY
  4.0 declaration; it is not human or legal review.
- A separate count-only cross-source report finds 60 unique CVEs shared with
  NVD v3, including 14 matched record pairs assigned to different splits.
  Do not combine the profiles until records are regrouped by CVE and split and
  all leakage checks are rerun. Report:
  `docs/reports/psf-nvd-cross-source-cve-overlap-v2.json`.
- Build, audit, and token commands are recorded in
  `docs/execution/DATASET_EXPANSION_PROGRESS.md`. The isolated profile does not
  establish that the source is suitable for training.

## Remaining source research work

The inventory does not satisfy the target of 25 suitable integrated sources.
High-value next candidates include a per-record OSV allowlist, selected Docker
hardening docs, and versioned NIST incident response content.
Each needs source-specific acquisition, normalization, quality reports, and
independent technical review before inclusion in a balanced master. Candidate
registry presence alone is not evidence of license clearance, content quality,
independence, or training readiness.
