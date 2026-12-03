# Go security source pilot v1

The Go Authors' [Security Best Practices for Go Developers](https://go.dev/doc/security/best-practices)
provides first-party Go development guidance. This pilot selects only the
vulnerability scanning and dependency maintenance sections from revision
`0eef789c9f9a7cc074eab1b3fb2d96baea282546`. The 5,004-byte source's pinned
SHA-256 is `9f1184cde64388824a4d5cb19ee5938b3fe75ce5b5378ee2475552b8da6dcbe4`.
The [BSD-3-Clause license](https://github.com/golang/website/blob/0eef789c9f9a7cc074eab1b3fb2d96baea282546/LICENSE)
requires preservation of the copyright notice, conditions and disclaimer upon
redistribution; it also prohibits using contributor names for endorsement.
Follow linked material only after separate provenance and license review.

Rebuild with `python scripts/prepare_dataset.py --config configs/dataset_go_security_v1.yaml`;
add `--offline` to use a verified cached download. The first build yielded two
accepted source-section extracts and zero pipeline rejections; all five other
sections were deliberately excluded *before* assessment and are not counted as
rejections. They include introductory/navigation text and material requiring
further accuracy or privacy review. These extracts are automatically screened,
not independently or human reviewed, and their source claims must be checked
before model training. The records all belong to one source document and land
in the train split; this tiny standalone collection is not a balanced mixture
or an evaluation set. It has not been compared with the existing master corpus.

The locally present benchmark files yielded no 13-gram matches; SecEval and
CyberSecEval were unavailable for this build. Lexical checks do not detect
paraphrases or conceptual overlap. The tokenizer was unavailable locally and
the two records total an **estimated** 523 tokens using characters/4, not Qwen
token counts. The source page may occur in public code and security benchmarks;
additional contamination and source-level review are required before combining
this collection into training.
