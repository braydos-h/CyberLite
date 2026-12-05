# Falco runtime detection rules pilot

This source is a separate, versioned defensive detection collection. It is not
merged into the historical balanced corpus.

## Provenance and license

- Publisher: The Falco Authors, [`falcosecurity/rules`](https://github.com/falcosecurity/rules).
- Revision: `e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428`, observed on 2026-12-05.
- Pinned archive: 278,689 bytes; SHA-256
  `9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268`.
- License: Apache-2.0. The archive root `LICENSE` is retained verbatim at
  [`data/licenses/falco-rules-e7b066bf-LICENSE`](data/licenses/falco-rules-e7b066bf-LICENSE),
  SHA-256 `f65bbfe8deb986105063c967001b84c00232c31ea4b28564d54b5133435c6453`.
  The selected rule files carry Apache-2.0 SPDX headers, and the upstream
  registry lists the same license. Upstream contribution guidance requires
  rules to use Apache-2.0. Attribution is retained; Falco and CNCF marks must
  not imply endorsement.
- The upstream registry contains a stale path for its deprecated rule file:
  it declares `rules/falco-deprecated_rules.yaml`, while the pinned archive
  stores it under `archive/`. That file is excluded from the selected training
  inputs. The root license and per-file SPDX header agree on Apache-2.0.

The source audit is count-only and does not export rule descriptions or
conditions. See
[`falco-rules-source-audit-v1.json`](reports/falco-rules-source-audit-v1.json)
for the archive, license, and per-file hashes.

## Selection and measured build

The pinned files contain 25 stable, 32 incubating, 39 sandbox, and 4 deprecated
detection rules. This policy accepts only enabled stable and incubating rules;
it excludes sandbox and deprecated rules, macros, lists, and archived
application rules. Of 57 enabled stable or incubating candidates, deterministic
checks excluded six rules with overlapping literal IPv4, URL, or common-TLD
hostname findings. Fifty-one source cards passed the source screens and the
dataset's configured one-bit duplicate gate. The separate dataset audit found
five threshold-3 SimHash near-candidate records; these candidates are not
adjudicated duplicates. The post-hoc, text-free report
[`falco-detection-engineering-v1-posthoc-audit-v1.json`](reports/falco-detection-engineering-v1-posthoc-audit-v1.json)
recomputes these counts with the threshold and method stated explicitly;
the historical v1 manifest and split files remain unchanged.

`falco-detection-engineering-v1` contains 51 records: 47 train, 2 validation,
and 2 test. The pipeline rejected zero records; the accepted records have
zero exact duplicates, zero near duplicates at the configured one-bit build
threshold, and zero secret redactions. All are Apache-2.0 and belong to the
`detection-engineering` task family. Difficulty is unclassified.

The train split contains 17,015 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 340, p90 478, p95
524, p99 768, max 768). No train record exceeds 1,024 tokens; token counts omit
chat-template overhead and packing.

An additional combined lexical screen covered these 51 records and the
Splunk v7 pilot (1,455 records). It found no exact cross-source duplicates,
cross-source SimHash near matches, or MinHash pairs. Across both collections it
reported 81 broader cross-split SimHash candidates and six MinHash candidates;
those candidates were not adjudicated. The check does not establish semantic
or historical-master independence. See
[`falco-splunk-cross-source-overlap-v1.json`](reports/falco-splunk-cross-source-overlap-v1.json).

## Normalization and limitations

Each card preserves the source description, condition expression, output
template, priority, maturity, tags, file, commit, archive checksum, and a
commit-pinned source URL. It labels conditions as unexecuted, leaves macros,
lists, plugin and engine requirements unresolved, and marks ATT&CK tags as
upstream and not independently verified. Rule maturity is upstream context;
it does not replace CyberLite technical review. A matching event is presented
as a detection signal, not proof of malicious activity.

The hash-bound v1 AI review matched all 40 sampled cards to their pinned
source fields but found three source-specific concerns. “Launch Suspicious
Network Tool on Host” describes container behavior while its condition
excludes containers. “Contact K8S API Server From Container” makes a claim
about non-profiled users while its visible condition relies on unexpanded
macros, and its ATT&CK tags need validation. “Unexpected UDP Traffic” also
needs validation of its ATT&CK tags. V2 holds all three records. The review
also found that v1 cards omitted the source-file runtime requirements.
[`Falco v1 AI review`](reviews/falco-detection-engineering-v1-independent-ai-review.md)
is not human, legal, or Falco runtime validation.

## V2 profile

V2 applies the three hash-bound holds above. The count-only source audit reports
57 enabled stable/incubating candidates, six deterministic network-literal
exclusions, 51 candidates after those screens, and 48 after review holds. The
pipeline rejects one additional record as a configured one-bit near duplicate
and accepts 47 records (43 train, 2 validation, 2 test). Exact duplicates are
zero. The separate threshold-3 audit reports six SimHash near-candidate
records, which remain unadjudicated.

V2 cards report engine and plugin requirements at the selected-rule-file
scope, carry versions declared by the configured Falco files, and list direct
macro/list references found in those files. References are not expanded and
the rules were not compiled or executed. The train split contains 19,480
canonical-text Qwen tokens (p50 427, p90 562, p95 625, p99 983, max 983),
with none above 1,024. A combined Falco v2/Splunk v8 check found zero exact,
cross-source SimHash, or cross-source MinHash pairs; it reports 76 broader
cross-split SimHash findings and six MinHash candidates, none cross-split. The
40-record v2 AI review matched every sampled card to the pinned YAML and raised
four source-claim concerns. V3 holds the four affected rules; human review
remains zero.

Hash-bound v2 artifacts: review sample
`457a465b8d4f928ef36efc275a9dee4636279ba99058372faec08a44f7cb5a43`, manifest
`97cfa60f5b2c886604c3d2e4bd491b7fdf6d15726e453737b32cc7a80931336a`, source
audit `e009e9357d2f4bb9b0ee18c52566839ec084f951089f02e395f41b29d4b31069`, and
config `8337cfa00cd027bf84385366e4313013e713ead38a721712b0c07dc865d685b0`.
The token and combined overlap reports are in `docs/reports/`.

No Falco engine or event simulation was run. The source audit’s content
screens are lexical heuristics, not correctness or false-positive validation.
This source-specific pilot has not been promoted into the balanced master.
Human technical review is still required by the project gate; AI review must
not be described as human review.

## V3 profile

V3 carries all seven report-hash-bound holds from the v1 and v2 AI reviews.
The source audit reports 57 enabled stable/incubating candidates, six
deterministic literal-network exclusions, 51 candidates after those screens,
and 44 after review holds. The build rejects one additional record at its
configured one-bit near-duplicate threshold and accepts 43 (40 train, 2
validation, 1 test). Exact duplicates are zero. The separate threshold-3
SimHash audit reports five unadjudicated near-candidate records.

The train split contains 17,674 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 425, p90 556, p95
609, p99 628, max 628); no train record exceeds 1,024 tokens. The v3 review
sample SHA-256 is
`f96903eb2b8d28c1d9017be2fe9401af5ed0a5bcae91aafc775292cb364e0cc2`, the
registered manifest is
`917ea39507213d9ba742e62f4441f8aa1bd072d4968fd92673178fbf06577052`, and the
effective config is
`8b1f7723a4763ad967cae0f12e2d9878f34d9f32e462298764d0c013333de3b2`.
The source audit, token, overlap, and AI-review artifacts are under
`docs/reports/` and `docs/reviews/`.

The combined v3/Splunk v9 lexical screen reports zero exact duplicates,
cross-source SimHash pairs, or cross-source MinHash pairs. It reports 76 broad
cross-split SimHash findings and six MinHash candidates, none cross-split;
these are not adjudicated duplicates. The v3 AI-only review matched all 40
sampled cards to the pinned source and added two source-level holds in v4:
`Network Connection outside Local Subnet` has an unsupported T1046 mapping,
and `Packet socket created in container` needs a bounded interpretation because
its condition does not detect CVE-2020-14386 exploitation. Human review is
zero. No Falco engine or event simulation was run, ATT&CK metadata remains
upstream, and this isolated pilot is not approved for training.

## V4 profile

V4 carries all nine report-hash-bound holds from the v1, v2, and v3 AI reviews.
The source audit retains 51 candidates after deterministic screens and 42
after holds; the build rejects one configured one-bit near duplicate and
accepts 41 (38 train, 2 validation, 1 test). Exact duplicates are zero; the
separate threshold-3 audit reports four unadjudicated SimHash near-candidate
records.

The train split contains 16,808 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17` (p50 425, p90 562, p95
625, p99 628, max 628); no train record exceeds 1,024 tokens. The review
sample SHA-256 is
`c2d36123b21fbcb82e90b08f21b7e7f30db65be08b4a820284c164867be58be1`, the
registered manifest is
`6949a0f57fe3a7c8889bd1fffdce4ac8f7ad7d6f91cf79a420caad7fe66d7a78`, the
source audit is
`1263fb210a4e058f3de4971f8c4e190cfd4dcfe5ec87330e1be3e1449e4fb40a`, and the
config is `d3f0c4d4c98d646a61d8d057761d0c211f15e31314c5a63abd296930db385562`.
The audit found no exact duplicate, benchmark match, cross-split leakage, or
group-split violation in the accepted records. Its broader threshold-3
candidate count remains unadjudicated.

The combined v4/Splunk v9 overlap report has zero exact, cross-source SimHash,
or cross-source MinHash pairs. It reports 76 broad cross-split SimHash
findings and six MinHash candidates, none cross-split; the approximate
candidate pairs remain unadjudicated. The v4 40-record AI review completed
with two additional rule-level mapping concerns, applied as hash-bound holds
in v5. Human review remains zero. The profile is research-only and not
approved for training.

## V6 profile

V6 carries twelve report-hash-bound holds across the v1-v5 AI reviews. The
source audit found 57 enabled stable/incubating candidates, excluded six
literal-network indicators, and left 39 candidates after source and review
screens. The build quarantined one configured one-bit near duplicate and
accepted 38 (35 train, 2 validation, 1 test); the manifest reports zero exact
duplicates. A separate threshold-3 dataset audit reports broad candidate
pairs that remain unadjudicated.

The train split contains 15,568 canonical-text Qwen tokens at tokenizer
revision `2fc06364715b967f1860aea9cf38778875588b17`. Its 40-record independent
AI review reconstructed all 38 accepted records and found all twelve holds
absent from accepted splits and quarantine; no new high-confidence issue was
reported. This confirms source correspondence for the inspected profile but
does not validate rule behavior, every ATT&CK tag, privacy, or licensing.
Falco rules were not compiled or executed, and human review remains zero.
V6 is research-only and not approved for training.

Hash-bound evidence: config SHA-256
`18a94287b85fbef22b5df0f7de0e63197869aec1886878b3581d114b4a622dd0`, sample
`74195ec01d1be7cc32c3f6b4a83fed071e6177e42a39046db16b62da95c05278`, manifest
`ca6aa572ebdbe610497c0278929428548de0c2a43a73bd040df467d4150f6ad5`, source
audit `f78a10b4367bd76a9d3a32867f1d7ec3085aa1e33e9887eced86551fdd7b2d75`,
dataset audit `c7c013972450db0cc2a7d72a8c31702224ca22386d81789474dd3bb478154e0d`,
and AI review `74cd73e8a1aad8487066f1b094c50f9681cd748234624963720a8a194e7f3143`.

## Rebuild

```bash
.venv/bin/python scripts/audit_falco_candidate.py \
  --archive data/cache/archives/falco-rules-e7b066bf.tar.gz \
  --sha256 9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268 \
  --revision e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428 \
  --out docs/reports/falco-rules-source-audit-v1.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_falco_detection_engineering_v1.yaml --offline --force
.venv/bin/python scripts/audit_dataset.py \
  --dataset data/processed/falco-detection-engineering-v1 \
  --review-out data/processed/falco-detection-engineering-v1/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/measure_dataset_tokens.py \
  --input data/processed/falco-detection-engineering-v1/train.jsonl \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --max-seq-len 1024 \
  --out docs/reports/falco-detection-engineering-v1-train-token-measurement.json
.venv/bin/python scripts/audit_falco_candidate.py \
  --archive data/cache/archives/falco-rules-e7b066bf.tar.gz \
  --sha256 9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268 \
  --revision e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428 \
  --apply-review-holds \
  --review-holds-config configs/dataset_falco_detection_engineering_v2.yaml \
  --out docs/reports/falco-rules-source-audit-v2.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_falco_detection_engineering_v2.yaml --offline --force
.venv/bin/python scripts/audit_dataset.py \
  --dataset data/processed/falco-detection-engineering-v2 \
  --review-out data/processed/falco-detection-engineering-v2/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/measure_dataset_tokens.py \
  --input data/processed/falco-detection-engineering-v2/train.jsonl \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --max-seq-len 1024 \
  --out docs/reports/falco-detection-engineering-v2-train-token-measurement.json
.venv/bin/python scripts/check_corpus_overlap.py \
  --splits-dir data/processed/falco-detection-engineering-v2 \
  --splits-dir data/processed/splunk-detection-engineering-v8 \
  --minhash --out docs/reports/falco-splunk-cross-source-overlap-v3.json
.venv/bin/python scripts/audit_falco_candidate.py \
  --archive data/cache/archives/falco-rules-e7b066bf.tar.gz \
  --sha256 9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268 \
  --revision e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428 \
  --apply-review-holds \
  --review-holds-config configs/dataset_falco_detection_engineering_v3.yaml \
  --out docs/reports/falco-rules-source-audit-v3.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_falco_detection_engineering_v3.yaml --offline --force
.venv/bin/python scripts/audit_dataset.py \
  --dataset data/processed/falco-detection-engineering-v3 \
  --review-out data/processed/falco-detection-engineering-v3/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/measure_dataset_tokens.py \
  --input data/processed/falco-detection-engineering-v3/train.jsonl \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --max-seq-len 1024 \
  --out docs/reports/falco-detection-engineering-v3-train-token-measurement.json
.venv/bin/python scripts/check_corpus_overlap.py \
  --splits-dir data/processed/falco-detection-engineering-v3 \
  --splits-dir data/processed/splunk-detection-engineering-v9 \
  --minhash --out docs/reports/falco-splunk-cross-source-overlap-v4.json
.venv/bin/python scripts/audit_falco_candidate.py \
  --archive data/cache/archives/falco-rules-e7b066bf.tar.gz \
  --sha256 9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268 \
  --revision e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428 \
  --apply-review-holds \
  --review-holds-config configs/dataset_falco_detection_engineering_v4.yaml \
  --out docs/reports/falco-rules-source-audit-v4.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_falco_detection_engineering_v4.yaml --offline --force
.venv/bin/python scripts/audit_dataset.py \
  --dataset data/processed/falco-detection-engineering-v4 \
  --review-out data/processed/falco-detection-engineering-v4/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/measure_dataset_tokens.py \
  --input data/processed/falco-detection-engineering-v4/train.jsonl \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --max-seq-len 1024 \
  --out docs/reports/falco-detection-engineering-v4-train-token-measurement.json
.venv/bin/python scripts/check_corpus_overlap.py \
  --splits-dir data/processed/falco-detection-engineering-v4 \
  --splits-dir data/processed/splunk-detection-engineering-v9 \
  --minhash --out docs/reports/falco-splunk-cross-source-overlap-v5.json
.venv/bin/python scripts/audit_falco_candidate.py \
  --archive data/cache/archives/falco-rules-e7b066bf.tar.gz \
  --sha256 9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268 \
  --revision e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428 \
  --apply-review-holds \
  --review-holds-config configs/dataset_falco_detection_engineering_v6.yaml \
  --out docs/reports/falco-rules-source-audit-v6.json
.venv/bin/python scripts/prepare_dataset.py \
  --config configs/dataset_falco_detection_engineering_v6.yaml --offline --force
.venv/bin/python scripts/audit_dataset.py \
  --dataset data/processed/falco-detection-engineering-v6 \
  --review-out data/processed/falco-detection-engineering-v6/review_samples.jsonl \
  --review-size 40 --seed 42 --max-seq-len 1024
.venv/bin/python scripts/measure_dataset_tokens.py \
  --input data/processed/falco-detection-engineering-v6/train.jsonl \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --max-seq-len 1024 \
  --out docs/reports/falco-detection-engineering-v6-train-token-measurement.json
.venv/bin/python scripts/check_corpus_overlap.py \
  --splits-dir data/processed/falco-detection-engineering-v6 \
  --splits-dir data/processed/splunk-detection-engineering-v11 \
  --minhash --out docs/reports/falco-splunk-cross-source-overlap-v8.json
```

The cache must contain the pinned archive and its verified extraction. The
offline rebuild reproduced the SHA-256 of train, validation, test, and empty
quarantine files exactly.
