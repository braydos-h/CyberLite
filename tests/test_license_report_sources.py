from cyberlite.data.reports import build_license_report
from cyberlite.data.schema import Record
from cyberlite.data.sources import SourceSpec


def test_source_scope_restricts_license_level_guidance() -> None:
    record = Record(id="a", source="candidate", license="CC-BY-4.0", prompt="Q", response="A")
    candidate = SourceSpec(
        name="candidate",
        title="Candidate",
        kind="jsonl",
        license="CC-BY-4.0",
        allowed_uses=["research"],
        redistributable=False,
    )
    report = build_license_report(registry_sources=[candidate], records=[record])
    assert report["licenses"][0]["permitted_uses"] == ["research"]
    assert "Restricted or unapproved" in report["licenses"][0]["redistribution"]


def test_public_domain_guidance_is_not_nvd_specific_for_other_sources() -> None:
    record = Record(
        id="a", source="nist_800_61r3", license="Public-Domain", prompt="Q", response="A"
    )
    source = SourceSpec(
        name="nist_800_61r3",
        title="NIST SP 800-61 Rev. 3",
        kind="nist_ir_profile_pdf",
        license="Public-Domain",
        allowed_uses=["training", "research", "commercial-use", "redistribution"],
        redistributable=True,
        redistribution_notes="NIST requests attribution; do not imply endorsement.",
    )
    entry = build_license_report(registry_sources=[source], records=[record])["licenses"][0]
    assert "NVD" not in entry["restrictions"]
    assert "NIST requests attribution" in entry["source_redistribution_notes"]
    assert "source-specific territorial" in entry["unresolved"][0]
