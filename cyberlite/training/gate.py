"""Runtime research gate and explicit exploratory-local mode.

Preflight is advisory; this module makes the publication-relevant gates real at
training time. A normal ``research`` run refuses to start while human review or
external pre-registration is missing. An ``exploratory-local`` run may proceed,
but only with a version-bound acknowledgement, and it records
``research_claim: false`` so its artifacts can never be mistaken for a research
result.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from cyberlite.config import ExperimentConfig
from cyberlite.logging_utils import get_logger

logger = get_logger(__name__)

RESEARCH_BLOCKER_CODES = {
    "manual_review_pending",
    "preregistration_not_external",
    "unresolved_training_license",
}


class ResearchGateError(RuntimeError):
    """A research-mode run is missing a mandatory publication gate."""


class AcknowledgementError(ValueError):
    """The exploratory-local acknowledgement is missing, stale, or malformed."""


@dataclass
class ResearchBlockers:
    codes: list[str]
    details: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {"codes": self.codes, "details": self.details}


def collect_research_blockers(
    manifest: dict[str, Any],
    *,
    preregistration: dict[str, Any],
    license_payload: dict[str, Any] | None = None,
) -> ResearchBlockers:
    codes: list[str] = []
    details: dict[str, Any] = {}
    manual = manifest.get("manual_review") or {}
    if not bool(manual.get("completed")):
        codes.append("manual_review_pending")
        details["manual_review"] = {
            "completed": bool(manual.get("completed")),
            "reviewed_records": manual.get("reviewed_records", 0),
        }
    if not bool(preregistration.get("externally_registered")):
        codes.append("preregistration_not_external")
        details["preregistration"] = preregistration
    unresolved_training: dict[str, list[str]] = {}
    for _split, payload in (license_payload or {}).items():
        for issue in payload.get("rejected_examples") or []:
            if issue.get("reason") == "unresolved_training_license":
                unresolved_training.setdefault(str(issue.get("license")), []).append(
                    str(issue.get("detail", ""))
                )
    if unresolved_training:
        codes.append("unresolved_training_license")
        details["unresolved_training_licenses"] = unresolved_training
    return ResearchBlockers(codes=sorted(set(codes)), details=details)


def _load_payload(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yaml", ".yml"}:
        import yaml

        payload = yaml.safe_load(text)
    else:
        payload = json.loads(text)
    if not isinstance(payload, dict):
        raise AcknowledgementError(f"{path}: acknowledgement must be a mapping")
    return payload


def load_acknowledgement(
    path: str | Path,
    *,
    config: ExperimentConfig,
    blockers: ResearchBlockers,
) -> dict[str, Any]:
    """Load and validate a version-bound exploratory-local acknowledgement."""

    file_path = Path(path)
    if not file_path.is_file():
        raise AcknowledgementError(f"acknowledgement file not found: {file_path}")
    payload = _load_payload(file_path)
    required = {
        "schema_version",
        "scope",
        "signer",
        "signed_at",
        "dataset_version",
        "config_fingerprint",
        "acknowledged_blockers",
        "research_claim",
        "rationale",
    }
    missing = required - set(payload)
    if missing:
        raise AcknowledgementError(f"{file_path}: missing keys {sorted(missing)}")
    if int(payload["schema_version"]) != 1:
        raise AcknowledgementError(f"{file_path}: unsupported schema_version")
    if payload["scope"] != "local-only":
        raise AcknowledgementError(f"{file_path}: scope must be 'local-only'")
    if not str(payload["signer"]).strip():
        raise AcknowledgementError(f"{file_path}: signer is required")
    try:
        date.fromisoformat(str(payload["signed_at"]))
    except ValueError as exc:
        raise AcknowledgementError(f"{file_path}: signed_at must be an ISO date") from exc
    if payload["research_claim"] is not False:
        raise AcknowledgementError(f"{file_path}: research_claim must be false")
    if str(payload["dataset_version"]) != str(config.data.dataset_version):
        raise AcknowledgementError(
            f"{file_path}: dataset_version {payload['dataset_version']!r} does not match "
            f"{config.data.dataset_version!r}"
        )
    if str(payload["config_fingerprint"]) != config.training_fingerprint():
        raise AcknowledgementError(
            f"{file_path}: config_fingerprint does not match this experiment definition"
        )
    acknowledged = {str(item) for item in payload["acknowledged_blockers"]}
    unexpected = acknowledged - RESEARCH_BLOCKER_CODES
    if unexpected:
        raise AcknowledgementError(
            f"{file_path}: acknowledgement may not cover non-research blockers: "
            f"{sorted(unexpected)}"
        )
    if acknowledged != set(blockers.codes):
        raise AcknowledgementError(
            f"{file_path}: acknowledged_blockers {sorted(acknowledged)} do not match the "
            f"current blockers {sorted(blockers.codes)}"
        )
    if not str(payload["rationale"]).strip():
        raise AcknowledgementError(f"{file_path}: rationale is required")
    loaded = dict(payload)
    loaded["path"] = str(file_path.resolve())
    loaded["sha256"] = hashlib.sha256(file_path.read_bytes()).hexdigest()
    return loaded


def ensure_training_mode(
    config: ExperimentConfig,
    *,
    manifest: dict[str, Any],
    preregistration: dict[str, Any],
    license_payload: dict[str, Any],
    output_dir: Path,
) -> dict[str, Any]:
    """Enforce the research gate or record an explicit exploratory-local run."""

    blockers = collect_research_blockers(
        manifest, preregistration=preregistration, license_payload=license_payload
    )
    mode = config.run.mode
    if mode == "research":
        if blockers.codes:
            raise ResearchGateError(
                "research training is blocked by: "
                + ", ".join(blockers.codes)
                + ". Use a separate config with run.mode=exploratory-local and a "
                "version-bound acknowledgement for a non-releasable local run."
            )
        payload = {
            "schema_version": 1,
            "mode": "research",
            "research_claim": True,
            "research_ready": True,
            "blockers": blockers.to_dict(),
        }
    else:
        if not config.run.acknowledgement_file:
            raise AcknowledgementError(
                "run.mode=exploratory-local requires run.acknowledgement_file"
            )
        acknowledgement = load_acknowledgement(
            config.run.acknowledgement_file, config=config, blockers=blockers
        )
        payload = {
            "schema_version": 1,
            "mode": "exploratory-local",
            "research_claim": False,
            "research_ready": False,
            "blockers": blockers.to_dict(),
            "acknowledgement": acknowledgement,
            "warning": (
                "Exploratory local run. Not a research result. Do not cite it as evidence "
                "or release its adapter until human review and external pre-registration exist."
            ),
        }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "run_mode.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    logger.info(
        "training mode enforced",
        extra={"mode": mode, "research_claim": payload["research_claim"]},
    )
    return payload
