"""Literal fidelity checks compare source fields and expose no source text."""

import json
from pathlib import Path

from cyberlite.data.schema import Record, write_jsonl
from scripts.check_pilot_fidelity import main


def test_missing_source_field_is_counted(tmp_path: Path) -> None:
    catalog = tmp_path / "catalog.json"
    catalog.write_text(
        json.dumps(
            {
                "vulnerabilities": [
                    {
                        "cveID": "CVE-2020-1234",
                        "vendorProject": "Example",
                        "product": "Product",
                        "shortDescription": "Important description",
                        "dateAdded": "2020-01-01",
                        "knownRansomwareCampaignUse": "Unknown",
                    }
                ]
            }
        )
    )
    train = tmp_path / "train.jsonl"
    write_jsonl(
        [
            Record(
                id="one",
                source="cisa",
                license="CC0-1.0",
                prompt="Explain",
                response="Example Product 2020-01-01 Unknown",
                metadata={"cve_id": "CVE-2020-1234"},
            )
        ],
        train,
    )
    out = tmp_path / "report.json"
    assert (
        main(["--kind", "kev", "--catalog", str(catalog), "--train", str(train), "--out", str(out)])
        == 0
    )
    report = json.loads(out.read_text())
    assert report["field_mismatch"] == 1
    assert report["all_selected_fields_present"] == 0
    assert "CVE-2020-1234" not in out.read_text()
