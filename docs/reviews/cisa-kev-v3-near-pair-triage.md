# CISA KEV v3 near-pair triage

A bounded MinHash/LSH diagnostic found four pairs in the CISA v3 train split at
five-word-shingle similarity at least 0.80. This coordinating AI agent compared
the paired catalog fields; the findings and hashes are in
`cisa-kev-v3-near-pair-triage.json`. All four pairs have different CVE
identifiers; two pairs have byte-identical short descriptions. Similar
wording does not establish that two CVEs are the same flaw, that either CVE is
applicable to an asset, or that one record can safely be deleted. The pairs
remain flagged for source-specific technical review; no records were removed.

This is AI-assisted descriptive triage, not human review, a complete semantic
search, or a training-readiness decision. MinHash/LSH can miss candidate pairs,
and the diagnostic has a finite candidate cap. The review reads only the
training split and does not move or inspect held-out records as training seeds.
