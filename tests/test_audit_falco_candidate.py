from __future__ import annotations

import hashlib
import io
import tarfile
from pathlib import Path

import cyberlite.data.sources as sources_module
import scripts.audit_falco_candidate as audit_module
import yaml
from scripts.audit_falco_candidate import audit_archive

_REVISION = "e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428"


def _rule(name: str, maturity: str) -> dict[str, object]:
    return {
        "rule": name,
        "desc": "A fictional defensive detector description of sufficient length for audit.",
        "condition": "evt.type=open and fd.name startswith /etc/security",
        "output": "Protected path changed | file=%fd.name",
        "priority": "WARNING",
        "tags": [maturity, "filesystem"],
        "enabled": True,
    }


def _archive(path: Path) -> str:
    root = f"rules-{_REVISION}"
    license_text = b"Apache License, Version 2.0\n"
    files = {
        "LICENSE": license_text,
        "registry.yaml": yaml.safe_dump(
            {
                "rulesfiles": [
                    {"path": member, "license": "apache-2.0"}
                    for member in (
                        "rules/falco_rules.yaml",
                        "rules/falco-incubating_rules.yaml",
                        "rules/falco-sandbox_rules.yaml",
                        "archive/falco-deprecated_rules.yaml",
                    )
                ]
            }
        ).encode(),
        "rules/falco_rules.yaml": (
            "# SPDX-License-Identifier: Apache-2.0\n"
            + yaml.safe_dump([_rule("stable detector", "maturity_stable")])
        ).encode(),
        "rules/falco-incubating_rules.yaml": (
            "# SPDX-License-Identifier: Apache-2.0\n"
            + yaml.safe_dump([_rule("incubating detector", "maturity_incubating")])
        ).encode(),
        "rules/falco-sandbox_rules.yaml": (
            "# SPDX-License-Identifier: Apache-2.0\n"
            + yaml.safe_dump([_rule("sandbox detector", "maturity_sandbox")])
        ).encode(),
        "archive/falco-deprecated_rules.yaml": (
            "# SPDX-License-Identifier: Apache-2.0\n"
            + yaml.safe_dump([_rule("deprecated detector", "maturity_deprecated")])
        ).encode(),
    }
    with tarfile.open(path, "w:gz") as tar:
        for relative, content in files.items():
            info = tarfile.TarInfo(f"{root}/{relative}")
            info.size = len(content)
            tar.addfile(info, io.BytesIO(content))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_audit_counts_maturity_and_screens_without_exporting_text(tmp_path: Path) -> None:
    archive = tmp_path / "falco.tar.gz"
    digest = _archive(archive)

    report = audit_archive(archive, digest, _REVISION)

    assert report["counts"]["detection_rules_in_audited_files"] == {
        "archive/falco-deprecated_rules.yaml": 1,
        "rules/falco-incubating_rules.yaml": 1,
        "rules/falco-sandbox_rules.yaml": 1,
        "rules/falco_rules.yaml": 1,
    }
    assert report["counts"]["eligible_after_deterministic_screens"] == 2
    assert report["counts"]["policy_candidates_stable_or_incubating_enabled"] == 2
    assert "fictional defensive detector" not in str(report).lower()
    assert "stable detector" not in str(report).lower()


def test_audit_fails_closed_on_archive_hash_mismatch(tmp_path: Path) -> None:
    archive = tmp_path / "falco.tar.gz"
    _archive(archive)

    try:
        audit_archive(archive, "0" * 64, _REVISION)
    except ValueError as exc:
        assert "SHA-256 differs" in str(exc)
    else:
        raise AssertionError("hash mismatch was accepted")


def test_audit_applies_hash_bound_holds_without_double_subtracting(
    tmp_path: Path, monkeypatch
) -> None:
    archive = tmp_path / "falco.tar.gz"
    digest = _archive(archive)
    repository_root = tmp_path / "repo"
    monkeypatch.setattr(audit_module, "ROOT", repository_root)
    fake_module = repository_root / "cyberlite" / "data" / "sources.py"
    fake_module.parent.mkdir(parents=True)
    fake_module.write_text("", encoding="utf-8")
    monkeypatch.setattr(sources_module, "__file__", str(fake_module))

    report = repository_root / "docs" / "reviews" / "review.md"
    report.parent.mkdir(parents=True)
    report.write_text("Independent AI review evidence.\n", encoding="utf-8")
    report_hash = hashlib.sha256(report.read_bytes()).hexdigest()
    (repository_root / "data").mkdir()
    (repository_root / "data" / "sources.yaml").write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "sources": {
                    "falco_rules": {
                        "kind": "falco_rules",
                        "license": "Apache-2.0",
                        "revision": _REVISION,
                        "options": {"archive_sha256": digest},
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    config = repository_root / "configs" / "falco.yaml"
    config.parent.mkdir(parents=True)
    config.write_text(
        yaml.safe_dump(
            {
                "sources": [
                    {
                        "name": "falco_rules",
                        "options": {
                            "review_holds": {
                                "revision": _REVISION,
                                "archive_sha256": digest,
                                "reports": [
                                    {
                                        "report": "docs/reviews/review.md",
                                        "report_sha256": report_hash,
                                        "records": [
                                            {
                                                "rule_file": "falco_rules.yaml",
                                                "rule_name": "stable detector",
                                                "reason_code": "source_description_condition_conflict",
                                            }
                                        ],
                                    }
                                ],
                            }
                        },
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    result = audit_archive(
        archive,
        digest,
        _REVISION,
        apply_review_holds=True,
        review_holds_config=config,
    )

    assert result["counts"]["eligible_after_deterministic_screens"] == 2
    assert result["counts"]["review_hold_count"] == 1
    assert result["counts"]["eligible_records_held"] == 1
    assert result["counts"]["eligible_after_review_holds"] == 1
    assert result["review_holds"]["applied_rule_count"] == 1
