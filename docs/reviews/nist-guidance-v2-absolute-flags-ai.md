# AI review: NIST v2 absolute-language flags

The coordinating AI agent reviewed all nine **training** records flagged by
the existing `unsupported_absolute_claim` heuristic. The adapter was written
by a separate agent, but the reviewer coordinated the broader work; shared
model-family blind spots are possible. This is not human review. The input
split hash, per-record content hashes, rubric scores and concrete findings are
in `nist-guidance-v2-absolute-flags-ai.json`. No test or validation record was
used as a training seed.

Five flags are recommended for acceptance as labeled source excerpts: their
matching phrases include qualifications such as “not always” or “no
guarantee,” rather than universal promises. Four need revision: linear
filtering and reference-monitor properties depend on architecture and verified
implementation assumptions; continuous protection describes a design goal
rather than unconditional practical assurance; and telecommunications priority
rules are jurisdiction- and time-specific and require a current-source check.
The review did not independently verify current FCC policy or all upstream
technical claims.

The earlier ten-record family sample and these nine records are disjoint: 19
of 634 training records have a recorded AI review across the two ledgers, with
nine limited excerpt acceptances and ten revision recommendations. These are
nonrepresentative targeted reviews, not a statistical quality estimate or
training approval. The decisions have not been applied to the dataset; human
review, source rights, benchmark coverage and remaining technical review are
still open.
