# Independent AI review: CISA KEV pilot

**Review date:** 2026-12-03. **Reviewer:** independent AI agent, separate from
the integrating agent; this is not human review. This assessment is limited to
the pinned catalog and generated training split. It did not review test or
validation examples and does not authorize moving records between splits.
The catalog snapshot is dated 2026-11-30; it cannot establish present-day
asset exposure, remediation or exploit activity. It is evidence of catalog
contents, not independent verification of vulnerability claims.

Reviewed snapshot: `data/raw/cisa_kev/known_exploited_vulnerabilities.json`,
SHA-256 `c376a07bbfb5b1b9e59210b4836b47fa7bd3008671f74b925a62e5821538f69f`,
pinned [source](https://github.com/cisagov/kev-data/blob/cba9bd5ebbcdf6e914d9398f08009795aca87dec/known_exploited_vulnerabilities.json).
Reviewed training split: SHA-256
`065449d121712516d60bde186b01e2b96cb93fcaa67c5e01dca667e399d7a894`.
Response hashes below are SHA-256 of UTF-8 response text. A different build or
changed response requires a fresh review.

## Sample ledger

Eight evenly spaced zero-based indices from the 1,537 training records plus
the first record with `Known` ransomware status were selected. Each sample's
CVE, product, description, date added and status were compared with the
pinned catalog; all nine matched those fields literally. This is a targeted
sample, not a random or representative estimate of corpus quality. The
individual decision for each is **revise the task wording or explicitly state
that catalog fields were omitted**, for the corpus-wide completeness issue
below. No sample included a visible real credential or personal data; that is
not proof that the full dataset is free of sensitive information.

| Train index | Record ID | Response SHA-256 | CVE | Date added | Ransomware status |
|---:|---|---|---|---|---|
| 0 | `cisa_kev-1d2f790da9855522` | `614980eb185eb5316f0791ebcf326eb01a19d2cf9e2d87bed96fa2d82f8fc9d9` | `CVE-2026-125160` | 2026-11-30 | Unknown |
| 21 | `cisa_kev-de30b171f529b4dc` | `1d9781105e52eeb91fb5c1ebd083a711d1a77912376f6d0db9f28e27a3f6f7c2` | `CVE-2024-10441` | 2026-11-18 | Known |
| 219 | `cisa_kev-6b75d952a58e5b63` | `e413af49fd2eeeca8e58d1907f2b195a76a319e98b09dc1fd3c2688bede1b5c0` | `CVE-2026-35616` | 2026-04-06 | Unknown |
| 439 | `cisa_kev-6bf4793c42b60357` | `40683a7ac54ea7c16f08315fc1e0ede78f8612353f51d357caaf4cfe16ca9b26` | `CVE-2025-24985` | 2025-03-11 | Unknown |
| 659 | `cisa_kev-0275c25c366a004a` | `8bd8165f4e51f3e52235de29f78d5850e9a2b5beaf9c8fa485c4fb611d93def0` | `CVE-2023-33107` | 2023-12-05 | Unknown |
| 879 | `cisa_kev-cc302ad69d5a75ac` | `b25b0bddc2a99cbe7d1fb4bdbd25a6666bdbb721eb28cde01b7dbaa73b780f18` | `CVE-2021-30533` | 2022-06-27 | Unknown |
| 1099 | `cisa_kev-4e24c552ab8825fb` | `18a1c13375cc9a8b2fe9f0c51a98a82bbf76d5d7d8a81a15b90eb1a17df5f70a` | `CVE-2016-11021` | 2022-03-25 | Unknown |
| 1319 | `cisa_kev-8e5272e723f429c4` | `9b990953f2415043f47904e86e178f988f047a9fc7e055d3b87b2ea8782a6b03` | `CVE-2018-11776` | 2021-11-03 | Unknown |
| 1536 | `cisa_kev-7978bf606be55928` | `5eeeef8dd3d122010970487d3b2f93021c9c3c559a86ba7bbab6d653c9357fe3` | `CVE-2020-29583` | 2021-11-03 | Unknown |

## Findings

- The prompt asks broadly what the catalog records, but every generated answer
  omits catalog fields including `requiredAction`, `dueDate`, `forensicTriage`,
  and linked notes. This matters operationally: the catalog's entry for
  `CVE-2016-11021` says the impacted product is end of life and should be
  disconnected if still in use, while the response offers only generic advice
  to verify vendor guidance. A due date in the catalog is not automatically a
  deadline for every organization. Narrow the question to the fields actually
  included or explicitly state the omitted fields; any action derived from the
  source should preserve its scope, date, and currentness caveats.
- All sample answers identify the catalog version and warn that a listing is
  not proof of exposure on a particular asset. They correctly distinguish an
  `Unknown` ransomware-use value from evidence of no such use. A `Known`
  status is a catalog field, not proof that a particular asset has ransomware.
- A separate deterministic string-presence check on all 1,537 train records
  checked source vendor, product, description, date, ransomware status, and
  catalog version. Four records failed byte-literal containment due to Unicode
  and whitespace normalization; review found no changed meaning in those
  four. Two of them contain chained CVE identifiers with a non-ASCII hyphen
  (`CVE-2026-34486` and `CVE-2025-24813` records), which can break systems
  matching standard ASCII CVE identifiers. Preserve machine-readable IDs or
  canonicalize them in a future version and test extraction.
- Links to vendor advisories are not included, so independently checking
  exact versions and the latest mitigation requires navigating to the current
  source. No CVSS, affected-version enumeration, or independent patch analysis
  is supplied; do not infer these from the short descriptions.

No affected record has been changed in this review, and no human-reviewed
status is asserted. The aggregate source-field comparison is not a full
technical, privacy, license, or benchmark-contamination audit. The live
[CISA catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
and current vendor notices should be consulted before operational decisions.
