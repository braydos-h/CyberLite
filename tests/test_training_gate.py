from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from cyberlite.config import ExperimentConfig
from cyberlite.training.gate import (
    AcknowledgementError,
    ResearchGateError,
    collect_research_blockers,
    ensure_training_mode,
)


def _config(tmp_path: Path, *, mode: str, ack: Path | None = None) -> ExperimentConfig:
    payload = {
        "schema_version": 1,
        "run": {"name": "gate", "mode": mode, "output_dir": str(tmp_path / "run")},
        "data": {"dataset_version": "test-version"},
    }
    if ack is not None:
        payload["run"]["acknowledgement_file"] = str(ack)
    return ExperimentConfig.model_validate(payload)


def _manifest() -> dict:
    return {
        "manual_review": {"completed": False, "reviewed_records": 0},
        "dataset_version": "test-version",
    }


def _prereg() -> dict:
    return {"externally_registered": False, "status": "draft"}


def _write_ack(
    path: Path,
    config: ExperimentConfig,
    *,
    blockers: list[str] | None = None,
    fingerprint: str | None = None,
    claim: bool = False,
) -> None:
    payload = {
        "schema_version": 1,
        "scope": "local-only",
        "signer": "unit test",
        "signed_at": "2026-12-02",
        "dataset_version": config.data.dataset_version,
        "config_fingerprint": fingerprint or config.training_fingerprint(),
        "acknowledged_blockers": blockers
        if blockers is not None
        else ["manual_review_pending", "preregistration_not_external"],
        "research_claim": claim,
        "rationale": "test",
    }
    path.write_text(yaml.safe_dump(payload), encoding="utf-8")


def test_exploratory_mode_requires_acknowledgement_file() -> None:
    with pytest.raises(ValueError, match="acknowledgement_file"):
        ExperimentConfig.model_validate(
            {"run": {"mode": "exploratory-local"}, "data": {"dataset_version": "x"}}
        )


def test_research_mode_refuses_missing_human_review(tmp_path: Path) -> None:
    config = _config(tmp_path, mode="research")
    blockers = collect_research_blockers(_manifest(), preregistration=_prereg())
    assert blockers.codes == ["manual_review_pending", "preregistration_not_external"]
    with pytest.raises(ResearchGateError, match="manual_review_pending"):
        ensure_training_mode(
            config,
            manifest=_manifest(),
            preregistration=_prereg(),
            license_payload={},
            output_dir=tmp_path / "run",
        )


def test_exploratory_mode_writes_non_research_artifact(tmp_path: Path) -> None:
    ack = tmp_path / "ack.yaml"
    config = _config(tmp_path, mode="exploratory-local", ack=ack)
    _write_ack(ack, config)
    artifact = ensure_training_mode(
        config,
        manifest=_manifest(),
        preregistration=_prereg(),
        license_payload={},
        output_dir=tmp_path / "run",
    )
    assert artifact["research_claim"] is False
    assert artifact["mode"] == "exploratory-local"
    on_disk = json.loads((tmp_path / "run" / "run_mode.json").read_text())
    assert on_disk["research_claim"] is False
    assert on_disk["blockers"]["codes"] == [
        "manual_review_pending",
        "preregistration_not_external",
    ]


def test_acknowledgement_is_bound_to_fingerprint(tmp_path: Path) -> None:
    ack = tmp_path / "ack.yaml"
    config = _config(tmp_path, mode="exploratory-local", ack=ack)
    _write_ack(ack, config, fingerprint="0" * 64)
    with pytest.raises(AcknowledgementError, match="config_fingerprint"):
        ensure_training_mode(
            config,
            manifest=_manifest(),
            preregistration=_prereg(),
            license_payload={},
            output_dir=tmp_path / "run",
        )


def test_acknowledgement_must_cover_every_blocker(tmp_path: Path) -> None:
    ack = tmp_path / "ack.yaml"
    config = _config(tmp_path, mode="exploratory-local", ack=ack)
    _write_ack(ack, config, blockers=["manual_review_pending"])
    with pytest.raises(AcknowledgementError, match="do not match"):
        ensure_training_mode(
            config,
            manifest=_manifest(),
            preregistration=_prereg(),
            license_payload={},
            output_dir=tmp_path / "run",
        )


def test_acknowledgement_cannot_claim_research(tmp_path: Path) -> None:
    ack = tmp_path / "ack.yaml"
    config = _config(tmp_path, mode="exploratory-local", ack=ack)
    _write_ack(ack, config, claim=True)
    with pytest.raises(AcknowledgementError, match="research_claim"):
        ensure_training_mode(
            config,
            manifest=_manifest(),
            preregistration=_prereg(),
            license_payload={},
            output_dir=tmp_path / "run",
        )
