from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.data.prepare import (
    PrepareOptions,
    _clean_text_fields,
    prepare_records,
    run_prepare,
    write_prepared_dataset,
)
from cyberlite.data.schema import Record, load_records
from cyberlite.data.splits import SplitRatios


def _record(
    prompt: str, response: str, *, license: str = "Synthetic", source: str = "unit"
) -> Record:
    return Record(id="", source=source, license=license, prompt=prompt, response=response)


def test_prepare_rejects_license_and_secrets(tmp_path: Path) -> None:
    records = [
        _record("q1", "A" * 200),
        _record("q2", "B" * 200, license="Proprietary"),
        _record("q3", "Use AKIAIOSFODNN7EXAMPLE for access " + "C" * 200),
    ]
    options = PrepareOptions(out_dir=tmp_path, smoke=True)
    dataset = prepare_records(records, options)
    assert dataset.manifest["output_records"] >= 2
    assert dataset.manifest["cleaning"]["redacted_secrets"] == 1
    assert any(item["reason"] == "license_not_allowed" for item in dataset.rejected)
    assert dataset.manifest["license_counts"].get("Proprietary") is None


def test_redaction_metadata_includes_completion_fields(tmp_path: Path) -> None:
    record = _record("Review AKIAIOSFODNN7EXAMPLE", "Rotate the exposed key.")
    cleaned, stats = _clean_text_fields(record, PrepareOptions(out_dir=tmp_path))
    assert stats["redactions"] == 1
    assert cleaned.metadata["secrets_redacted"] == 1
    assert cleaned.metadata["secret_kinds"] == ["aws_access_key"]
    assert "AKIAIOSFODNN7EXAMPLE" not in cleaned.text_for_dedup()


def test_prepare_deduplicates(tmp_path: Path) -> None:
    text = "The same defensive guidance repeated in full. " * 12
    records = [_record("q", text), _record("q", text)]
    dataset = prepare_records(records, PrepareOptions(out_dir=tmp_path, smoke=True))
    assert dataset.manifest["output_records"] == 1
    assert dataset.manifest["license_counts"] == {"Synthetic": 1}
    assert dataset.manifest["quality_accepted_license_counts"] == {"Synthetic": 2}
    assert dataset.manifest["cleaning"]["dedup"]["exact_duplicates"] == 1


def test_cross_source_near_duplicate_reports_kept_source(tmp_path: Path) -> None:
    text = "Defenders review security logs and validate alerts before taking action. " * 30
    records = [
        _record("q", text, source="first"),
        _record("q", text, source="first"),  # Does not occupy a kept position.
        _record("q", text + "action", source="second"),
    ]
    dataset = prepare_records(records, PrepareOptions(out_dir=tmp_path))
    assert dataset.manifest["cleaning"]["cross_source_duplicates"] == 1
    near = next(item for item in dataset.rejected if item["reason"].startswith("duplicate:near:"))
    assert near["other_source"] == "first"


def test_prepare_removes_contamination(tmp_path: Path) -> None:
    shared = (
        "Which command lists listening TCP sockets with owning processes on a Linux host? "
        "Use ss with the lntup flags and verify the binary path. " * 4
    )
    train = _record("q", shared)
    eval_record = _record("q", shared)
    eval_file = tmp_path / "eval.jsonl"
    from cyberlite.data.schema import write_jsonl

    write_jsonl([eval_record], eval_file)
    dataset = prepare_records(
        [train],
        PrepareOptions(out_dir=tmp_path, smoke=True),
        eval_files=[str(eval_file)],
    )
    assert dataset.manifest["output_records"] == 0
    assert dataset.manifest["contamination"]["removed"] == 1


def test_identifier_screen_precedes_lexical_report(tmp_path: Path) -> None:
    identifier = "CVE-2025-12345"
    shared = (
        "A vulnerable service should be isolated while administrators examine the logs, "
        "verify the installed version and apply a tested security update. "
    )
    record = Record(
        id=identifier,
        source="unit",
        license="Synthetic",
        prompt="Explain how to assess and address the issue.",
        response=f"{identifier}: {shared}",
    )
    eval_file = tmp_path / "heldout.jsonl"
    eval_file.write_text(json.dumps({"question": f"{identifier}: {shared}"}) + "\n")
    dataset = prepare_records(
        [record], PrepareOptions(out_dir=tmp_path, smoke=True), eval_files=[str(eval_file)]
    )
    assert dataset.manifest["contamination"]["cve_identifier_screen"]["direct_matches"] == 1
    assert dataset.manifest["contamination"]["removed"] == 0
    assert identifier not in json.dumps([dataset.rejected, dataset.manifest["contamination"]])


def test_identifier_screen_precedes_license_and_duplicate_rejections(tmp_path: Path) -> None:
    identifier = "CVE-2025-12345"
    text = "Review the configuration and apply the security update after testing. " * 4
    records = [
        Record(
            id=identifier + "-license",
            source="unit",
            license="Proprietary",
            prompt="Review the case.",
            response=text,
        ),
        Record(
            id=identifier + "-duplicate",
            source="unit",
            license="Synthetic",
            prompt="Review the case.",
            response=text,
        ),
        Record(
            id="sibling",
            source="unit",
            license="Synthetic",
            prompt="Other prompt",
            response=text,
            metadata={"group": "same"},
        ),
    ]
    records[1].metadata["group"] = "same"
    eval_file = tmp_path / "heldout.jsonl"
    eval_file.write_text(json.dumps({"question": identifier + " " + text}) + "\n")
    dataset = prepare_records(
        records, PrepareOptions(out_dir=tmp_path), eval_files=[str(eval_file)]
    )
    assert dataset.manifest["input_records"] == 3
    assert (
        dataset.manifest["contamination"]["cve_identifier_screen"]["removed_including_groups"] == 3
    )
    assert len(dataset.rejected) == 3
    assert identifier not in json.dumps([dataset.rejected, dataset.manifest["contamination"]])


def test_prepare_quarantines_cross_split_cve_group_without_ids(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from cyberlite.data import prepare

    train = _record("Assess the training item", "First detailed vulnerability description. " * 8)
    heldout = _record("Assess the test item", "Different detailed vulnerability description. " * 8)
    sibling = _record("Review related training context", "Another distinct explanation. " * 8)
    train.metadata.update({"cve_id": "CVE-2024-12345", "group": "shared"})
    sibling.metadata["group"] = "shared"
    heldout.metadata.update({"cve_id": "cve-2024-12345", "group": "test"})
    monkeypatch.setattr(
        prepare,
        "split_records",
        lambda *_args, **_kwargs: {"train": [train, sibling], "validation": [], "test": [heldout]},
    )
    dataset = prepare_records([train, heldout, sibling], PrepareOptions(out_dir=tmp_path))
    assert dataset.splits["train"] == []
    assert [record.id for record in dataset.splits["test"]] == [heldout.id]
    assert dataset.manifest["contamination"]["cve_cross_split_screen"]["direct_matches"] == 1
    assert (
        dataset.manifest["contamination"]["cve_cross_split_screen"]["removed_including_groups"] == 2
    )
    assert [item for item in dataset.rejected if item["reason"] == "cross_split_cve_overlap"] == [
        {"reason": "cross_split_cve_overlap"},
        {"reason": "cross_split_cve_overlap"},
    ]


def test_write_manifest_hashes(tmp_path: Path) -> None:
    records = [_record(f"q{i}", f"answer {i} " * 30) for i in range(200)]
    options = PrepareOptions(
        out_dir=tmp_path / "processed",
        smoke=False,
        ratios=SplitRatios(0.8, 0.1, 0.1),
        dedup_threshold=0,
    )
    dataset = prepare_records(records, options)
    manifest = write_prepared_dataset(dataset, options)
    assert manifest["dataset_version"].startswith("cyberlite-data-2.0.0-")
    for split in ("train", "validation", "test"):
        assert manifest["files"][split]["sha256"]
        assert load_records(tmp_path / "processed" / f"{split}.jsonl")
    assert (tmp_path / "processed" / "manifest.json").is_file()
    assert manifest["files"]["quarantine"]["records"] == 0


def test_write_refuses_overwrite(tmp_path: Path) -> None:
    options = PrepareOptions(out_dir=tmp_path, smoke=True)
    dataset = prepare_records([_record("q", "answer " * 40)], options)
    write_prepared_dataset(dataset, options)
    with pytest.raises(FileExistsError):
        write_prepared_dataset(dataset, options)


def test_run_prepare_smoke(repo_root: Path, tmp_path: Path) -> None:
    manifest = run_prepare(
        registry_path=repo_root / "data" / "sources.yaml",
        raw_dir=repo_root / "data" / "raw",
        eval_dir=repo_root / "data" / "evaluation",
        options=PrepareOptions(out_dir=tmp_path / "smoke", smoke=True, force=True),
        smoke_file=repo_root / "data" / "seed" / "smoke.jsonl",
    )
    assert manifest["split_counts"]["train"] > manifest["split_counts"]["test"]
    assert manifest["source_registry_sha256"]
    assert manifest["license_counts"] == {"Synthetic": 33}
    assert manifest["contamination"]["cve_identifier_screen"]["removed_including_groups"] == 1
    assert manifest["contamination"]["removed"] == 0


def test_run_prepare_without_inputs_fails_clearly(repo_root: Path, tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="no local raw inputs"):
        run_prepare(
            registry_path=repo_root / "data" / "sources.yaml",
            raw_dir=tmp_path / "empty",
            eval_dir=tmp_path,
            options=PrepareOptions(out_dir=tmp_path / "out"),
        )


def test_prepare_output_is_deterministic(repo_root: Path, tmp_path: Path) -> None:
    first = run_prepare(
        registry_path=repo_root / "data" / "sources.yaml",
        raw_dir=repo_root / "data" / "raw",
        eval_dir=repo_root / "data" / "evaluation",
        options=PrepareOptions(out_dir=tmp_path / "a", smoke=True, force=True),
        smoke_file=repo_root / "data" / "seed" / "smoke.jsonl",
    )
    second = run_prepare(
        registry_path=repo_root / "data" / "sources.yaml",
        raw_dir=repo_root / "data" / "raw",
        eval_dir=repo_root / "data" / "evaluation",
        options=PrepareOptions(out_dir=tmp_path / "b", smoke=True, force=True),
        smoke_file=repo_root / "data" / "seed" / "smoke.jsonl",
    )
    assert first["dataset_version"] == second["dataset_version"]
    assert first["files"]["train"]["sha256"] == second["files"]["train"]["sha256"]


def test_prepare_quarantines_instead_of_truncating_normalized_text(tmp_path: Path) -> None:
    record = _record("question", "ﬀ" * 60)
    result = prepare_records([record], PrepareOptions(out_dir=tmp_path, max_chars=100))
    assert result.manifest["output_records"] == 0
    assert len(result.rejected) == 1
    assert "refusing truncation" in result.rejected[0]["reason"]
