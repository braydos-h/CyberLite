# AI technical review: NIST guidance v2 sample

The coordinating AI agent reviewed ten training records: the first record in
each of the first ten distinct control families in file order. The source
adapter was written by a separate agent, but the reviewer coordinated that
work; the two reviews may share model-family biases. This is not human review,
and this convenience sample is neither random nor representative. Validation
and test records were not reviewed or used as training seeds. The training-file
and record-content hashes, rubric scores and individual findings are in
`nist-guidance-v2-sample-ai.json`.

Four records are accepted **as faithful, clearly labeled source excerpts** by
this limited review; six are recommended for revision. These decisions do not
establish dataset-level or training readiness. The sample's main concerns are:

- AC-1, AU-1 and IR-1 repeat long policy-and-procedure boilerplate across
  families, reducing useful diversity for a small model. The existing SimHash
  gate did not remove these as near duplicates.
- AT-2(1)'s no-notice social-engineering exercise needs explicit organizational
  authorization and safeguards when presented as practical advice.
- IA-2(6)'s separate-device discussion should not be taken to establish
  phishing resistance or immunity to compromise.
- CA-2(1)'s long excerpt is difficult to use as a concise training example.

The earlier automated field-presence check supports attribution to the pinned
catalog but does not prove source truth or completeness. The full control,
organization-defined parameters, current guidance, privacy and license checks,
benchmark independence and actual human review remain necessary. No review
status was applied to the corpus and no training was run.

A follow-up exact, bounded response-only five-word-shingle audit compared all
200,661 pairs among the 634 training records: 20 pairs had Jaccard similarity
at least 0.70, six at least 0.75, and none at least 0.88. The counts are pairs,
not adjudicated duplicates or distinct records; lexical overlap is not proof of
semantic equivalence. No records were removed. AC-1/AU-1, AC-1/IR-1 and
AU-1/IR-1 had response-shingle similarities 0.7256, 0.7593 and 0.7610,
respectively. The input-hash-bound count report is
`docs/reports/nist-guidance-v2-response-similarity.json`.
