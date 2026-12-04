# NIST SP 800-53 guidance pilot

This isolated pilot extracts selected guidance from NIST's OSCAL SP 800-53
Rev. 5 catalog version 5.2.0, pinned at repository commit
`f0de6d8d8c059d374f15e0ae07508d82e370fc1d` and SHA-256
`1cbaf5f25aa1c70610324e278323f1d3be380b9183a0e1f44074976d5da55291`.
The [OSCAL repository license](https://github.com/usnistgov/oscal-content/blob/f0de6d8d8c059d374f15e0ae07508d82e370fc1d/LICENSE.md)
identifies US government work and dedicates it under CC0 1.0. Linked external
content is not acquired; do not imply NIST endorsement.

The adapter selects guidance prose, rejects entries with explicit placeholders,
links or disallowed references, preserves published control labels, and groups
related control enhancements. It does not reproduce full control statements,
parameter values or assessment procedures. An excerpt is not a complete control
implementation and needs to be read in the context of the current publication.
The v1 adapter incorrectly displayed internal OSCAL identifiers as published
labels; v2 corrects this and v1 remains historical evidence.

The v2 manifest reports 730 candidate extracts, 718 automatically screened
records (634 train, 45 validation, 39 test) and 12 near-duplicate removals.
Nine unsupported-absolute-claim warnings require technical review. Available
benchmark lexical and exact-CVE checks found no matches; CyberSecEval was not
available. The Qwen tokenizer measured 113,377 canonical-text tokens across
v2's train split, excluding training-template and packing overhead; see
`docs/reports/nist-guidance-v2-train-token-measurement.json`.

A coordinating AI reviewer examined ten v2 training records and all nine
absolute-language flags; the two samples are disjoint. Ten of the 19 reviewed
records were recommended for revision. Neither sample is human or representative. Broader technical and actual human review, cross-source
leakage checks against the
unavailable historical corpus, semantic contamination assessment, licensing
checks, and currentness review are still required. This is an exploratory
collection, not an approved training set. Rebuild to a new version if code,
source registry or inputs change:

```bash
python scripts/prepare_dataset.py --config configs/dataset_nist_guidance_v2.yaml
```
