# Go vulnerability pilot v5: independent AI provenance assessment

This assessment is by a separate AI agent from the adapter author. It is not
human review, legal advice, source approval, or authorization for training or
redistribution. It covers only the v5 training split; no validation, test, or
benchmark examples were inspected.

## Evidence inspected

- Dataset version: `reference-cve-isolated-c926a6d8d0990cec`.
- The 4,050-record v5 training file has SHA-256
  `adcb46c145484efde264feef5a346b270f4b5d2856743a60241d63a5f43d9515`.
- The pinned Go database archive has SHA-256
  `9964aa4f8950fd01b0835b21aa29d6ce16075aa13219afbb9d92197177474d93`
  at commit `d8a8b1ad05e834fdd40b66c80c618ec7a557ba53`.
- The pinned [Go README](https://github.com/golang/vulndb/blob/d8a8b1ad05e834fdd40b66c80c618ec7a557ba53/README.md)
  and [data license](https://github.com/golang/vulndb/blob/d8a8b1ad05e834fdd40b66c80c618ec7a557ba53/data/LICENSE)
  state that database entries are CC BY 4.0. The pinned [data notices](https://github.com/golang/vulndb/blob/d8a8b1ad05e834fdd40b66c80c618ec7a557ba53/data/NOTICES)
  identify CVE and the GitHub Advisory Database as upstream sources. The CVE
  terms link in that notice redirects to an archived site landing page, so it
  was not treated as evidence of current CVE terms.
- The [GitHub Advisory Database README](https://github.com/github/advisory-database/blob/bf333b953a7d03b137804c2d1d5168fda49851e0/README.md#license),
  at independently inspected commit `bf333b953a7d03b137804c2d1d5168fda49851e0`,
  describes that project as CC BY 4.0 and points to its
  [additional product terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#advisory-database).
  This inspected GitHub revision is not asserted to be the exact version used
  in the Go snapshot.

## Count-only comparison and implications

Using Go identifiers in the v5 training records, a local read-only join matched
all 4,050 records to JSON entries in the pinned archive. After applying the
repository's text normalization to each source field, the source summary and
the source details each appeared as substrings in all 4,050 corresponding
responses. This is a literal field-presence check, not a determination that
the claims are correct, complete, current, safe, or independently grounded.

Of the 4,050 source entries, 432 contained `credits`, and 4,047 contained
`references`. The experimental adapter does not copy either structured field.
Among those 4,050 source entries, 3,599 had an `ADVISORY` reference and 2,236
had a `FIX` reference; categories can overlap and counts are records, not
unique references. Omitted references limit assessment of upstream evidence and
remediation. Credits may identify vulnerability reporters rather than copyright
creators; their presence alone does not establish an attribution obligation, and
reproducing them can raise privacy concerns.

Each training record has a Go identifier, a pinned `source_version`, and a live
`pkg.go.dev` advisory URL. The archive and revision make the original entry
recoverable, but the live advisory URL can change and the adapter does not retain
the original structured references. A pinned per-entry OSV permalink or an
equivalent durable source pointer, plus a privacy-reviewed way to preserve
applicable creator, license, notice, and modification information, would improve
traceability. Preserve the source-level notices and evaluate third-party content
and applicable terms rather than assuming the generic Go attribution resolves
every obligation.

The local training gate currently restricts this candidate source to research.
Maintain that restriction until rights, privacy, evidence, technical correctness,
and independent review are resolved. This assessment does not mark any record
human reviewed or recommend promotion to training.
