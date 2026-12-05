# Independent AI re-review: CISA KEV v2

**Review date:** 2026-12-03. Independent AI agent; no human review. This is a
new review of the v2 **training** split, not an extension of v1 hashes or a
review of the validation or test splits. No records were moved between splits.
The reviewed catalog has SHA-256
`c376a07bbfb5b1b9e59210b4836b47fa7bd3008671f74b925a62e5821538f69f` and
comes from the pinned [CISA snapshot](https://github.com/cisagov/kev-data/blob/cba9bd5ebbcdf6e914d9398f08009795aca87dec/known_exploited_vulnerabilities.json).
The train file SHA-256 is
`7538bc3c34d14d89f8ebbebbd95eaa4bea642aa27466e103da8c38d86fc1631e`.
Individual hashes are SHA-256 of UTF-8 response text.

The sample consists of nine evenly spaced training indices and the first
`Known` ransomware status. All ten records match the catalog's vendor,
product, description, date added, and ransomware-use status literally. They
correctly identify the dated snapshot, do not infer a particular asset is
exposed, and now say that required action, deadline, and triage are omitted.
The task question is limited to description, date, and status. Decision for
these ten: **retain as dated source summaries with stated limits**, subject to
human, privacy, licence, and benchmark review; this is not operational
remediation advice. No observed real secret or personal information in the
sample; this is not a privacy guarantee for the full corpus.

| Train index | Record ID | Response SHA-256 | CVE | Ransomware status |
|---:|---|---|---|---|
| 0 | `cisa_kev-5282ec088650c36a` | `4e9ffcb10dc6305c96a06faf4790f5a14b33aeb3ff7bebf76238814700ed5a14` | `CVE-2026-125160` | Unknown |
| 138 | `cisa_kev-6312f365a2b2d6c6` | `4d25f89f235da802f49d6d20e6050c6228cce0aadf67479ec13901f5defe6cc8` | `CVE-2026-20230` | Unknown |
| 277 | `cisa_kev-07615293bd4e052e` | `33183e3f40fe0d6080722f2b31c7e9b7ed22baac9021c512710d6dba8ca5b00e` | `CVE-2021-22555` | Unknown |
| 416 | `cisa_kev-cd6b062b7e9efb58` | `5062e951b1842e736484f62f3f4d903a5d7552d859be1922a496ab9ae1760407` | `CVE-2024-8957` | Unknown |
| 555 | `cisa_kev-55e5523d4e949b3e` | `568aabfc98615b832027fb4f321833b527ebe612f5a80a294d04fc94861f6701` | `CVE-2023-24489` | Unknown |
| 694 | `cisa_kev-9d28a595b3aa8749` | `1513f69468952dd3adb706aac5b6eb74cfdec6be2fcad7f812f7fe54fc8d4df5` | `CVE-2013-1331` | Unknown |
| 833 | `cisa_kev-8ccdf7d7ea1f79bc` | `3ccadd9b320c91fa56b2edea7b47587fd54a67c620d9f04b791bae964a2cf93c` | `CVE-2016-10174` | Unknown |
| 972 | `cisa_kev-bff9a75937942118` | `d4a25ab135d96966f4da2f21fbc57b2200a14ecc362a8920718aadf65a284e6d` | `CVE-2020-17530` | Unknown |
| 1111 | `cisa_kev-464b3570944309ab` | `ef982b649277bb2da29ea829bd1247a93d2133dcd6f748b37f1c2670157172c9` | `CVE-2020-10189` | Unknown |
| 20 | `cisa_kev-ad9177dd52328281` | `924c9aea2207f0d686da3104de8083172ed1d5117e3192cc511a6ad9cf1c4ebd` | `CVE-2024-10441` | Known |

## Remaining limitations

A literal field-presence check of all 1,112 train records found four mismatches
caused by Unicode hyphen and whitespace normalization, matching the v1
pattern. Two descriptions still contain chained CVE identifiers with Unicode
hyphens; the revised benchmark screen normalizes those variants, but external
ASCII-only extractors may not. Test output canonicalization separately if
machine-readable identifiers are a requirement.

The manifest records 565 near-duplicate removals and four benchmark-identifier
removals out of 1,810 inputs. The 565 require examination for false positives;
shared templated wording may bias a near-duplicate signal, and different CVEs
are not interchangeable solely because their descriptions resemble one
another. This review did not independently audit those 565 decisions. The
13-gram and identifier screens cannot establish absence of semantic or external
benchmark contamination. The summary deliberately omits remediation details
and vendor links, and a historical catalog cannot substitute for the current
vendor advisory, asset inventory, or current CISA guidance.
