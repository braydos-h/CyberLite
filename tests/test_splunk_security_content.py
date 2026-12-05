from __future__ import annotations

import hashlib
import io
import tarfile
import uuid
from pathlib import Path

import pytest
import yaml
from cyberlite.data.sources import (
    SourceSpec,
    normalize_splunk_security_content,
    splunk_detection_rejection_reasons,
)
from scripts.audit_splunk_candidate import audit_archive

_REVISION = "689e177da0c31da9154b51d3dbdd2af40462a03c"
_ARCHIVE_SHA = "c288ca8642e90c4d76c678fba2527d9d7cbbac0441f847687fd94fbea8cab94e"


def _spec(**option_updates: object) -> SourceSpec:
    options: dict[str, object] = {"archive_sha256": _ARCHIVE_SHA}
    options.update(option_updates)
    return SourceSpec(
        name="splunk_security_content",
        title="Splunk Security Content",
        kind="yaml_rules",
        license="Apache-2.0",
        homepage="https://github.com/splunk/security_content",
        url=f"https://codeload.github.com/splunk/security_content/tar.gz/{_REVISION}",
        revision=_REVISION,
        license_url=(f"https://github.com/splunk/security_content/blob/{_REVISION}/LICENSE"),
        allowed_uses=["training", "research", "commercial-use", "redistribution"],
        redistributable=True,
        attribution_required=True,
        options=options,
    )


def _rule(**updates: object) -> dict[str, object]:
    value: dict[str, object] = {
        "id": str(uuid.uuid4()),
        "name": "Blocked child process from service",
        "status": "production",
        "type": "TTP",
        "description": "Detects a blocked process spawned by a service account.",
        "search": 'index=windows sourcetype=process action="blocked" | `filter_by_default`',
        "how_to_implement": "Enable the documented endpoint process telemetry first.",
        "known_false_positives": "Approved service installers can create child processes.",
        "data_source": ["Windows process event"],
        "asset_type": ["Endpoint"],
        "product": ["Splunk Enterprise Security"],
        "category": ["Access"],
        "security_domain": ["endpoint"],
        "mitre_attack_id": ["T1059.001"],
        "author": "Splunk",
        "references": ["https://docs.splunk.com/example"],
    }
    value.update(updates)
    return value


def _write_rule(path: Path, rule: dict[str, object]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(rule, sort_keys=False), encoding="utf-8")
    return path


def test_normalize_splunk_production_rule_preserves_provenance_and_macro_caveat(
    tmp_path: Path,
) -> None:
    path = _write_rule(tmp_path / "detections" / "rule.yml", _rule())
    records = normalize_splunk_security_content(path, _spec(card_text_version=2))

    assert len(records) == 1
    record = records[0]
    assert record.task == "detection-engineering"
    assert record.license == "Apache-2.0"
    assert record.url.endswith(f"/blob/{_REVISION}/detections/rule.yml")
    assert record.metadata["source_archive_sha256"] == _ARCHIVE_SHA
    assert record.metadata["rule_status"] == "production"
    assert record.metadata["mitre_attack_id"] == ["T1059.001"]
    assert record.metadata["macro_references_unexpanded"] == ["filter_by_default"]
    assert record.metadata["spl_syntax_verified"] is False
    assert record.metadata["human_reviewed"] is False
    assert "not executed" in record.response
    assert "Validate the macro definitions" in record.response
    assert "not independently verified" in record.response
    assert "not a guarantee of zero false positives" in record.response
    assert "author" not in record.metadata
    assert (
        record.metadata["mitre_attack_verification"] == "upstream_tags_not_independently_verified"
    )


def test_v1_card_text_preserves_original_template(tmp_path: Path) -> None:
    path = _write_rule(tmp_path / "detections" / "rule.yml", _rule())

    record = normalize_splunk_security_content(path, _spec())[0]

    assert (
        record.metadata["generation_method"] == "deterministic-splunk-production-detection-card-v1"
    )
    assert "Documented false positives:" in record.response
    assert "MITRE ATT&CK mapping:" in record.response
    assert "documented false-positive considerations" in record.prompt
    assert "mitre_attack_verification" not in record.metadata


def test_macro_extraction_ignores_markdown_fences_but_keeps_spl_macros(
    tmp_path: Path,
) -> None:
    search = (
        "`wineventlog_security`\n"
        "EventCode=5145\n"
        "```\n"
        "We Select only write-related operations:\n"
        "    0x2 = WriteData (create/write file)\n"
        "```\n"
        "| `high_frequency_copy_filter`"
    )
    path = _write_rule(tmp_path / "detections" / "fenced_search.yml", _rule(search=search))

    record = normalize_splunk_security_content(path, _spec(card_text_version=2))[0]

    assert record.metadata["macro_references_unexpanded"] == [
        "high_frequency_copy_filter",
        "wineventlog_security",
    ]
    assert record.metadata["macro_reference_parse_method"] == "single_line_single_backtick_v1"


def test_source_option_escapes_nfkc_changed_codepoints_without_losing_behavior(
    tmp_path: Path,
) -> None:
    path = _write_rule(
        tmp_path / "detections" / "unicode_obfuscation.yml",
        _rule(description="Detect a command path such as /ᵖᵃckᵃge."),
    )

    legacy = normalize_splunk_security_content(path, _spec(card_text_version=2))[0]
    corrected = normalize_splunk_security_content(
        path,
        _spec(card_text_version=2, preserve_nfkc_changed_characters=True),
    )[0]

    assert "/package" in legacy.response
    assert "nfkc_escape_method" not in legacy.metadata
    assert "/\\u1d56\\u1d43ck\\u1d43ge" in corrected.response
    assert "literal ASCII Unicode escape sequences" in corrected.response
    assert corrected.metadata["nfkc_changed_codepoints_escaped"] == {
        "description": ["U+1D43", "U+1D56"]
    }
    assert corrected.metadata["nfkc_escape_method"] == "unicode_escape_before_nfkc_v1"


@pytest.mark.parametrize(
    ("updates", "reason"),
    [
        ({"status": "experimental"}, "status_not_production"),
        ({"search": "index=x client=203.0.113.10"}, "ipv4_literal"),
        ({"search": 'index=x url="https://example.test/path"'}, "url_literal"),
        ({"search": 'index=x domain="example.com"'}, "common_tld_hostname_literal"),
        ({"search": "x=" + "a" * 4_001}, "search_too_long"),
    ],
)
def test_splunk_rule_filter_excludes_nonproduction_and_live_network_literals(
    updates: dict[str, object], reason: str
) -> None:
    assert reason in splunk_detection_rejection_reasons(_rule(**updates))


def test_normalizer_uses_safe_yaml_loader_for_untrusted_source(tmp_path: Path) -> None:
    path = tmp_path / "detections" / "malicious.yml"
    path.parent.mkdir(parents=True)
    path.write_text("!!python/object/apply:os.system ['echo should-not-run']\n", encoding="utf-8")
    with pytest.raises(yaml.YAMLError):
        normalize_splunk_security_content(path, _spec())


def test_invalid_attack_mapping_is_screened_before_normalization(tmp_path: Path) -> None:
    path = _write_rule(
        tmp_path / "detections" / "invalid.yml",
        _rule(mitre_attack_id=["T1059.bad"]),
    )
    rule = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert "invalid_schema" in splunk_detection_rejection_reasons(rule)
    assert normalize_splunk_security_content(path, _spec()) == []


def test_ai_review_hold_is_applied_only_when_explicitly_enabled(tmp_path: Path) -> None:
    rule_id = "121b0b11-f8ac-4ed6-a132-3800ca4fc07a"
    path = _write_rule(tmp_path / "detections" / "held.yml", _rule(id=rule_id))
    hold_spec = _spec()
    hold_spec.options = {
        **hold_spec.options,
        "apply_review_holds": True,
        "review_holds": {
            "revision": _REVISION,
            "archive_sha256": _ARCHIVE_SHA,
            "report": "docs/reviews/example-review.md",
            "report_sha256": "d" * 64,
            "records": [{"rule_id": rule_id, "reason_code": "unsupported_attack_mapping"}],
        },
    }

    assert len(normalize_splunk_security_content(path, _spec())) == 1
    assert normalize_splunk_security_content(path, hold_spec) == []


def test_ai_review_hold_fails_closed_for_revision_mismatch(tmp_path: Path) -> None:
    path = _write_rule(
        tmp_path / "detections" / "held.yml",
        _rule(id="121b0b11-f8ac-4ed6-a132-3800ca4fc07a"),
    )
    hold_spec = _spec()
    hold_spec.options = {
        **hold_spec.options,
        "apply_review_holds": True,
        "review_holds": {
            "revision": "0" * 40,
            "archive_sha256": _ARCHIVE_SHA,
            "report": "docs/reviews/example-review.md",
            "report_sha256": "d" * 64,
            "records": [],
        },
    }

    with pytest.raises(ValueError, match="different source revision"):
        normalize_splunk_security_content(path, hold_spec)


def test_ai_review_holds_support_multiple_hash_bound_reports() -> None:
    spec = _spec(
        apply_review_holds=True,
        review_holds={
            "revision": _REVISION,
            "archive_sha256": _ARCHIVE_SHA,
            "reports": [
                {
                    "report": "docs/reviews/first.md",
                    "report_sha256": "a" * 64,
                    "records": [
                        {
                            "rule_id": "121b0b11-f8ac-4ed6-a132-3800ca4fc07a",
                            "reason_code": "unsupported_attack_mapping",
                        }
                    ],
                },
                {
                    "report": "docs/reviews/second.md",
                    "report_sha256": "b" * 64,
                    "records": [
                        {
                            "rule_id": "b49b6ef4-57cd-4d42-bd7e-64e00f11cc87",
                            "reason_code": "unsupported_attack_mapping",
                        }
                    ],
                },
            ],
        },
    )

    from cyberlite.data.sources import splunk_review_holds

    assert len(splunk_review_holds(spec)) == 2


def test_archive_audit_reports_counts_without_exporting_rule_text(tmp_path: Path) -> None:
    root = f"security_content-{_REVISION}"
    archive = tmp_path / "splunk.tar.gz"
    rule = _rule(description="Detect a command path such as /ᵖᵃckᵃge.")
    license_path = (
        Path(__file__).resolve().parents[1]
        / "data/licenses/splunk-security-content-689e177-LICENSE"
    )
    license_text = license_path.read_bytes()
    rule_text = yaml.safe_dump(rule, sort_keys=False).encode()
    with tarfile.open(archive, "w:gz") as handle:
        for name, content in (
            (f"{root}/LICENSE", license_text),
            (f"{root}/detections/rule.yml", rule_text),
        ):
            member = tarfile.TarInfo(name)
            member.size = len(content)
            handle.addfile(member, io.BytesIO(content))

    report = audit_archive(archive, hashlib.sha256(archive.read_bytes()).hexdigest(), _REVISION)

    assert report["license"]["identifier"] == "Apache-2.0"
    assert report["license"]["repository_copy_sha256"] == report["license"]["license_sha256"]
    assert report["detection_yaml"]["candidate_files"] == 1
    assert report["detection_yaml"]["eligible_after_deterministic_screens"] == 1
    nfkc = report["detection_yaml"]["nfkc_changed_codepoints"]
    assert nfkc["eligible_records_with_changes"] == 1
    assert nfkc["eligible_after_review_holds_with_changes"] == 1
    assert nfkc["fields_in_records"] == {"description": 1}
    assert nfkc["codepoint_occurrences"] == {"U+1D43": 2, "U+1D56": 1}
    assert report["content_exported"] is False
    assert rule["search"] not in str(report)


def test_archive_audit_rejects_hash_mismatch(tmp_path: Path) -> None:
    archive = tmp_path / "splunk.tar.gz"
    archive.write_bytes(b"not the pinned source archive")

    with pytest.raises(ValueError, match="SHA-256 differs"):
        audit_archive(archive, _ARCHIVE_SHA, _REVISION)
