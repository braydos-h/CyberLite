# CISA KEV snapshot v2

CISA's [Known Exploited Vulnerabilities Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
contains vulnerabilities reported as exploited in the wild. This pilot uses
catalog version 2026.11.30 from official repository commit
`cba9bd5ebbcdf6e914d9398f08009795aca87dec`; the 1,907,769-byte JSON's
SHA-256 is `c376a07bbfb5b1b9e59210b4836b47fa7bd3008671f74b925a62e5821538f69f`.
The [catalog license](https://github.com/cisagov/kev-data/blob/cba9bd5ebbcdf6e914d9398f08009795aca87dec/LICENSE)
states that the database is CC0 1.0. Linked third-party sites have their own
terms; their content is not acquired. Do not use CISA or DHS marks or imply
endorsement.

Rebuild with `python scripts/prepare_dataset.py --config configs/dataset_cisa_kev_v2.yaml`.
Add `--offline` after acquisition. Version v2 produces source-grounded summaries
of only catalog description, product, date added, and ransomware-use status. It
does not reproduce the listed required action, due date, forensic-triage flag,
or linked advisories; readers must consult current authoritative guidance.
Unknown ransomware use is not evidence of absence. A catalog match is not proof
that a particular asset is affected.

The frozen build started with 1,810 records. It retained 1,241 automatically
screened records (1,112 train, 69 validation, 60 test); 565 were removed as
SimHash near-duplicates and four due to exact CVE identifier overlap with local
held-out evaluation files. The 565 removals need a false-positive audit because
common question framing may dominate similarity. No exact duplicates or lexical
13-gram benchmark matches were detected, but paraphrases and conceptual overlap
remain possible. The exact identifier screen compares every nested string value,
normalizes case and Unicode dashes, and removes matching groups; the report omits
matched identifiers and record IDs. CyberSecEval was unavailable.

At build time the tokenizer was unavailable: 205.11 mean tokens per record
was estimated using characters/4. A later Qwen tokenizer measurement of the
1,112 train records found 241,779 canonical-text tokens (mean 217.43), excluding
training-template overhead and packing; see `docs/reports/cisa-kev-v2-train-token-measurement.json`. The prior balanced
corpus files were not available, so CVE-level overlap with its train, validation,
and test splits has not been checked. Do not merge this pilot into training until
that cross-source and cross-split check, license checks, independent review and
all research-readiness gates pass. A historical intermediate v1 build missed
identifier matches and is not a training artifact.

Two reproducible **source-specific engineering profiles** have been generated:
256-record smoke and 1,000-record development training subsets, retaining the
full v2 validation and test files byte-for-byte. They are 100% KEV, are not
balanced master datasets, and inherit no approval to train. Their manifests are
under `data/manifests/cisa-kev-v2-profiles/`. Recreate them into empty directories:

```bash
python scripts/create_data_profile.py --splits-dir data/processed/cisa-kev-v2 \
  --manifest data/manifests/cisa-kev-v2/manifest.json \
  --out-dir data/processed/cisa-kev-v2-smoke --profile smoke
python scripts/create_data_profile.py --splits-dir data/processed/cisa-kev-v2 \
  --manifest data/manifests/cisa-kev-v2/manifest.json \
  --out-dir data/processed/cisa-kev-v2-development --profile development
```

Larger profile sizes are supported but fail when the source has too few training
records; no records are duplicated to fill a target. All quality, licence,
contamination, and human-review gates remain necessary.

**Reproducibility limitation:** v2 was produced during an uncommitted intermediate
pipeline state before benchmark identifier screening moved ahead of cleaning and
deduplication. Current code may select different records and cannot be assumed
to reproduce the frozen v2 hashes. Preserve this report as historical evidence;
use a separately versioned build for any current-code experiment. The v2-based
profiles above are likewise historical engineering artifacts, not reproducible
from current code alone without the original input split files.

## Current v3 pilot

Version 3 uses the current pre-deduplication benchmark identifier screen and
labels its deterministic source-derived records with generation method,
difficulty and automated-review status. It reports 1,810 input, 1,237 accepted
(1,108 train, 69 validation, 60 test), 563 near-duplicate removals, six
benchmark-identifier removals and four cross-split identifier removals.
A coordinating AI reviewer examined nine v3 train records and recommended
revision for all nine as standalone advice; that small convenience sample is not
human review or a dataset-level verdict. Its train split contains 240,857 measured
Qwen canonical-text tokens; formatting and packing are excluded. Rebuild with
`python scripts/prepare_dataset.py --config configs/dataset_cisa_kev_v3.yaml`
only when creating a new version if the code, registry, inputs or evaluation
files have changed. The same cross-source and human-review blockers remain.

Version 3 source-specific smoke and development profiles can be generated with
`create_data_profile.py` using the v3 split directory and manifest. Their
text-free manifests are in `data/manifests/cisa-kev-v3-profiles/`; neither is a
balanced or approved training mixture.

## Cross-split MinHash-isolated v5 view

An initial MinHash pass reached its 100,000 candidate-pair cap, making that
pass incomplete. Raising the cap above the total possible pair count revealed
one train/validation near match in v3. A new, content-addressed v5 view
quarantines the entire lower-priority training group while retaining the
validation and test splits byte-for-byte. It contains 1,236 records (1,107
train, 69 validation, 60 test); the local ignored quarantine file contains one
record. The v5 training split has 240,653 measured Qwen canonical-text tokens,
excluding template and packing overhead.

The v5 and NIST v2 combined diagnostic found no cross-split exact, SimHash,
CVE-ID or MinHash matches; it found 11 same-split MinHash-near pairs, and the
candidate cap was not hit. The six local benchmark files produced no detected
CVE-ID or 13-gram matches for v5. These findings are approximate and omit
CyberSecEval, the unavailable historical master and conceptual overlap. No
human review or training approval is implied. Rebuild instructions and parent
hashes are in `data/manifests/cisa-kev-v5/README.md`.

## Cross-split-only v6 view

The v6 derivative uses a revised MinHash screen that compares only across
splits, so same-split near matches do not consume the cross-split candidate
budget. It retains the v5 content exactly: 1,107 train, 69 validation, 60 test
and one locally quarantined record. The method started all 1,237 parent
records, compared 35,209 cross-split candidates and removed the same one
training group; v5's all-pairs method considered 193,452 candidates. The
content-and-method version changed, while all four split/quarantine hashes
matched. See `data/manifests/cisa-kev-v6/README.md` for its reproducibility and
remaining research blockers. V6 is not approved for training.
