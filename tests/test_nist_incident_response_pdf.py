from __future__ import annotations

import subprocess
from dataclasses import replace
from pathlib import Path

import pytest
from cyberlite.data.schema import sha256_file
from cyberlite.data.sources import (
    SourceRegistry,
    normalize_nist_incident_response_pdf,
    normalize_source,
)

_HEADER = (
    " CSF Element           CSF Element Description              Priority       "
    "Recommendations, Considerations, Notes"
)


def _table_row(
    element_id: str,
    description: str,
    priority: str,
    notes: str,
) -> list[str]:
    description_start = _HEADER.find("CSF Element Description")
    priority_start = _HEADER.find("Priority")
    notes_start = _HEADER.find("Recommendations")
    width = priority_start - description_start
    parts: list[str] = []
    remaining = description
    first = True
    while remaining:
        chunk, remaining = remaining[:width], remaining[width:]
        line = [" "] * max(120, notes_start + len(notes))
        if first:
            line[1 : 1 + len(element_id)] = element_id
            line[description_start : description_start + len(chunk)] = chunk
            line[priority_start : priority_start + len(priority)] = priority
            line[notes_start : notes_start + len(notes)] = notes
            first = False
        else:
            line[description_start : description_start + len(chunk)] = chunk
        parts.append("".join(line).rstrip())
    return parts


def _profile_text() -> str:
    table2 = _table_row(
        "GV.OC-01",
        "The organizational mission is understood and informs cybersecurity risk management.",
        "Medium",
        "R1: Include the mission when prioritizing risk decisions.",
    )
    table3 = _table_row(
        "RS.MA-01",
        "The incident response-",
        "High",
        "C1: Coordinate response activities with affected service owners. [SP800-",
    )
    continuation = [" "] * 140
    description_start = _HEADER.find("CSF Element Description")
    notes_start = _HEADER.find("Recommendations")
    description_continuation = "and informs management decisions."
    notes_continuation = "Record the dependency rationale."
    continuation[description_start : description_start + len(description_continuation)] = (
        description_continuation
    )
    continuation[notes_start : notes_start + len(notes_continuation)] = notes_continuation
    table3_continuation = [" "] * 140
    description_wrap = "related stakeholders."
    table3_continuation[description_start : description_start + len(description_wrap)] = (
        description_wrap
    )
    citation_wrap = "218]"
    table3_continuation[notes_start : notes_start + len(citation_wrap)] = citation_wrap
    return "\n".join(
        [
            "NIST SP 800-61r3",
            "Table 2. CSF 2.0 Community Profile part 1: Preparation and Lessons Learned",
            _HEADER,
            *table2,
            "".join(continuation).rstrip(),
            "Table 3. CSF 2.0 Community Profile part 2: Incident Response",
            _HEADER,
            *table3,
            "".join(table3_continuation).rstrip(),
            "Appendix A. List of Symbols, Abbreviations, and Acronyms",
        ]
    )


def test_normalize_nist_incident_response_pdf_extracts_profile_rows(
    repo_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = SourceRegistry.load(repo_root / "data" / "sources.yaml").get("nist_800_61r3")
    pdf = tmp_path / "source.pdf"
    pdf.write_bytes(b"fixture PDF bytes")
    spec = replace(
        source,
        options={**source.options, "pdf_sha256": sha256_file(pdf)},
    )
    extracted = _profile_text()

    def fake_run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if command[-1] == "-v":
            return subprocess.CompletedProcess(
                command, 0, stdout="", stderr="pdftotext version 25.03.0"
            )
        return subprocess.CompletedProcess(command, 0, stdout=extracted, stderr="")

    monkeypatch.setattr("cyberlite.data.sources.subprocess.run", fake_run)
    records = normalize_source(pdf, spec)

    assert len(records) == 2
    by_id = {record.metadata["csf_element_id"]: record for record in records}
    assert set(by_id) == {"GV.OC-01", "RS.MA-01"}
    assert by_id["GV.OC-01"].metadata["priority"] == "medium"
    assert by_id["RS.MA-01"].metadata["priority"] == "high"
    assert "R1: Include the mission" in by_id["GV.OC-01"].response
    assert "Record the dependency rationale." in by_id["GV.OC-01"].response
    assert "C1: Coordinate response" in by_id["RS.MA-01"].response
    assert "incident response-related stakeholders." in by_id["RS.MA-01"].response
    assert "[SP800-218]" in by_id["RS.MA-01"].response
    assert by_id["RS.MA-01"].metadata["difficulty"] == "unclassified"
    assert (
        by_id["RS.MA-01"].metadata["difficulty_method"] == "not-calibrated-source-reference-card-v1"
    )
    assert by_id["RS.MA-01"].metadata["human_reviewed"] is False
    assert by_id["RS.MA-01"].metadata["pdf_extractor_version"] == "25.03.0"


def test_nist_incident_response_pdf_rejects_wrong_sha_before_extraction(
    repo_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = SourceRegistry.load(repo_root / "data" / "sources.yaml").get("nist_800_61r3")
    pdf = tmp_path / "source.pdf"
    pdf.write_bytes(b"not the pinned PDF")
    monkeypatch.setattr(
        "cyberlite.data.sources.subprocess.run",
        lambda *args, **kwargs: pytest.fail("pdftotext should not run"),
    )
    with pytest.raises(ValueError, match="SHA-256"):
        normalize_nist_incident_response_pdf(pdf, source)


def test_nist_incident_response_pdf_rejects_unpinned_pdftotext(
    repo_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = SourceRegistry.load(repo_root / "data" / "sources.yaml").get("nist_800_61r3")
    pdf = tmp_path / "source.pdf"
    pdf.write_bytes(b"fixture PDF bytes")
    spec = replace(source, options={**source.options, "pdf_sha256": sha256_file(pdf)})

    def fake_version(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            command, 0, stdout="", stderr="pdftotext version 24.02.0"
        )

    monkeypatch.setattr("cyberlite.data.sources.subprocess.run", fake_version)
    with pytest.raises(ValueError, match="version does not match"):
        normalize_nist_incident_response_pdf(pdf, spec)
