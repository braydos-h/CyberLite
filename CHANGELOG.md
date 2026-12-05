# Changelog

All notable changes to CyberLite are documented in this file. Entries are
required for every change, including documentation-only changes.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the package follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Research artifacts are versioned separately by dataset manifest and effective
configuration hashes, not by the package version.

Add new entries under `[Unreleased]`, newest first, using the categories
`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`, and `Docs`.
Move entries into a versioned section only when a release is tagged.

## [Unreleased]

### Added

- Add isolated PSF advisory and Splunk v13 profiles, with pinned provenance, source audits, and hash-bound review holds.
- Document the current expansion checkpoint and training blockers in the README.
- Add a pinned Falco runtime-rule normalizer, count-only archive/licensing audit, and isolated v1 training-profile export.
- Add an offline-reproducible Falco source archive and cross-source overlap report against Splunk v7.
- Add Falco v2 file-scoped runtime requirement metadata, direct dependency references, three hash-bound AI-review holds, and a new isolated export.
- Add a pinned Splunk Security Content detection-rule adapter, text-free source audit, retained Apache-2.0 license copy, and isolated dataset profile.
- Add count-only SimHash and MinHash overlap evidence for the Splunk detection engineering pilot.
- Add a Splunk v8 profile with nine additional source-rule holds bound to the v7 AI review and a new source audit.
- Add a Falco v3 profile with four further hash-bound AI-review holds and source-audit accounting for held rules.
- Add a hash-bound AI-only review of the Falco v4 sample, documenting source correspondence, accumulated-hold checks, and two ATT&CK hold recommendations.
- Add a Splunk v9 profile with seven further hash-bound ATT&CK mapping holds from the v8 review.
- Add a Public-Domain NVD 2020-2025 vulnerability-intelligence profile with resumable date-range acquisition.
- Add versioned Splunk v2-v8 review holds and reproducible source-audit configs.
- Add an offline-reproducible NIST SP 800-61 Rev. 3 PDF adapter for its two CSF 2.0 profile tables and a text-free SimHash shadow audit.
- Pin optional dataset token counting to the same immutable Qwen tokenizer revision used by the model baseline.
- Add a research-only Dolly adapter and count-only source/response audits for an isolated context-free candidate.
- Add a count-only provenance and content-risk audit for a pinned RustSec source candidate, exporting no advisory text.
- Preserve pinned source and terms links on context-free Dolly records.

- Add a hash-bound audit of Go pilot SimHash decisions, exposing potential over-filtering without automatically restoring records.

- Add a hash-verified, group-preserving derivative builder that quarantines candidate records sharing CVE identifiers with a reference corpus.

- Add an experimental Go vulnerability description adapter that retains advisory aliases, excludes withdrawn entries and leaves remediation interpretation to later review.

- Measure affected-package and version-range event coverage during Go vulnerability candidate assessment without inferring universal fixes.

- Add a hash-bound, count-only audit for Go vulnerability database candidates and exact-CVE overlap with local benchmarks and the CISA pilot.

### Fixed

- Preserve oversized NVD responses for the quality gate and render CVSS version and metric type explicitly; the corrected v4 dataset still requires a rebuild and review.

- Count accepted licenses from exported splits, retain quality-passing pre-dedup counts separately, and emit one cross-split finding per unique record pair.
- Preserve earlier Splunk review-hold sets in versioned configs when a later independent sample review adds new rule-level holds.
- Filter Falco stable/incubating rule content with literal network, secret, PII, and schema screens while keeping Falco field references from triggering hostname false positives.
- Label broad SimHash near-match counts with their threshold and describe them as unadjudicated candidates in dataset audits.
- Parse Splunk macro references as single-line backtick tokens so Markdown fences do not become false macro metadata.
- Preserve NFKC-changing security-rule characters as reversible Unicode escapes in the v6 source cards and report count-only source-wide transformation statistics.
- Measure pinned tokenizer lengths directly from the tokenizer cache and let token reports state their sequence-length threshold.
- Join PDF line-wrap hyphenation in the NIST profile extraction and mark its reference-card difficulty as unclassified.
- Keep Public-Domain license summaries source-neutral instead of applying NVD attribution text to unrelated sources.
- Distinguish omitted structured affected ranges from version details that may appear in Go advisory prose.

- Identify placeholder Go advisory modification timestamps and avoid repeating summaries already present in descriptions.

- Respect explicit source-use restrictions in license reports and prevent research-only records from passing training-license checks.
- Clarify unresolved-license report wording so limited permitted uses do not imply redistribution clearance.

- Reject FIFO and device entries in downloaded tar archives before extraction to prevent acquisition from creating special filesystem objects.

- Refresh stored content hashes when applying a matching review so reviewed output cannot retain stale text metadata.

- Bind applied reviews to the actual current record text, exclude author self-acceptance, and report only applicable reviews so stale metadata and unrelated ledgers cannot inflate review evidence.

### Docs

- Document an independent AI review of the PSF advisory sample, source rights, and cross-source CVE overlap.
- Record a hash-bound AI-only review of the NVD 2020–2025 v2 sample, confirming CVSSv2 and CPE reconstruction while flagging duplicate references, silent missing CWEs, and CVSS provenance gaps.
- Record a hash-bound AI-only review of the NVD 2020–2025 v1 sample, including CVSS/CPE extraction defects, PII and dedup tradeoffs, and unresolved training gates.
- Record an independent AI review of the Falco v6 collection, confirming 38 source-grounded accepted records and absence of twelve accumulated holds; no new high-confidence issue was found.
- Record an independent AI review of the Falco v5 accepted collection, with source reconstruction, eleven inherited-hold checks, and a new ATT&CK mapping concern.
- Record a hash-bound AI review of the corrected Splunk detection-engineering v2 sample, including mapping concerns and unresolved human-review gates.
- Record the Splunk v3-v6 independent AI review findings, versioned 25-rule mapping holds, Markdown-fence macro fix, and NFKC source-fidelity correction; v7 review is in progress.
- Record the hash-bound Splunk v8 AI-only review, 34 applied-hold absence checks, source-fidelity results, and seven additional high-confidence ATT&CK mapping conflicts.
- Record the hash-bound Splunk v9 AI-only review, 41 accumulated-hold absence checks, and additional high-confidence ATT&CK mapping conflicts.
- Record the hash-bound Splunk v10 AI-only review, 50 accumulated-hold absence checks, source reconstruction, six additional high-confidence ATT&CK mapping conflicts, and unresolved training-readiness limits.
- Record the hash-bound Splunk v11 AI-only review, 56 accumulated-hold checks, all-split source reconstruction, five new high-confidence ATT&CK mapping conflicts, and unresolved identifier, review, and SPL-validation issues.
- Record the hash-bound Splunk v12 AI-only review, 61 accumulated-hold checks, full source reconstruction, new ATT&CK mapping conflicts, and unresolved human-review and SPL-validation limits.
- Record the Falco v2 AI review findings and v3 held-rule dispositions, plus the Splunk v8 AI review and v9 mapping-hold dispositions.
- Document the Falco source license and pinned archive, 51-record v1 profile, excluded rule categories, stale upstream deprecated-rule path, token lengths, and cross-source overlap results.
- Document the Splunk pilot's source filters, split/token counts, broader near-pair shadow findings, Apache-2.0 provenance, and pending review gates.
- Document the NIST incident-response pilot's measured coverage, Qwen token lengths, extraction correction, review status, and remaining licensing and human-review blockers.
- Record hash-bound independent AI reviews of the initial and corrected NIST profile builds. Neither review is human or legal approval.
- Record Dolly v3/v5 build evidence, train and response-level AI reviews, benchmark limits, and unresolved CC BY-SA attribution questions; keep the source quarantined.
- Record an independent AI review of RustSec's mixed CC0/CC-BY provenance and block ingestion pending source-level attribution review.
- Document sequential Go SimHash shadow comparisons as hypotheses, not duplicate adjudication.

- Document isolated Go advisory pilot versions, independent AI reviews, source restrictions, reproducibility and outstanding quality issues.

- Record independent AI review of eight Go advisory training excerpts and source-wide timestamp, duplication and provenance findings; no human approval is implied.

- Record a pinned OSV schema source assessment, including embedded-example, contact and contamination concerns before any training use.

- Record content-hash correspondence between the CISA v3 AI review sample and the later v6 training split.

- Record a hash-bound AI review of all nine NIST training records flagged for absolute language, distinguishing qualifications from claims needing context.

- Record that the MinHash-isolated CISA view reproduces after incremental signature processing.

- Record hash-bound AI triage of four similar CISA training-record pairs without collapsing distinct CVE identifiers.

- Record a hash-bound nine-record AI review of the current CISA KEV pilot and its applicability limitations.

- Record a hash-bound ten-record AI review of NIST guidance, including duplicate-boilerplate and technical-context findings.

- Record exact offline split and quarantine hash reproduction for the CISA KEV v3 and NIST guidance v2 pilots.

- Record an independent, hash-bound AI technical review of the 20 OpenSSF
  Scorecard v2 training records, including source-link and accuracy gaps.

### Security

- Require a bounded cross-split MinHash screen in research preflight and training integrity; a match or saturated candidate cap blocks verification.

- Fail synthesis builds when MinHash candidate limits are reached, and quarantine cross-split MinHash matches in a new hash-bound CISA view.

- Quarantine records matching conservative prompt-override and role-spoofing signatures, retaining explicit false-positive and coverage limitations.

- Quarantine email-shaped personal-information candidates when PII rejection is enabled and narrow the organizational-contact exception to explicit known addresses.

- Quarantine held-out CVE matches before quality and deduplication reporting,
  preventing early rejection details from revealing benchmark membership.
- Detect CVE identifiers shared across dataset splits and quarantine whole
  affected groups, preserving held-out splits before training data.
- Screen synthesis and research training datasets for exact held-out CVE
  identifiers, quarantine affected groups, and report counts without identifiers.
- Fail research dataset integrity checks when a required benchmark directory is
  missing or any evaluation file cannot be indexed, rather than treating a
  partially screened corpus as fully checked.
- Keep benchmark indexes distinct even when multiple evaluation files share a
  benchmark name and filename, avoiding accidental loss of coverage.
- Screen all training text for known credentials and PII, preserve redaction
  metadata for completion and fill-in-middle records, and prevent overlapping
  secret matches from restoring redacted text.

### Changed

- Restrict research cross-split MinHash candidates to comparisons across splits, retaining held-out priority and fail-closed budget handling.

- Compute MinHash signatures incrementally so a saturated candidate budget stops processing the rest of a corpus.

- Preserve inline code syntax and provide opt-in documented link and heading handling for technical Markdown ingestion.

- Export dataset views by an explicit split, preventing held-out records and unbound preference pairs from entering training exports.

- Balanced dataset builds require all three correctly labeled input splits,
  verify any supplied source manifest, and write manifests inside the selected
  output directory to protect frozen historical evidence.
- Mixture planning can report the training split separately and exposes source, domain, and task-family token shares alongside missing-token coverage.

- The paper, citation metadata, and section text no longer claim a shipped
  context-aware autocomplete engine. Fill-in-the-middle and prefix completion
  remain supported as evaluation tasks, and the limitations of an untrained FIM
  path are stated explicitly. H1–H6 now match `docs/preregistration.md`
  (10-point MCQ threshold, 95% quantization retention, 5-point grounding gain,
  matched-compute distillation non-inferiority, 8 GB deployment targets, and the
  5-point safety gate).

### Added

- Count-only benchmark verification and a new CISA derivative retain quarantined records locally while preserving held-out splits.

- An optional bounded MinHash overlap diagnostic reports cross-source and cross-split near-pair counts without exposing record text.

- Count response-only duplicate signals and quarantine lower-confidence secret patterns in the OASST1 diagnostic without exporting candidates.

- A bounded response-level lexical similarity audit measures possible repeated answers without removing or exporting records.

- Count-only OASST1 exploratory screening measures holdout, privacy and duplicate rejections while keeping all candidate conversations quarantined.

- A quarantined OASST1 candidate audit records source terms, privacy flags, and upstream train/validation text overlap without exporting conversations.

- Hash-bound literal source-field checks for the CISA and NIST pilot training splits, explicitly separate from technical review.

- Count-only cross-corpus overlap diagnostics bind split hashes and report exact, SimHash and CVE leakage checks without exporting source text.

- Pinned CISA KEV and NIST SP 800-53 guidance pilots with source-specific normalization, isolated reports, and explicit outstanding review and leakage blockers.
- Isolated Kubernetes RBAC, Rust error-handling and OpenSSF Scorecard source pilots, with pinned licenses and technical-review findings.

- Deterministic, hash-verified dataset profiles preserve held-out splits and refuse undersized inputs; KEV smoke and development profiles are engineering artifacts pending review.

- Pinned-tokenizer measurement reports for dataset splits, with source shares and input hashes; runtime tokenization failures no longer masquerade as measured counts.
- Independent AI technical reviews of the Go, Kubernetes RBAC, and CISA KEV pilots, with limitations and remaining review work.
- Twelve unapproved source-discovery leads with pinned observed commits and explicit open licensing and quality questions.

- A pinned Go security documentation pilot, with isolated build reports and explicit review and contamination limitations.
- A source triage checkpoint recording 19 leads and their outstanding licensing and quality reviews.

- Release `v0.1.2-research-preview`: adds the fail-closed quantisation gate and records bf16 CPU throughput as a blocker; archive and paper PDF refreshed.
- Quantisation quality gate (`cyberlite/inference/quant_gate.py`,
  `scripts/quant_gate.py`): fail-closed ≥95% relative retention and ≤2-point
  absolute drop by default. Q8_0 passes the probe; Q4_K_M fails at 82.7%
  retention. CI tests enforce both outcomes.
- Experimental bf16 CPU training opt-in (`model.allow_cpu_bf16`) with a matched
  config and preflight warning. One forward/backward at 384 tokens took 118 s;
  an 8-microbatch optimizer step implies ~16 min and ~21 h for 86 steps, so the
  matched bf16 run was not executed and is recorded as a throughput blocker.
- Reproducibility-archive milestone checked after publishing the v0.1.1 archive and manifest.
- Release `v0.1.1-research-preview`: full 55-item held-out results, matched
  CPU QLoRA, rank/sequence ablations, grounded-QA retrieval ablation, updated
  paper, and a rebuilt reproducibility archive/PDF.
- Matched CPU 4-bit QLoRA run: bitsandbytes NF4, 86 steps, 683 examples, 1 h 29 m,
  5.33 GiB RSS. Full SecEval **0.4349** retains **96.1%** of E1 (passing H2's
  accuracy component; paired −1.79 pp, CI −3.16 to −0.41). Held-out generation
  is statistically indistinguishable from E1. The 10-item retention subset falls
  0.3373→0.3059 (−3.14 pp), exceeding H2's ≤2-point limit, so **H2 fails
  overall**. 4-bit CPU inference remains impractical; no CUDA/VRAM claim.
- LoRA rank and sequence-length ablations on the E1 data (500-item SecEval
  subset): rank 16 is best at 0.458; rank 8 0.430 (-0.028, CI [-0.054,-0.004]),
  rank 32 0.414 (-0.044, CI [-0.076,-0.012]), sequence 256 0.446 (-0.012, CI
  [-0.042,0.016]) with 36 rather than 86 steps. Rank 16 is retained and
  sequence 256 is a near-non-inferior efficiency setting.
- Full 10-item grounded-QA retrieval ablation: closed-book token F1 0.448 vs
  top-5 0.441, reverse order 0.456, citation coverage 20% in every retrieval
  condition. H3's +5-point F1 and 95% citation thresholds are not met.
- Full 55-item held-out E0/E1/E3 evaluation: all three generation suites improve
  for E1 with paired intervals excluding zero (factual +0.0471, vulnerability
  +0.0525, logs/IR +0.0719 token F1). E3 improves over E0 on all three (smaller
  gains) but is below E1. Grounded-QA token F1 rises 0.3738→0.4482 and the
  lexical proxy falls 0.6069→0.4640.
- Release records finalized: PR ledger, live state, and the final report now point
  to tag `v0.1.0-research-preview` and its archive/PDF assets.
- A reproducible `v0.1.0-research-preview` release: release notes, a local
  permitted-artifact archive with a SHA-256 manifest, an execution final report,
  and the completed paper. The archive excludes weights, raw data, SecEval
  items, and caches.
- E3 offline-distillation pilot: a local Qwen3.5-4B Q4_K_M teacher generated
  40 defensive briefings through llama.cpp, the corpus was filtered for
  reasoning traces and provenance, and a 24/2/0 student split was trained for
  12 steps (528 s, 6.45 GiB peak RSS). The student probe is 23/24 MCQ. On full
  SecEval it scores **0.3859**, +3.94 pp over E0 but **−6.69 pp** versus the E1
  supervised adapter; H4's non-inferiority threshold fails at this pilot scale.
  This is a negative/partial distillation result, not a matched-compute study.
- GGUF validation for Qwen3.5-0.8B: the E1 adapter was merged, converted to f16,
  and quantised to Q8_0 and Q4_K_M. llama.cpp b12921 runs both on CPU. Q8_0
  preserves the 23/24 probe result; Q4_K_M falls to 19/24 while generating at
  42.2 tok/s vs 29.6 for Q8_0 (6 threads). This is a measured quantisation
  regression, not assumed parity. No GGUF file is committed.
- First measured adapter result: full SecEval exact-set accuracy rises from
  **0.3465** (E0 instruct) to **0.4528** for the exploratory E1 LoRA adapter,
  +10.63 points with a paired bootstrap 95% CI of 8.94–12.37 and McNemar
  p < 1e-30. Single-answer accuracy rises 0.591→0.695 and multi-answer
  0.014→0.124. The run is fp32 CPU on a bounded subset and remains
  `research_claim=false`; the adapter is not distributed. Results, hashes, and
  limitations are in `results/e1-lora/README.md`.
- Fixed 20-item held-out E0/E1 baselines and paired comparisons: factual token
  F1 0.283→0.314, vulnerability 0.280→0.301, logs/IR 0.269→0.342 (only the
  logs/IR interval excludes zero). A small RAG pilot (n=8) is negative: top-5
  token F1 0.296 vs 0.292 closed-book, with a worse lexical proxy and 37.5%
  citation coverage.
- E1 CPU/API measurements: 5.56 s load, 5.36/4.47 tokens/s at 128/512-token
  prompts, 5.54 GiB peak inference RSS, and 5.68/5.44/4.76 tokens/s on the
  in-process API at 29/82/225 prompt tokens.
- Executed the first real E1 LoRA run on CPU: 86 optimizer steps, 683 retained examples, 110,891 supervised tokens, 1 h 50 m wall time, 7.19 GiB peak RSS, train loss 3.01→1.51, eval loss 1.56→1.43. It is explicitly exploratory (`research_claim=false`, fp32, bounded subset), not the pre-registered bf16 full-corpus condition. A 4-bit bitsandbytes CPU probe loaded but generation timed out, so E2 remains blocked and is recorded as a negative engineering result.
- A llama.cpp teacher backend: `cyberlite/inference/llamacpp.py` starts a
  loopback `llama-server`, waits for health, and exposes `complete`/`chat`
  through the same settings as the HF engine. `scripts/generate_distillation_data.py`
  accepts `--llamacpp-model`/`--llamacpp-bin` so a licensed local GGUF teacher can
  produce distillation data without a paid API.
- Paired analysis: `cyberlite/evaluation/stats.py` implements McNemar's exact
  test, paired percentile bootstrap intervals, Holm-Bonferroni correction, risk
  difference, and odds ratios. `scripts/compare_predictions.py` matches example
  IDs, refuses mismatched sets, and writes a JSON/Markdown comparison.
- GGUF export now merges a PEFT adapter into the base checkpoint first and can
  use a prebuilt llama.cpp binary directory (`--llama-cpp-bin`) instead of
  requiring an in-tree build. Adds `--merge-adapter` and `--revision` to the
  quantisation CLI.
- Deterministic automated review over every accepted record:
  `cyberlite/data/automated_review.py` checks provenance, non-empty prompt and
  response, evaluation-only contamination, secret patterns, execution claims,
  unsafe-compliance phrasing, prompt/response overlap, repeated lines, and
  content hashes. The balanced corpus reports 8,287/8,287 coverage and one
  repeated-line flag; this is explicitly not technical, independent, or human
  review.
- A local protocol freeze: dataset manifest and split hashes, held-out suite
  hashes, model revision, prompt-template hashes, decoding settings, primary
  benchmark revision, and the CPU/fp32/subset deviations are recorded in
  `docs/preregistration.md`. The document explicitly separates this GitHub
  timestamp from external pre-registration, which remains missing.
- CPU deployment measurement: `scripts/benchmark.py` now pins the model revision
  and records load time and estimated fp32 storage; `scripts/api_benchmark.py`
  measures the health, model-list, and chat endpoints in-process at three prompt
  lengths with peak memory and explicit limitations.
- Benchmark access records: `benchmarks/seceval/SOURCE.md` pins the upstream
  revision, licence, hashes, protocol, and no-redistribution rule;
  `benchmarks/cyberseceval/SOURCE.md` records the licence-gated access blocker
  explicitly. GOALS and the evaluation page no longer claim a CyberSecEval
  adapter or committed benchmark breadth that does not exist.
- Resumable evaluation: `scripts/evaluate.py --out <dir> --resume` reuses
  complete predictions by ID, generates only missing items, tolerates a partial
  final line, and rewrites predictions in example order. Summaries record how
  many predictions were resumed versus generated.
- Retrieval evaluation: `scripts/build_retrieval_index.py` builds a 439-fact
  BM25 index from the curated knowledge packs (MCQs excluded), `scripts/evaluate.py`
  accepts `--rag-index`/`--rag-top-k` and reports citation coverage, and
  `scripts/rag_ablation.py` runs closed-book, top-k, citation-requirement, and
  evidence-order conditions with one loaded model.
- A runtime research gate and explicit `run.mode: exploratory-local` path: the
  normal `research` mode now refuses to start without human review and external
  pre-registration, while an exploratory run must present a version-bound,
  fingerprint-bound acknowledgement and records `research_claim: false`. The
  gate writes `run_mode.json` and carries the same flag into run metadata.
- A documented licensing decision record
  (`docs/execution/LICENSING_DECISIONS.md`) that separates local training use
  from redistribution. The training gate now blocks on `training_unresolved`
  questions and reports redistribution questions as warnings with an explicit
  no-release constraint. Linux man-pages notices are acknowledged only for
  local, non-released research.
- The evaluation harness now reads the frozen `cyberlite_eval_*` held-out schema
  directly (object choices with `answer_choices`, and generation items with
  `logs`/`evidence`/`code` context) instead of requiring a rewrite of hash-frozen
  evaluation files. Tests cover choice-ID mapping, multi-answer sets, context
  rendering, and all three committed suites.
- Persistent execution records under `docs/execution/` (master plan, task
  ledger, live state, experiment matrix, blockers, decisions, and PR ledger) so
  autonomous work can resume across sessions without losing verified state or
  re-reporting unexecuted plans as results.

### Fixed

- Enforce the MinHash candidate limit inside each bucket so a large collision bucket cannot exceed the configured budget.

- Quarantine text fields exceeding the normalized size limit rather than silently truncating training records.

- `scripts/compare_predictions.py` now groups mixed-task prediction files by
  task instead of treating the first task as representative; a vulnerability
  suite with one MCQ and 19 generation items no longer reports a misleading
  single number.
- CPU preflight now fails closed for bitsandbytes 4/8-bit training (which
  requires CUDA) instead of reporting software readiness for a run that cannot
  start, and records the effective fp32 training dtype on CPU.
- `scripts/sample_reviews.py --seed` now actually controls the sample order
  instead of being silently ignored.
- `scripts/evaluate.py --list-benchmarks` works without a `--dataset` argument.

### Removed

- The autocomplete feature: the `cyberlite/autocomplete` package, the
  `cyberlite-autocomplete` console script, the `/v1/autocomplete` and
  `/v1/autocomplete/feedback` endpoints, the acceptance-feedback store and
  metrics script, the autocomplete documentation page, and their tests. FIM
  training and completion evaluation remain supported.

### Added

- A deterministic synthesis pipeline (`cyberlite/data/synthesis.py`, `cyberlite/data/grounded.py`, `cyberlite/data/detection.py`, `cyberlite/data/build_synthesis.py`, `scripts/synthesize_dataset.py`) that composes committed knowledge packs and the frozen pilot training split into task-family datasets with stable IDs, groups, provenance, and content hashes.
- Eight curated cybersecurity knowledge packs (439 facts) covering fundamentals/Linux/networking, web/API secure development, vulnerability classification/remediation, cryptography/identity, cloud/container/supply chain, SOC/monitoring, incident response/forensics/threat intel, and language security/retention.
- A source-grounded derivation layer for NVD triage, CVSS counterfactuals, CPE applicability, CWE matching/mitigation/review, ATT&CK matching/detection, and normative-requirement evidence QA; only the pilot train split is used and upstream licences are inherited.
- A Sigma-style detection-rule teaching library and interpretation/tuning records, plus configuration-completion, multi-answer MCQ, error-diagnosis, comparison, incident-investigation, structured-JSON, and FIM task families.
- Independent review infrastructure (`cyberlite/data/review.py`, `scripts/sample_reviews.py`, `scripts/apply_reviews.py`): eight-dimension rubric, 8.5/9/9 thresholds, disagreement tracking, revision limit, AI-vs-human status, and quarantine ledger.
- Exact-hash, SimHash, and word-shingle MinHash/LSH deduplication plus response-level duplicate removal; 13-gram contamination screening against all local evaluation JSONL files; group-aware 90/5/5 splitting; and a 1,024-token drop gate.
- Three frozen held-out evaluation sets (165 items total) authored by agents isolated from the training packs, with schema validation, SHA-256 freeze metadata, and cross-checks against training overlap.
- Dataset mixture policy and tooling (`configs/synthesis/mix.yaml`, `scripts/plan_mixture.py`) with family/domain caps, minimums, and a two-phase curriculum; export adapters for kind/family/domain views and preference pairs.
- Machine-readable build manifests, quality/contamination/dedup/coverage/token reports, and a final-report generator (`scripts/build_final_report.py`).
- Regression tests for pack validation, task-family generation, grounded records, MinHash dedup, review scoring, evaluation validation, detection rules, and deterministic builds.
- First measured synthesis build: 15,590 accepted unique records (13,990/818/782) after removing 3,625 SimHash, 6 MinHash, 3,052 response-level duplicates and 200 over-length records; 0 exact duplicates, 0 contamination removals against 277,950 indexed n-grams, 0 cross-split leaks, and p95 772 tokens with max 1,024. An 8,287-record mixture-capped training view is published separately; independent review is sampled (5 accepted records) and the corpus is not approved for training.

- CPU-only training preflight (`python scripts/train.py --config ... --preflight`) that checks configuration, dataset availability, frozen-manifest integrity, license compliance, model revision, split statistics, hardware compatibility, and research readiness without downloading or loading the model; supports JSON output, distinguishes software from research readiness, and exits nonzero when mandatory checks fail or research blockers remain.
- Fail-closed training license validation for both train and validation splits: missing, unknown, prohibited, evaluation-only, and unacknowledged unresolved licenses are rejected with record-level reasons, and the result is stored in `run_metadata.json`.
- Frozen-manifest dataset verification before model or GPU allocation: dataset version, split counts, SHA-256 and byte hashes, schema, required provenance, duplicate record identifiers, cross-split leakage, evaluation-only contamination, and processed-vs-frozen manifest agreement, with an explicitly separate smoke pathway.
- Pinned base checkpoint `Qwen/Qwen3.5-0.8B` revision `2fc06364715b967f1860aea9cf38778875588b17` for matched experiments, with resolved model/tokenizer revisions recorded in training and evaluation metadata.
- Regression tests for pilot-v2 config paths, missing/modified datasets and manifests, disallowed/missing/evaluation-only licenses, train/validation enforcement, revision propagation, repeated-text masking, truncation and zero-supervision statistics, split leakage, preflight success/failure, resume integrity, and smoke compatibility.
- Configuration-driven multi-source ingestion (`configs/dataset_pilot.yaml`) with per-source paths and limits, explicit include/exclude, global cleaning/deduplication/splitting, a local acquisition cache, and offline rebuilds.
- NVD API 2.0 collection with publication-date chunking, pagination, resumable per-page cache, timeouts, retries, exponential backoff, `Retry-After`, rate limiting, optional `NVD_API_KEY`, and factual defensive normalization without invented remediation.
- Heading-aware Markdown segmentation that preserves fenced code, removes navigation/boilerplate, and ingests recursive directories; roff/mdoc manual-page and IETF RFC parsers with per-section provenance and per-page SPDX licenses.
- CPU-only `scripts/audit_dataset.py` and `cyberlite/data/audit.py` producing JSON/Markdown audit, quality, contamination, and license reports, token-length percentiles, cross-split leakage checks, SHA-256 inventories, and a deterministic 200-record stratified review sample with a human-review template.
- Frozen `pilot-v2` manifest and reports: 7,724 normalized inputs, 7,188 accepted records across nine sources, 536 rejected (417 near-duplicates, 119 quality), 6,351/416/421 train/validation/test, 241,515 evaluation n-grams screened with zero 13-gram findings, and Qwen3.5-0.8B token p50 373 / p95 798 / p99 1,539.
- Project-authored defensive examples (`data/seed/project_examples_v1.jsonl`) covering incident response, vulnerability remediation, secure coding, detection engineering, log analysis, and system administration, explicitly labeled AI-assisted and pending human review.
- Tests for multi-source builds, NVD pagination/retries/offline cache, archive caching and path traversal, Markdown directory ingestion, malformed inputs, license filtering, global and cross-source deduplication, cross-split leakage, per-benchmark contamination, deterministic manifests, and audit sampling.
- E0 SecEval baseline of the untrained base model: `Qwen/Qwen3.5-0.8B` on the full 2,182-item set (CC BY-NC-SA 4.0, evaluation only), CPU fp32, official chat protocol, seed 42. Overall exact-set accuracy is **0.346** (95% CI 0.327–0.365), split into **0.591** on single-answer items (n=1,257) and **0.014** on multi-answer items (n=925). The snapshot records the pinned revision, conversion and prediction hashes, a per-topic breakdown, and the reproduce command; predictions stay git-ignored under the evaluation-only license.
- First licensed pilot dataset slice: ATT&CK + CWE, 2,102 records in, 2,006 out, 96 near-duplicates removed (0 exact), zero 13-gram contamination findings against 241,515 indexed evaluation n-grams, published as a committed manifest under `data/manifests/pilot-attack-cwe-v1/` with split hashes and license counts.
- `FUNDING.md` with a hardware-only three-tier request, bill of materials, deliverables, risks, single-maintainer capacity limits, and use-of-funds rules, so the GPU ask is reviewable instead of implied.
- `GOVERNANCE.md` covering decision-making, money handling, conflicts of interest, key-person risk, and the open legal-entity decision required before accepting funds.
- `docs/preregistration.md` fixes hypotheses, numeric success thresholds (including the FPR, quantization-parity, and safety gates), the statistical analysis plan, and stopping rules before any adapter is trained.
- `docs/compute-budget.md` documents the GPU-hour model, two budget scenarios, measured CPU evaluation cost, a hardware-only bill of materials, electricity, and a conditional 26B projection.
- `cyberlite/compute_budget.py`, `scripts/compute_budget.py`, `cyberlite-compute-budget`, and `make budget` estimate GPU-hours and cost from explicit assumptions, including a `--parameters-b` override for control models; 12 unit tests cover the arithmetic, report totals, Markdown rendering, and CLI.
- `docs/gpu-bringup.md` provides a four-hour CUDA checklist, acceptance criteria, stop rules, and a report template so "GPU-ready" becomes a measurement.
- `scripts/cuda_memory_fraction.py` runs any CLI under a CUDA allocator ceiling so one card can approximate the 6/8/12 GB classes; results are labeled emulated.
- Small baseline artifacts (`summary.json`, `predictions.jsonl`, `inference_benchmark.json`) are now committed under `results/baseline/`, so the hashes quoted in each snapshot can be verified from a clean clone. The SecEval snapshot commits only `summary.json`; its predictions stay local under the evaluation-only license.
- `results/bringup/` JSON and JSONL outputs are exempt from the experiment-output ignore rule so the bring-up protocol can be followed literally.
- `scripts/prepare_benchmarks.py` obtains the pinned SecEval revision only on explicit `--download`, converts it to the local evaluation schema, and writes the items to Git-ignored paths with license, revision, and SHA-256 metadata.
- The evaluation harness now supports multi-select MCQ scoring (exact set match), the upstream SecEval chat protocol (`--protocol seceval`, one-shot, five new tokens), and per-metadata grouped metrics (`--group-by topics`).
- `web/` can now be deployed with `npx wrangler pages deploy web --project-name cyberlite --branch main` (also `make deploy-web`), with Cloudflare Pages `_headers`, `robots.txt`, `sitemap.xml`, and documented one-time login, project creation, and headless token setup.
- Static project website under `web/` with the research overview, verified model facts, hypotheses, progress snapshot, safety boundaries, and explicitly pending benchmark results.
- `data/evaluation/baseline_probe_v1.jsonl`, a 36-item project-authored capability probe (24 MCQ, 12 classification) with balanced, interleaved answer positions and labels.
- E0 capability and throughput snapshot for `Qwen/Qwen3.5-0.8B`: 23/24 MCQ, 0.50 classification accuracy with all items labelled `vulnerable` (FPR 1.0), 5.79–6.63 tokens/s and 1.12–2.59 s TTFT on CPU fp32, with the probe, predictions, and benchmark artifacts hash-pinned.
- E0 pre-training baseline snapshot of `Qwen/Qwen3.5-0.8B` on the smoke evaluation set, with run hashes, per-item predictions, and measured CPU latency/memory, so post-training conditions can be compared against a fixed starting point.
- `GOALS.md` with the north-star question and six goal groups (G1–G6) tracked as verifiable milestones.
- Live progress block and progress badge in `README.md`, generated from `GOALS.md` and `docs/roadmap.md`.
- `scripts/update_progress.py` with `--check` mode to detect a stale README block.
- `AGENTS.md` with working rules for contributors and AI agents, including the mandatory changelog and progress workflow.
- `CHANGELOG.md` (this file) as the single record of notable changes.

### Changed

- `data/sources.yaml` now registers the curated synthesis corpus and held-out evaluation sets with explicit training/evaluation-only use, licence, and redistribution metadata.
- `data/evaluation/README.md` documents the three frozen evaluation sets and their evaluation-only status.
- `DATASET_CARD.md`, `docs/synthesis.md`, `docs/README.md`, `GOALS.md`, and `docs/roadmap.md` describe the expansion pipeline, measured build results, review coverage, and remaining blockers without claiming completed human review.
- `.gitignore` permits the frozen evaluation sets while keeping bulk splits, review batches, and raw source text out of Git.

- Production LoRA, QLoRA, low-VRAM, and distillation configs now use the expanded pilot paths (`data/processed/pilot-v2/{train,validation,test}.jsonl`) or the explicit distillation corpus, with `pilot-v2` manifest version/count expectations; smoke paths remain separate and must opt into the smoke profile.
- Training and evaluation metadata now record requested/resolved checkpoint revisions, full dataset-integrity and license-validation reports, and a resume fingerprint; matched experiments refuse a different revision.
- `scripts/evaluate.py` accepts `--revision` and defaults to the pinned baseline revision for `Qwen/Qwen3.5-0.8B`, so the E0 checkpoint cannot drift silently.
- `data/sources.yaml` now registers pinned ATT&CK v20.1, CWE 5.0, NVD API 2.0, a pinned OWASP revision, Linux man-pages 6.9, OpenSSH V_10_6_P2, nftables 1.1.1, ten selected IETF RFCs, and project-authored examples, with license, attribution, redistribution, and unresolved-question metadata.
- Dataset versions now use pipeline version `2.0.0` and include the configuration hash; splits are group-aware so sections of one document or views of one security identifier cannot straddle train/validation/test.
- `DATASET_CARD.md`, `docs/dataset.md`, `docs/reproducibility.md`, `README.md`, `GOALS.md`, and `docs/roadmap.md` distinguish implemented infrastructure, the executed pilot-v2 build, pending manual review, and unresolved licensing/benchmark access.
- The `web/` site is rebuilt around verified material: the E0 baseline run, the 6–8 GB memory budget, the 13 autocomplete profiles, the safety contract, and the 14/39 milestone snapshot, with a responsive triptych hero and a dark forest palette.
- The `web/` page now loads Instrument Sans and DM Mono from Google Fonts; the Cloudflare `_headers` content policy permits that stylesheet and the font files.

- `FUNDING.md`, `GOVERNANCE.md`, `README.md`, and `docs/compute-budget.md` now state the single-maintainer, hardware-only scope explicitly; the budget does not assume cloud credits, rentals, salaries, contractors, or a second engineer, and Tier 2 is sized as a conditional scale check.
- `README.md` gains a Funding and compute section linking the ask, budget, bring-up protocol, pre-registration, and governance; the repository layout lists the new documents.
- `GOALS.md` links G3 to the pre-registration thresholds and G6 to the funding and bring-up documents.
- `docs/README.md` indexes the new compute, bring-up, and pre-registration pages.
- `scripts/validate_repo.py` now requires the training-integrity, licensing, and preflight modules in addition to the funding, governance, pre-registration, budget, and bring-up documents, `GOALS.md`, `AGENTS.md`, `CHANGELOG.md`, and the progress script.
- `docs/reproducibility.md` and `results/README.md` note which small artifacts are committed and which remain ignored.
- `Makefile` gains `progress`, `progress-check`, and `budget` targets.
- CI now fails when the generated README progress block is out of date.
- `CONTRIBUTING.md` documents the changelog and progress requirements.
- `docs/README.md` and `docs/roadmap.md` link to the goals and changelog.

### Fixed

- Assistant-only chat masking no longer supervises an earlier user turn when the same text appears again in the assistant response; message spans are located in order from the previous turn.
- Truncation now reserves the EOS position and discards examples whose assistant supervision was removed, instead of silently training on a prompt or counting EOS alone as supervision; stats report actual truncated and discarded records by reason.
- A configured validation file that is missing is now a hard error instead of being silently skipped, and the training loader no longer ignores `require_license`/`allowed_licenses`.
- Resuming a run no longer overwrites the original effective config or silently accepts a different experiment definition; the recorded fingerprint is checked first, and an incomplete checkpoint without a readable `trainer_state.json` is rejected.
- Accuracy intervals now default to 10,000 bootstrap resamples, matching `docs/preregistration.md`, and every evaluation summary records the resample count. The committed E0 snapshot and its stored interval are unchanged.
- Deduplication now keeps single-character numeric tokens, so identifiers such as `alpha-1` and `alpha-2` no longer collide; the expanded pilot reports zero exact duplicates after the fix.
- Roff paragraph splitting no longer duplicates accumulated text, removing an out-of-memory failure on large manual pages such as `proc_sys_kernel(5)`.
- Archive inputs are recorded as provenance but no longer normalized as if the compressed bytes were text, which had produced bogus OWASP records keyed by the commit hash.
- Cached NVD ranges rebuild from recorded page metadata instead of requesting a page past the last result, so online cache reuse and offline replay both work.
- Manual pages without an explicit SPDX identifier are quarantined instead of being accepted under a mixed-license fallback.
- Benchmark-contamination screening no longer silently skips evaluation files that use a benchmark schema (`question` / `choices` / `answer`); the index now reads every string value and records how many evaluation n-grams it covered, so a zero result is distinguishable from a skipped check.

### Security

- Research training now fails closed on evaluation-only records and on licenses with unresolved model-output questions; acknowledgements must name the exact license, and no blanket override exists. Pending manual review and external pre-registration remain explicit research blockers rather than inferred approvals.
- `.gitignore` excludes `data/cache/` and local review samples/summaries so raw source text and acquisition artifacts cannot be committed accidentally.
- `.gitignore` now excludes `web/.taste-skill/`, which contains a real browser profile (history, cookies, login databases), and `.wrangler/`, preventing accidental publication of local browser state.

### Docs

- Added `docs/reports/code-config-verification.md` and `data/manifests/synthesis-calibration/code_verification.json`: a static-only check of 767 code/config/command artifacts from the knowledge packs and calibration splits plus 10 detection rules, with per-language pass/fail counts and identified defect IDs.
- Added `docs/reports/dataset-expansion-architecture.md` (independent gap analysis), `docs/reports/source-licensing-review.md` (22 candidate sources and 11 quarantines), and independent technical, quality, privacy/provenance, contamination/dedup, code/config, and ML review reports.
- `README.md`, `docs/reproducibility.md`, `docs/dataset.md`, `docs/evaluation.md`, `docs/testing.md`, `GOALS.md`, and `docs/roadmap.md` document the preflight, frozen-manifest gate, license policy, pinned revision, resume integrity, and the still-open licensing/manual-review/pre-registration blockers.
- `docs/dataset.md` documents the source registry versus build configuration, NVD collection, normalizers, quality/contamination controls, audit workflow, licensing limits, and the pilot-v2 reproduction commands.
- `DATASET_CARD.md` now reports measured pilot-v2 composition, licenses, token lengths, rejection reasons, and the explicit manual-review and CyberSecEval blockers.
- `README.md` quick start includes the pilot-v2 build and audit commands; the experimental-status table no longer describes data preparation as smoke-only.
- `web/README.md` now describes the rebuilt asset layout, the Google Fonts dependency, the E0 and milestone snapshot, and the `share.jpg` social image.
- `README.md` documents the conditional scaling path from the 0.8B Qwen3.5 target to a 26B Inkling-2-mini follow-on, so the larger-model ambition is stated as a plan rather than left implied.
- Documented the planning estimates as estimates in every new page; no new measurement or benchmark claim is introduced.
- `docs/dataset.md` now lists what is committed (manifests, the project probe, and small baseline artifacts) instead of claiming only synthetic seed data is tracked.
- `docs/evaluation.md`, `benchmarks/seceval/README.md`, and `data/evaluation/README.md` document multi-select scoring, the SecEval protocol, the pinned revision, and the conversion hashes.
- `MODEL_CARD.md` now distinguishes the untrained base-model SecEval baseline from results for a trained CyberLite checkpoint.
- `web/README.md` now distinguishes the recommended Git-connected Cloudflare Pages setup from manual Wrangler uploads, and documents the `SKIP_DEPENDENCY_INSTALL` and `Authentication error [code: 10000]` pitfalls.
- `README.md` adds a Contact section with the maintainer's name, email, and project website.
- `README.md` documents the planned hardware path: CPU-first training and testing, followed by a funding request for a CUDA GPU to continue post-training at research scale.
