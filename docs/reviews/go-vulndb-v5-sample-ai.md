# Independent AI review: Go vulnerability pilot v5

An AI agent separate from the source-adapter author reviewed eight evenly
spaced records in the 4,050-record training file, at indices 0, 578, 1,157,
1,735, 2,314, 2,892, 3,471 and 4,049. The sample is a convenience sample, not
a representative estimate, and shared model-family biases remain possible.
It is not human review. The dataset version, training-file hash, record IDs,
content hashes, rubric scores and individual findings are recorded in
`go-vulndb-v5-sample-ai.json`. No validation or test records were inspected.

All eight records are recommended for revision. Each labels the upstream
`0001-01-01T00:00:00Z` placeholder as a real last-modified date, producing a
misleading claim. An exact comparison against the pinned source entries found
that **all 4,050 training records** have this placeholder in the source
`modified` field. Remove the claim rather than displaying the placeholder as a
date. A pinned commit or content hash identifies the acquired snapshot; it
does not establish the date an individual advisory was last modified. Do not
blindly substitute `published`: 3,837 of the same 4,050 source entries have
the corresponding zero timestamp in that field as well.

Five of the eight sampled entries have a description identical to the summary.
Across the full training split, the normalized summary and description match in
2,974 of 4,050 source entries. These are source-level repetitions, not proof
that all 2,974 records are duplicate records. Repeating both fields adds little
information to these examples. The adapter correctly warns that affected
package ranges and remediation are omitted, but many fragments remain too
sparse for standalone incident or remediation advice. Even a fixed event needs
to be interpreted within its own affected package and version range.

The same source-field comparison found the normalized summary and description
literally present in the corresponding response for all 4,050 records; this
checks field preservation, not factual correctness, currency, licensing, privacy
or whether the source is complete. Eight sample records do not establish the
absence of sensitive information or harmful content in the corpus. Their
underlying claims were not independently verified against vendor advisories.
The records remain research-only; these recommendations have not been applied
as review status and do not satisfy the human-review or training gates.
