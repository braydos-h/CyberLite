# Go vulnerability database: candidate assessment

The [Go Vulnerability Database](https://github.com/golang/vulndb) contains
potentially useful Go ecosystem vulnerability and remediation metadata. The
snapshot is quarantined research input, not an accepted training corpus.

- Revision: `d8a8b1ad05e834fdd40b66c80c618ec7a557ba53`.
- Archive URL: `https://codeload.github.com/golang/vulndb/tar.gz/d8a8b1ad05e834fdd40b66c80c618ec7a557ba53`.
- Observed archive SHA-256:
  `9964aa4f8950fd01b0835b21aa29d6ce16075aa13219afbb9d92197177474d93`.
- The pinned [README](https://github.com/golang/vulndb/blob/d8a8b1ad05e834fdd40b66c80c618ec7a557ba53/README.md),
  [root LICENSE](https://github.com/golang/vulndb/blob/d8a8b1ad05e834fdd40b66c80c618ec7a557ba53/LICENSE),
  and [data/LICENSE](https://github.com/golang/vulndb/blob/d8a8b1ad05e834fdd40b66c80c618ec7a557ba53/data/LICENSE)
  state that database entries are CC BY 4.0; attribution and change indications
  are required where applicable. The [data/NOTICES](https://github.com/golang/vulndb/blob/d8a8b1ad05e834fdd40b66c80c618ec7a557ba53/data/NOTICES)
  names CVE and GitHub advisories as upstream sources. File-level third-party
  rights and required notices need review; the code license is separate.
- The count-only audit read 4,885 OSV JSON entries (9,329,252 uncompressed
  bytes). All had a summary and details; 20 were withdrawn, 510 had credits,
  38 contained an email-like string, and 4,443 contained a CVE-like identifier.
  These counts may overlap. The entries are not demonstrated unique training
  examples, and email-like matches are not necessarily private information.
- One candidate shared an exact CVE identifier with at least one of the six
  locally available benchmark files, and six shared one with the CISA v6 pilot. No identifying
  source or benchmark content was written in the report. These are
  candidate-level counts, not counts of distinct vulnerabilities. CyberSecEval
  and the historical master were unavailable; paraphrases and shared advisory
  text are not detected. See `go-vulndb-candidate-counts-v2.json` for input hashes.
- A follow-up count found 4,090 entries with at least one `fixed` range event,
  1,010 with multiple affected-package objects, and four without references.
  A fixed event applies to its specific range and package; it does not establish
  that a single version fixes every affected package or configuration. The
  original count report remains unchanged as historical evidence.

To reproduce, first obtain the archive at the URL above into the ignored raw
directory, verify its SHA-256, and provide the same six benchmark files and CISA
v6 splits. Then run:

```bash
python scripts/audit_go_vulndb.py \
  --archive data/raw/golang-vulndb-research/source.tar.gz \
  --sha256 9964aa4f8950fd01b0835b21aa29d6ce16075aa13219afbb9d92197177474d93 \
  --eval-dir data/evaluation --cisa-dir data/processed/cisa-kev-v6 \
  --output docs/reports/go-vulndb-candidate-counts-v2.json
```

The audit reads archive members without extraction and exports only counts.
Before integration, build and test a source-specific adapter, preserve attribution
and required upstream notices, exclude withdrawn and problematic records, handle
contact fields and sensitive text, apply group-aware cross-source and benchmark
isolation, and independently review technical claims and remediation. A
count-only overlap check is not a substitute for those gates. Zero entries have
been exported or approved by this assessment.
