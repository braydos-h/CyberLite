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
