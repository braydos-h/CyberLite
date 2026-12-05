# Independent AI review: Dolly context-free v2 sample

An AI reviewer separate from the adapter author examined eight evenly spaced records in the 6,174-record training split at indices 0, 881, 1763, 2645, 3527, 4409, 5291, 6173. This is a convenience sample, not a representative estimate, and is not human technical review. Validation, test and benchmark examples were not inspected. The training-file hash, record IDs, record-text hashes, scores and findings are in `dolly15k-v2-sample-ai.json`.

Two sampled answers have material correctness failures: the polygon definition is mathematically wrong, and the Moon-phase explanation confuses a new moon with an eclipse. The Phillips-curve answer is directionally sound but blurs wage growth and price inflation. The Shakespeare list has a title problem and needs a stated inclusion standard.

The sample also includes claims that need context or correction: a 14-day travel plan that does not reconcile its duration and relies on undated logistics; a time-relative social-media anecdote presented as proof of a rule violation; advice about loneliness that conflates it with depression and is too prescriptive; and a golf schedule claim that does not account for varying dates. These concerns make the sample a weak factual-reliability signal for broad retention, even though it covers general topics and several instruction styles.

No obvious personal contact information or credentials were observed in this small sample. That does not establish corpus-wide privacy or safety. The source card reports employee authorship and an instruction not to use generative AI; this is publisher-reported provenance, not verification of answer correctness. The records lack per-answer citations, and generic source attribution does not settle CC BY-SA obligations or factual grounding.

All eight records are recommended for revision or quarantine. No review labels were applied to the dataset. This review does not grant licensing clearance, establish human review, or approve training use.
