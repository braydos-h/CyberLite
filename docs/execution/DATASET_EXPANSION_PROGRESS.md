# Dataset expansion checkpoint

Status: in progress, 2026-12-03. Branch: `codex/dataset-quality-expansion`.
Base commit: `1f1f353`.

## Baseline and constraints

The frozen `synthesis-production-balanced` manifest reports 8,287 records
(7,418 train, 462 validation, 407 test); 4 independently AI-reviewed, 8,260
automated-screened, 23 pending human review. NVD accounts for 3,431 records.
The manifest reports zero cross-split findings and zero benchmark matches under
its lexical checks; this does not establish semantic isolation. The historical
production token report covers 15,590 records, not the balanced selection.
The checkout has no processed corpus or source cache; historical counts are not
new measurements. No NVIDIA GPU is visible. No human review is evidenced.

## Plan

1. Inspect repository, frozen evidence, source policy, and execution constraints.
2. Review candidate licences and implement suitable reproducible integrations.
3. Improve quality and mixture reporting, with focused regression tests.
4. Build only when inputs, source licences, and isolation checks permit; report
   accepted, rejected, review, token and concentration counts honestly.
5. Run repository checks, update documentation, checkpoint changes, prepare PR.

## Active work

Independent source and quality reviews and an integration implementation are
underway. Historical manifests and research gates must remain intact.

## Reproduction and continuation

- Historical pilot recipe: `python scripts/prepare_dataset.py --config configs/dataset_pilot.yaml --force`.
  It can download data and writes historical paths; use a new config and paths
  for any new build. NVD API data is time-varying; historical cached input and
  checksums are needed for exact reproduction.
- Research readiness: `python scripts/train.py --config configs/lora_synthesis.yaml --preflight`.
- Required checks are listed in `AGENTS.md`.

## Remaining blockers

No evidence yet supports the 100,000-record target, 25 source integrations,
human review, matched training, or semantic benchmark decontamination. Dataset
access, licensing, review capacity, and available compute constrain progress.

## Checkpoint: implemented and measured

- The Go Authors' BSD-3-Clause security best-practices page is pinned and
  integrated as a standalone pilot (`configs/dataset_go_security_v1.yaml`).
  Its initial build has 2 accepted records, 0 rejected and 5 sections excluded
  before screening. Both are in train; they are not merged with the baseline.
  SecEval and CyberSecEval were unavailable; estimated character-based token
  total is 523. See `docs/go-security-source.md` and its versioned reports.
- Mixture reporting can isolate the training split and reports record and token
  shares with coverage for missing token counts. Token counts are not guaranteed
  to include formatting or packing overhead.
- Preflight on `configs/lora_synthesis.yaml` failed: all three registered split
  files are absent; human review and external preregistration remain pending.
  No training was run.

## Next work

Restore verified historical cached inputs, acquire the evaluation-only SecEval
file under its terms, perform cross-corpus deduplication and benchmark screening,
review the pilot's source claims, and obtain actual human review before using it
for training. Investigate and curate additional independent sources; do not
inflate counts with repeated transformations. Design new versioned collections
and profiles only when enough independently grounded material passes review.

An independent discovery pass recorded 19 repository leads in
`docs/reports/source-triage-2026-12-03.md`. These are not approved sources;
file-level licensing and measured quality remain open. Source screening now
covers all record text fields and fixes overlapping secret redaction; historical
reports were not retroactively altered. The Go pilot was rebuilt offline with
these changes and retained 2 records, with no pipeline rejections.

Final local checks: Ruff lint and format passed; mypy passed (57 source files);
`pytest -m 'not integration'` passed 306 tests (1 deselected, 2 warnings);
`validate_repo.py` and `make progress-check` passed. These validate the current
implementation, not the technical correctness of the source extracts.
