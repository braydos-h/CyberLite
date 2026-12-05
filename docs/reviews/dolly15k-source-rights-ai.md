# Dolly 15k: independent AI source and rights review

This is an AI research review, not legal advice or human technical review. It
does not approve the dataset for training or redistribution.

The publisher is Databricks, Inc. The [dataset card at pinned revision
`bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a`](https://huggingface.co/datasets/databricks/databricks-dolly-15k/blob/bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a/README.md)
states that the dataset is licensed under [CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/legalcode),
and explicitly lists language-model training among intended uses. The card
states that Databricks employees were instructed to write examples without
using generative AI. That is publisher-reported authorship, not evidence that
each record was independently verified or human-reviewed for technical
correctness, privacy, or training suitability.

The [pinned source JSONL](https://huggingface.co/datasets/databricks/databricks-dolly-15k/blob/bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a/databricks-dolly-15k.jsonl)
has 13,085,339 bytes. Its locally measured SHA-256,
`2df9083338b4abd6bceb5635764dab5d833b393b55759dffb0959b6fcbf794ec`,
matches the LFS object hash published in the pinned Hugging Face tree. A
count-only inspection of that file found 15,011 records, with only `category`,
`context`, `instruction`, and `response` keys. There is no dedicated field for
the original Wikipedia article URL, revision, source, or attribution.

The publisher says that some contexts were copied from Wikipedia for closed
question answering, information extraction, and summarization. All 4,467
nonempty contexts occur in those categories: 1,773, 1,506, and 1,188 records,
respectively. A literal `wikipedia.org/` string occurs in 59 context fields;
those strings could be incidental links and have not been verified as links to
the source articles. These counts do not establish how many passages can be
individually attributed or whether other fields contain third-party material.

The card supplies a general credit to Wikipedia editors and contributors.
Attribution and share-alike obligations must be evaluated for the actual
licensed passages and any proposed derived distribution. The missing
record-level article and revision information is a concrete provenance gap;
this review does not determine whether the publisher's generic attribution is
legally sufficient for every passage. The applicability of share-alike to a
derived corpus, model weights, and other downstream outputs remains unresolved
for the project's intended distribution. Removing the context field alone does
not establish that corresponding answers have no copyright or factual
dependence on it.

The card's statement that no private identifiers are known is not a privacy
audit. Benchmark contamination, attribution, source rights, content quality,
privacy, and actual human review remain separate requirements. No source text
or example is reproduced in this review.
