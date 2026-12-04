# Independent AI review: Go vulnerability pilot v6

An AI agent separate from the adapter author reviewed eight evenly spaced
training records at indices 0, 362, 723, 1,085, 1,447, 1,809, 2,170 and
2,532. This convenience sample is not representative and is not human review;
shared model-family biases remain possible. The version, training-file SHA-256,
record IDs, content hashes, scores and findings are in
`go-vulndb-v6-sample-ai.json`. Validation and test records were not inspected.

In this sample the earlier false modification-date claim is corrected: the
records identify the source timestamp as a placeholder rather than presenting
the zero timestamp as a real date. In a separate count-only comparison against
the pinned source, all 2,533 training records had the zero source timestamp,
and all 2,533 responses labeled it a placeholder; none displayed it as a
last-modified date. A pinned revision establishes which snapshot was used, not
the modification date of an individual advisory.

The adapter omitted a separate summary label in 1,899 of the 2,533 training
records. After whitespace normalization, both the original source summary and
description were present in every corresponding response: suppression did not
remove a distinct literal summary from this split. This field-presence check is
not factual or semantic verification. All 2,533 records also retained the exact
pinned source URL and revision, the source alias list, and research-only use
metadata. No record was marked human-reviewed. The ordinary record URL points
to a live advisory; the separate source-evidence URL binds the pinned source.

The eight sampled records remain recommended for revision or further source
review before training promotion. Four are little more than headlines, with
insufficient conditions or affected-version context for incident triage. The
other four include more of the source's mechanism, but affected ranges,
current vendor guidance and applicability are not independently verified. In
one detailed record the source description itself names a specific affected
release, while the wrapper says affected package ranges are omitted. The latter
should say **structured affected-package range fields** are omitted, so the
reader does not infer that no version information appears in the narrative.

This review verifies neither the upstream vulnerability claims nor their
current remediation, and cannot establish privacy, licensing, benchmark
independence or corpus-level technical quality. Findings and scores were not
applied to dataset review status. The source and all derivative splits remain
research-only and withheld from training.
