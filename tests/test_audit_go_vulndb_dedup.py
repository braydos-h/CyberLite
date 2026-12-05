from __future__ import annotations

import io
import json
import tarfile
from pathlib import Path

import pytest
from cyberlite.data.config import DatasetConfig
from cyberlite.data.schema import Record, sha256_file
from scripts import audit_go_vulndb_dedup as module


def test_audit_reconstructs_near_decision_and_refuses_changed_inputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    archive = tmp_path / "source.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        for number in (1, 2):
            payload = json.dumps(
                {
                    "details": f"distinct source description {number}",
                    "aliases": [f"CVE-2024-100{number}"],
                }
            ).encode()
            info = tarfile.TarInfo(f"source/data/osv/GO-2024-{number}.json")
            info.size = len(payload)
            tar.addfile(info, io.BytesIO(payload))
    registry = tmp_path / "sources.yaml"
    registry.write_text(
        "schema_version: 1\nsources:\n  go_test:\n    title: Go test\n"
        "    kind: go_vulndb\n    license: CC-BY-4.0\n"
    )
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        "schema_version: 1\nregistry: sources.yaml\n"
        "allowed_licenses: [CC-BY-4.0]\nsources:\n  - name: go_test\n"
        f"    sha256: {sha256_file(archive)}\n"
    )
    config = DatasetConfig.load(config_path)
    response = (
        "A fictional service processes input incorrectly. Use current vendor "
        "documentation to verify conditions. "
    ) * 3

    def fake_normalizer(path: Path, spec: object) -> list[Record]:
        first = path.name.endswith("-1.json")
        return [
            Record(
                id="a" if first else "b",
                source="go_test",
                license="CC-BY-4.0",
                prompt="What is this issue?",
                response=response + ("" if first else " alpha"),
            )
        ]

    monkeypatch.setattr(module, "normalize_go_vulndb", fake_normalizer)
    eval_dir = tmp_path / "eval"
    eval_dir.mkdir()
    benchmark = eval_dir / "heldout.jsonl"
    benchmark.write_text('{"question": "Unrelated fictional question"}\n')
    quarantine = tmp_path / "quarantine.jsonl"
    quarantine.write_text(json.dumps({"reason": "duplicate:near:1", "id": "b"}) + "\n")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "config_sha256": config.sha256(),
                "source_registry_sha256": sha256_file(registry),
                "input_records": 2,
                "files": {"quarantine": {"sha256": sha256_file(quarantine)}},
                "contamination": {
                    "sets": [{"path": "heldout.jsonl", "sha256": sha256_file(benchmark)}],
                    "cve_identifier_screen": {"removed_including_groups": 0},
                },
            }
        )
    )
    report = module.audit(config_path, manifest, archive, quarantine, eval_dir)
    assert report["dedup_decisions_match_quarantine"]
    assert report["near_duplicate_pairs"] == 1
    assert report["shared_alias_pairs"] == 0
    assert "distinct source description" not in json.dumps(report)
    benchmark.write_text('{"question": "changed"}\n')
    with pytest.raises(ValueError, match="benchmark file"):
        module.audit(config_path, manifest, archive, quarantine, eval_dir)


def test_description_word_overlap_is_case_insensitive() -> None:
    assert module.description_jaccard("Alpha alpha beta", "BETA gamma") == pytest.approx(1 / 3)
