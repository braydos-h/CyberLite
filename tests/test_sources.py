from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest
from cyberlite.data.sources import SourceRegistry, normalize_source


@pytest.fixture
def registry(repo_root: Path) -> SourceRegistry:
    return SourceRegistry.load(repo_root / "data" / "sources.yaml")


def test_registry_requires_license(repo_root: Path, tmp_path: Path) -> None:
    path = tmp_path / "sources.yaml"
    path.write_text(
        "schema_version: 1\nsources:\n  bad:\n    title: Bad\n    kind: jsonl\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="license"):
        SourceRegistry.load(path)


def test_registry_unknown_source(registry: SourceRegistry) -> None:
    with pytest.raises(KeyError):
        registry.get("does-not-exist")


def test_stix_attack_normalization(tmp_path: Path, registry: SourceRegistry) -> None:
    bundle = {
        "type": "bundle",
        "objects": [
            {
                "type": "attack-pattern",
                "name": "Command and Scripting Interpreter",
                "description": (
                    "Adversaries may abuse command and script interpreters to execute "
                    "commands, scripts, or binaries. Detection should correlate parent "
                    "process, user context, and command-line content."
                ),
                "external_references": [{"source_name": "mitre-attack", "external_id": "T1059"}],
                "x_mitre_platforms": ["Linux", "Windows"],
                "kill_chain_phases": [{"phase_name": "execution"}],
                "x_mitre_detection": (
                    "Monitor process creation and correlate unusual shell invocations with "
                    "service accounts and network activity."
                ),
            }
        ],
    }
    path = tmp_path / "attack.json"
    path.write_text(json.dumps(bundle), encoding="utf-8")
    records = normalize_source(path, registry.get("mitre_attack"))
    assert len(records) == 1
    assert records[0].task == "attack-technique"
    assert records[0].license == "MITRE-ATTACK"
    assert "T1059" in records[0].prompt
    assert records[0].metadata["attack_id"] == "T1059"


def test_cwe_zip_normalization(tmp_path: Path, registry: SourceRegistry) -> None:
    xml = """<?xml version="1.0"?>
    <Weaknesses>
      <Weakness ID="79" Name="Improper Neutralization of Input During Web Page Generation">
        <Description>User-controlled input is placed into HTML output without encoding.</Description>
        <Extended_Description>Reflected and stored cross-site scripting can execute script in a victim browser.</Extended_Description>
        <Potential_Mitigations><Mitigation>Use context-aware output encoding.</Mitigation></Potential_Mitigations>
        <Detection_Methods><Method>Inspect rendering sinks and run authorized tests.</Method></Detection_Methods>
      </Weakness>
    </Weaknesses>"""
    xml_path = tmp_path / "cwe.xml"
    xml_path.write_text(xml, encoding="utf-8")
    archive = tmp_path / "cwe.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        handle.write(xml_path, arcname="cwe.xml")
    records = normalize_source(archive, registry.get("mitre_cwe"))
    assert len(records) == 1
    assert records[0].metadata["cwe_id"] == "CWE-79"
    assert "output encoding" in records[0].response


def test_nvd_normalization(tmp_path: Path, registry: SourceRegistry) -> None:
    page = {
        "vulnerabilities": [
            {
                "cve": {
                    "id": "CVE-2021-0001",
                    "descriptions": [
                        {
                            "lang": "en",
                            "value": (
                                "A synthetic vulnerability description long enough to pass "
                                "the minimum response length. It affects a network service "
                                "and permits denial of service."
                            ),
                        }
                    ],
                    "metrics": {
                        "cvssMetricV31": [
                            {
                                "cvssData": {
                                    "baseSeverity": "HIGH",
                                    "baseScore": 7.5,
                                    "vectorString": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H",
                                }
                            }
                        ]
                    },
                    "weaknesses": [{"description": [{"lang": "en", "value": "CWE-400"}]}],
                    "references": [{"url": "https://example.invalid/advisory"}],
                }
            }
        ]
    }
    path = tmp_path / "nvd.json"
    path.write_text(json.dumps(page), encoding="utf-8")
    records = normalize_source(path, registry.get("nist_nvd"))
    assert len(records) == 1
    assert records[0].metadata["cve_id"] == "CVE-2021-0001"
    assert "CVSS 7.5" in records[0].response
    assert "CWE-400" in records[0].response


def test_markdown_directory_normalization(tmp_path: Path, registry: SourceRegistry) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "ssh.md").write_text(
        "# SSH hardening\n\n"
        + "Disable password authentication and use short-lived certificates. " * 10
        + "\n\n## Logging\n\n"
        + "Forward authentication events to a central collector and alert on repeated failures. "
        * 10,
        encoding="utf-8",
    )
    spec = registry.get("owasp_cheatsheets")
    records = normalize_source(docs, spec)
    assert records
    assert all(record.source == "owasp_cheatsheets" for record in records)
    assert all(record.license == "CC-BY-SA-4.0" for record in records)


def test_manpage_without_spdx_is_quarantined(tmp_path: Path, registry: SourceRegistry) -> None:
    page = tmp_path / "unknown.5"
    page.write_text(
        ".TH unknown 5\n.SH DESCRIPTION\n"
        + "An operational description without an explicit license. " * 8
        + "\n",
        encoding="utf-8",
    )
    from dataclasses import replace

    spec = replace(
        registry.get("linux_man_pages"),
        options={"min_section_chars": 20},
    )
    from cyberlite.data.sources import normalize_source_outcome

    outcome = normalize_source_outcome(page, spec)
    assert outcome.records == []


def test_markdown_opt_in_section_selection_and_source_question(
    tmp_path: Path, registry: SourceRegistry
) -> None:
    from dataclasses import replace

    path = tmp_path / "doc.md"
    path.write_text(
        "# Keep this\n\n"
        + "Useful source material. " * 12
        + "\n\n```sh\ngo vet ./...\n```\n\n"
        + "# Exclude this\n\n"
        + "Other source material. " * 12,
        encoding="utf-8",
    )
    spec = replace(
        registry.get("go_security_best_practices"),
        options={
            "include_headings": ["Keep this"],
            "prompt_style": "source-section",
        },
    )
    records = normalize_source(path, spec)
    assert len(records) == 1
    assert records[0].metadata["heading"] == "Keep this"
    assert records[0].prompt == (
        "What does Go Security Best Practices for Go Developers say about 'Keep this'?"
    )
    assert "go vet ./..." in records[0].response
    assert records[0].license == "BSD-3-Clause"


def test_cisa_kev_preserves_snapshot_and_rejects_malformed_catalog(
    tmp_path: Path, registry: SourceRegistry
) -> None:
    entry = {
        "cveID": "CVE-2024-12345",
        "vendorProject": "Example",
        "product": "Widget",
        "shortDescription": "A fictional vulnerability affects a widget in certain configurations.",
        "dateAdded": "2024-01-01",
        "knownRansomwareCampaignUse": "Unknown",
        "notes": "https://third-party.invalid/not-ingested",
        "requiredAction": "A due date that does not apply universally.",
    }
    payload = {"catalogVersion": "2024.01.01", "count": 1, "vulnerabilities": [entry]}
    path = tmp_path / "kev.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    records = normalize_source(path, registry.get("cisa_kev"))
    assert len(records) == 1
    record = records[0]
    assert record.metadata["cve_id"] == "CVE-2024-12345"
    assert record.metadata["catalog_version"] == "2024.01.01"
    assert record.metadata["generation_method"] == "deterministic-catalog-template-v1"
    assert record.metadata["origin"] == "source-derived"
    assert record.metadata["review_status"] == "automated-screened"
    assert record.metadata["human_reviewed"] is False
    assert record.license == "CC0-1.0"
    assert "Unknown ransomware-use value does not mean" in record.response
    assert "third-party.invalid" not in record.response
    assert "A due date that does not apply universally" not in record.response
    from cyberlite.data.sources import normalize_source_outcome

    payload["vulnerabilities"].append(entry)
    payload["count"] = 2
    path.write_text(json.dumps(payload), encoding="utf-8")
    outcome = normalize_source_outcome(path, registry.get("cisa_kev"))
    assert not outcome.records
    assert "duplicate" in outcome.errors[0].error


def test_nist_guidance_excludes_incomplete_and_withdrawn_and_groups_enhancements(
    tmp_path: Path, registry: SourceRegistry
) -> None:
    from cyberlite.data.sources import normalize_nist_control_guidance

    prose = "Guidance explains security and privacy considerations for this defensive control. " * 4
    child = {
        "id": "ac-2.1",
        "title": "Enhancement",
        "parts": [{"name": "guidance", "prose": prose + " enhanced"}],
    }
    root = {
        "id": "ac-2",
        "title": "Account management",
        "parts": [{"name": "guidance", "prose": prose}],
        "controls": [child],
    }
    skipped = {
        "id": "ac-3",
        "title": "Incomplete",
        "parts": [{"name": "guidance", "prose": prose + " {{ insert: param, x }}"}],
    }
    withdrawn = {
        "id": "ac-4",
        "title": "Withdrawn",
        "props": [{"name": "status", "value": "withdrawn"}],
        "parts": [{"name": "guidance", "prose": prose}],
    }
    payload = {
        "catalog": {
            "metadata": {"version": "5.2.0"},
            "groups": [{"title": "Access Control", "controls": [root, skipped, withdrawn]}],
        }
    }
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    records = normalize_nist_control_guidance(path, registry.get("nist_800_53_guidance"))
    assert len(records) == 2
    assert {r.metadata["group"] for r in records} == {"nist_800_53_guidance:ac-2"}
    assert records[1].metadata["control_label"] == "AC-2(1)"
    assert "AC-2(1)" in records[1].prompt
    assert all(r.metadata["review_status"] == "automated-screened" for r in records)
    assert all("full control" in r.response for r in records)
