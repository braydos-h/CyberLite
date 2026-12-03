# OASST1 general-retention candidate: quarantined

[OpenAssistant Conversations (OASST1)](https://huggingface.co/datasets/OpenAssistant/oasst1)
is a crowd-contributed multilingual conversation corpus from OpenAssistant,
collected through 2023-04-12. The dataset card and the pinned repository's
[license file](https://huggingface.co/datasets/OpenAssistant/oasst1/blob/fdf72ae0827c1cda404aff25b6603abec9e3399b/LICENSE)
identify Apache-2.0. The license generally permits use and redistribution with
notice and attribution obligations; the origins and rights of embedded
third-party material, privacy of individual contributions, and redistribution
of derived examples have not been independently verified. **This is a discovery
and quarantine, not approval for training or redistribution.**

The observed immutable dataset revision is
`fdf72ae0827c1cda404aff25b6603abec9e3399b`. Its train parquet is 39,516,251
bytes, SHA-256 `bbfadf5ed1278ba2208c837fdcad865adf65f5df55d80abadab2745db13fcb5e`;
the upstream validation parquet is 2,080,179 bytes, SHA-256
`24002597bb13a7edd42d92f773762f25e285f72c31a70449393d0ded1dc7b416`.
Both are kept locally under ignored raw data, not committed. The validation
split was read only to measure overlap; it is evaluation-only and must never
be used for training or as a synthetic seed.

The pinned card describes 84,437 train and 4,401 validation **messages**, not
independent instruction-response examples. A measured metadata audit found
9,846 training trees, 39,283 English-tagged train messages, 1,485 rows marked
deleted, 1,249 with negative review result, and 705 with unknown review result.
These categories can overlap. There were no duplicate message IDs or missing
parent IDs in the train split. Upstream labels marked 253 of 81,750 assessed
train messages above zero for PII; the meaning and severity of a nonzero score
are not adjudicated. Missing or zero labels are not evidence of safety.
The corpus can contain inaccurate, unsafe or sensitive material and prompt
injection; no content sample has been promoted or independently reviewed.

A preliminary metadata filter finds 24,002 English-tagged assistant/parent
pairs, 23,062 where both messages are positively reviewed and not deleted, and
19,957 where both also have assessed zero values for four selected upstream
labels (PII, inappropriate content, hate speech, sexual content). These pairs
can share conversation trees or answers. Those labels do not assess factual
correctness, all forms of harm, actual privacy risk or benchmark contamination;
**none is an accepted record**.

The two upstream splits had zero shared message IDs or tree IDs but **48
unique normalized exact-text hashes in common**. This includes short/common
text and is a leakage signal, not proof that all 48 are substantive. It does
not measure paraphrase overlap or overlap with CyberLite benchmarks. Tree-aware
normalization, removal of deleted/negative/unknown cases, privacy and safety
screening, source and third-party rights checks, contamination screening,
independent technical review and group-aware splits are required before any
subset can be proposed for use. Raw user IDs must not be exported into a
training record or committed. Neither the message count nor this audit counts
as accepted data.

The aggregate-only report is `oasst1-candidate-metadata-audit.json`. With
`pyarrow` installed and both pinned files acquired, reproduce it without
printing text or identifiers:

```bash
python scripts/audit_oasst_candidate.py \
  --train data/raw/oasst1_research/train.parquet \
  --validation data/raw/oasst1_research/validation.parquet \
  --out /tmp/oasst1-candidate-metadata-audit.json
```

A subsequent **in-memory, count-only** exploratory screen of the 19,957
metadata-filtered pairs removed 1,417 from trees with any train message matching
an upstream validation message exactly after normalization, 23 for email
patterns, 2,132 for existing quality, privacy or secret heuristics, seven exact
duplicates and 131 SimHash near duplicates. The available local 13-gram and
exact-CVE checks removed none of the surviving pairs. **16,247 remain after
these heuristics; none is accepted or exported.** Thresholds can produce both
false positives and false negatives. Local benchmark checks covered surviving
pairs, not every message in each tree, and CyberSecEval was unavailable. Names,
medical or contextual personal data, prompt injection, harmful content,
technical accuracy, third-party rights and semantic overlap remain unresolved.
The count-only, input-hash-bound report is `oasst1-candidate-screening.json`.

```bash
python scripts/screen_oasst_candidate.py \
  --train data/raw/oasst1_research/train.parquet \
  --validation data/raw/oasst1_research/validation.parquet \
  --eval-dir data/evaluation --out /tmp/oasst1-candidate-screening.json
```

A second count-only screen added conservative signatures for explicit prompt
instruction overrides and role spoofing. It flagged three candidate pairs and
left 16,245 after all sequential heuristics. One flagged pair was already
rejected by another earlier quality check in the previous screen, so the final
count fell by two. Signatures can flag benign quotations and miss attacks; the
flags are not adjudicated. No records were exported or approved. The historical
first report remains unchanged; the new report is
`oasst1-candidate-screening-v2.json`.

A further response-only diagnostic counted seven exact and 45 SimHash-near
answer matches among the 16,245 candidates remaining after the previous
heuristics. These are not adjudicated and were not removed. A subsequent,
stricter diagnostic also quarantined all detected secret-like patterns,
including lower-confidence entropy matches: 11 pairs were flagged at that stage
and 16,242 remained after all pair-level heuristics. Eight of those 11 would
already have failed another quality check; these are signatures, not confirmed
secrets. The current `oasst1-candidate-screening-v4.json` additionally reports
seven exact and 45 near response matches among those remaining, without removing
or approving them. No conversation is exported.

The v2 and v3 diagnostic reports document intermediate, uncommitted code states
and cannot be assumed reproducible with the current script. The v4 report is
bound to the input and benchmark hashes and the version of the script committed
with it. All reports are exploratory counts, not dataset versions or evidence
that contextual privacy, safety, factual accuracy, source rights, semantic
contamination or human review have been resolved.
