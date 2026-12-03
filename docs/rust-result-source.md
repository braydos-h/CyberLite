# Rust by Example: Result pilot

This is a two-record, exploratory general-programming source-integration
pilot, not a production training set or evidence of general retention. It
samples one error-handling page from the larger Rust by Example project; the
rest of the book has not been acquired or assessed for this build.

The selected [page](https://github.com/rust-lang/rust-by-example/blob/dcc14f912bf8790792a2df082eddc82ab2539229/src/error/result.md)
and its repository are pinned to
`dcc14f912bf8790792a2df082eddc82ab2539229`; the file SHA-256 is
`fefe705b9c13e1708dca4697bd21dc3b547896b9333111184d84fcf8359d54d2`.
The project's [licence statement](https://github.com/rust-lang/rust-by-example/blob/dcc14f912bf8790792a2df082eddc82ab2539229/README.md#license)
permits choosing MIT or Apache 2.0 for Rust by Example and its contributions.
This pilot chooses the [MIT licence](https://github.com/rust-lang/rust-by-example/blob/dcc14f912bf8790792a2df082eddc82ab2539229/LICENSE-MIT);
retain its copyright and permission notices in copies or substantial portions.
The file was inspected for embedded third-party excerpts and mdBook include
directives; none were identified. This is not a legal opinion.

The v1 normalization removed `Result<T, E>` generic arguments from inline
code. A targeted normalizer fix preserves code spans while still removing HTML
outside them. Version 2 is a new build and leaves the historical v1 report
untouched. Neither version is approved for a training mixture. The page's
`unwrap()` example intentionally panics on invalid input; preserve its warning
and explanation if assessed for future use. The source uses mdBook fence modifiers such as `rust,editable` and
`mdbook-runnable`; the v2 extract preserves these and consumers must not treat
them as ordinary language identifiers or executable instructions. Reference
link targets are removed by the existing normalizer; e.g. “the following
section” has no destination and needs review for completeness. Do not execute
source code as a dataset-processing step.

```bash
python scripts/prepare_dataset.py --config configs/dataset_rust_result_v2.yaml
pytest -q tests/test_markdown_ingest.py
```

The v2 manifest reports two accepted train records, zero validation or test
records, and no quarantines or detected local 13-gram contamination. The
sample is too small for standalone evaluation or representative coverage. The
lexical screen cannot detect paraphrases or unknown external benchmark items;
this publicly available programming text may itself be used in benchmarks.
Independent AI and actual human review, broader benchmark coverage, and a
content-specific review for correctness, retained context, example safety, and
licensing are required before consideration for a larger mixture. Token
lengths in the build report are heuristic when the requested tokenizer is not
available locally.
