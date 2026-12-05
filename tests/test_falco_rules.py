from __future__ import annotations

import hashlib
from pathlib import Path

import cyberlite.data.sources as sources_module
import pytest
import yaml
from cyberlite.data.sources import (
    SourceSpec,
    falco_review_holds,
    falco_rule_rejection_reasons,
    normalize_falco_rules,
    normalize_source,
)

_REVISION = "e7b066bfbc8d81226ca5fa3e95ffd4dee38a2428"
_ARCHIVE_SHA = "9c67ddb1f438b51ccab6a35e8a3904178c0498093a2d430bf3bbc55550f75268"


def _spec(**option_updates: object) -> SourceSpec:
    options: dict[str, object] = {
        "archive_sha256": _ARCHIVE_SHA,
        "include_maturity": ["maturity_stable", "maturity_incubating"],
    }
    options.update(option_updates)
    return SourceSpec(
        name="falco_rules",
        title="Falco Rules",
        kind="falco_rules",
        license="Apache-2.0",
        homepage="https://github.com/falcosecurity/rules",
        url=(f"https://codeload.github.com/falcosecurity/rules/tar.gz/{_REVISION}"),
        revision=_REVISION,
        license_url=f"https://github.com/falcosecurity/rules/blob/{_REVISION}/LICENSE",
        allowed_uses=["training", "research", "commercial-use", "redistribution"],
        redistributable=True,
        attribution_required=True,
        options=options,
    )


def _rule(**updates: object) -> dict[str, object]:
    rule: dict[str, object] = {
        "rule": "Write to a protected system file",
        "desc": (
            "Detect an unexpected process that modifies a protected configuration file. "
            "Approved package managers and system maintenance tools may also make these "
            "changes, so validate the process and host context before escalating an alert."
        ),
        "condition": "open_write and fd.name startswith /etc/security",
        "output": "Protected configuration changed | file=%fd.name process=%proc.name",
        "priority": "WARNING",
        "tags": ["maturity_stable", "host", "filesystem", "T1546.004"],
        "enabled": True,
    }
    rule.update(updates)
    return rule


def _write_rules(path: Path, items: list[dict[str, object]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(items, sort_keys=False), encoding="utf-8")
    return path


def test_falco_rule_card_retains_provenance_and_runtime_caveats(tmp_path: Path) -> None:
    path = _write_rules(tmp_path / "rules" / "falco_rules.yaml", [_rule()])

    record = normalize_source(path, _spec())[0]

    assert record.task == "detection-engineering"
    assert record.license == "Apache-2.0"
    assert record.url.endswith(f"/blob/{_REVISION}/rules/falco_rules.yaml")
    assert record.metadata["rule_name"] == "Write to a protected system file"
    assert record.metadata["rule_file"] == "falco_rules.yaml"
    assert record.metadata["source_archive_sha256"] == _ARCHIVE_SHA
    assert record.metadata["attack_tag_verification"] == "upstream_tags_not_independently_verified"
    assert record.metadata["falco_condition_executed"] is False
    assert record.metadata["human_reviewed"] is False
    assert "condition (source expression; not executed)" in record.response
    assert "Macros, lists" in record.response
    assert "A matching event is a detection signal" in record.response


def test_falco_normalizer_excludes_sandbox_disabled_and_nonrule_entries(tmp_path: Path) -> None:
    path = _write_rules(
        tmp_path / "rules" / "falco_rules.yaml",
        [
            {"macro": "open_write", "condition": "evt.type=open"},
            _rule(rule="Sandbox example", tags=["maturity_sandbox", "host"]),
            _rule(rule="Disabled stable example", enabled=False),
            _rule(rule="Incubating example", tags=["maturity_incubating", "container"]),
        ],
    )

    records = normalize_falco_rules(path, _spec())

    assert [record.metadata["rule_name"] for record in records] == ["Incubating example"]


@pytest.mark.parametrize(
    ("updates", "reason"),
    [
        ({"desc": ""}, "invalid_schema"),
        ({"enabled": "false"}, "invalid_enabled_flag"),
        ({"condition": "evt.type=open and fd.cip=203.0.113.9"}, "ipv4_literal"),
        ({"condition": 'evt.type=open and host="https://example.invalid"'}, "url_literal"),
        ({"output": "alert contact=user@example.com"}, "pii_email_pattern"),
    ],
)
def test_falco_screen_rejects_malformed_or_sensitive_source_text(
    updates: dict[str, object], reason: str
) -> None:
    assert reason in falco_rule_rejection_reasons(_rule(**updates))


def test_falco_normalizer_rejects_unexpected_file_path(tmp_path: Path) -> None:
    path = _write_rules(tmp_path / "elsewhere" / "falco_rules.yaml", [_rule()])

    with pytest.raises(ValueError, match="under the rules directory"):
        normalize_falco_rules(path, _spec())


def test_falco_v2_card_reports_runtime_requirements_and_direct_dependencies(
    tmp_path: Path,
) -> None:
    rules_dir = tmp_path / "rules"
    _write_rules(
        rules_dir / "falco_rules.yaml",
        [
            {"macro": "is_protected", "condition": "fd.name startswith /etc/security"},
            {"list": "approved_exec", "items": ["pkg-manager"]},
            _rule(
                condition="is_protected and proc.name not in (approved_exec)",
                required_engine_version="0.57.0",
                required_plugin_versions=[{"name": "container", "version": "0.4.0"}],
            ),
        ],
    )
    (rules_dir / "falco-incubating_rules.yaml").write_text("[]\n", encoding="utf-8")

    record = normalize_falco_rules(
        rules_dir / "falco_rules.yaml",
        _spec(card_text_version=2),
    )[0]

    assert record.metadata["selected_files_required_engine_versions"] == ["0.57.0"]
    assert record.metadata["selected_files_required_plugin_versions"] == {"container": ["0.4.0"]}
    assert record.metadata["runtime_requirement_scope"] == "selected_rule_files_in_dataset_config"
    assert record.metadata["macro_references_unexpanded"] == ["is_protected"]
    assert record.metadata["list_references_unexpanded"] == ["approved_exec"]
    assert "Selected Falco rule files declare engine versions: 0.57.0" in record.response
    assert "Selected Falco rule files declare plugin versions: container 0.4.0" in record.response
    assert "not expanded" in record.response


def test_falco_review_holds_are_hash_bound_and_applied(tmp_path: Path, monkeypatch) -> None:
    repository_root = tmp_path / "repo"
    fake_module = repository_root / "cyberlite" / "data" / "sources.py"
    fake_module.parent.mkdir(parents=True)
    fake_module.write_text("", encoding="utf-8")
    monkeypatch.setattr(sources_module, "__file__", str(fake_module))
    report = repository_root / "docs" / "reviews" / "review.md"
    report.parent.mkdir(parents=True)
    report.write_text("Independent AI review evidence.\n", encoding="utf-8")
    digest = hashlib.sha256(report.read_bytes()).hexdigest()
    options = {
        "archive_sha256": _ARCHIVE_SHA,
        "include_maturity": ["maturity_stable", "maturity_incubating"],
        "apply_review_holds": True,
        "review_holds": {
            "revision": _REVISION,
            "archive_sha256": _ARCHIVE_SHA,
            "reports": [
                {
                    "report": "docs/reviews/review.md",
                    "report_sha256": digest,
                    "records": [
                        {
                            "rule_file": "falco_rules.yaml",
                            "rule_name": "Write to a protected system file",
                            "reason_code": "source_description_condition_conflict",
                        }
                    ],
                }
            ],
        },
    }
    spec = _spec(**options)
    path = _write_rules(
        repository_root / "rules" / "falco_rules.yaml",
        [
            _rule(rule="Write to a protected system file"),
            _rule(rule="Other reviewed candidate"),
        ],
    )

    assert falco_review_holds(spec) == {
        "falco_rules.yaml:Write to a protected system file": "source_description_condition_conflict"
    }
    records = normalize_falco_rules(path, spec)
    assert [record.metadata["rule_name"] for record in records] == ["Other reviewed candidate"]

    spec.options["review_holds"]["reports"][0]["report_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="report hash differs"):
        normalize_falco_rules(path, spec)
