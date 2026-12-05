# Independent AI review: OpenSSF Scorecard v2

The AI reviewer inspected all 20 records in the training split against the
pinned Scorecard `docs/checks.md` source at revision
`4c48271472229429091d1e65621856a377c13982`. The machine-readable [review
ledger](openssf-scorecard-v2-independent-ai.json) records a decision,
explanation, rubric scores and training-text content hash for each record. It
also binds the full training JSONL and source document by SHA-256. This is AI
review, not human review. The train records, source and review were examined;
no validation, test or benchmark examples were used as review seeds. Both
validation and test splits in this source build are empty.

The ledger marks 19 records for revision and one accepted under the repository's
review rubric. This is a recommendation for the reviewed v2, not an applied
change to that frozen dataset or a completed training-readiness gate. Rebuild
revised material in a new version and re-review it against the exact new hashes.

The source text is pinned in metadata, but the prompts do not specify the
revision. This matters because check behavior, supported forges, scoring and
security recommendations can change. Review was based on the pinned text and
security reasoning, not execution of Scorecard against real repositories.

A simple comparison of inline Markdown links found that 18 of 20 source
sections lose at least one destination in the output. In particular, the SBOM
record has an empty standards bullet; the vulnerabilities record contains
"details ... found on ." and omits the destination for scanner documentation.
Several others tell the reader to follow instructions "here" without a usable
link. The link count excludes reference-style links and does not prove that all
other source structure survived. Complete sentences at the ends of records do
not establish that no middle content was omitted.

Some caveats originate in the upstream wording itself. The workflow record
states token and secret exposure too broadly without the relevant event and
permission conditions; the signed-release record implies that signing alone
establishes provenance, although the check explicitly does not verify
signatures. The binary-artifact and vulnerability records use categorical
claims that need qualification, and a webhook secret alone does not establish
signature validation. Preserve the upstream citation when correcting these
claims, and make any added context clearly distinguishable from source text.

Pattern-based checks found no secret or PII matches in the 20 record texts.
These checks are incomplete and cannot establish that privacy or credential
risks are absent. The review did not evaluate the whole corpus, source license
compatibility, general model performance, or held-out evaluation quality.
