from __future__ import annotations

import io
import json
import tarfile
from pathlib import Path

import pytest
from cyberlite.data.schema import Record, sha256_file, write_jsonl
from scripts.audit_go_vulndb import audit


def test_audit_is_count_only_and_detects_identifier_overlap(tmp_path: Path) -> None:
    archive = tmp_path / "source.tar.gz"
    payload = json.dumps(
        {
            "summary": "summary",
            "details": "details",
            "aliases": ["CVE-2024-1234"],
            "affected": [{"ranges": [{"events": [{"fixed": "1.2.3"}]}]}, {}],
        }
    ).encode()
    with tarfile.open(archive, "w:gz") as handle:
        entry = tarfile.TarInfo("vulndb-rev/data/osv/GO-2024-1.json")
        entry.size = len(payload)
        handle.addfile(entry, io.BytesIO(payload))
    evaluation = tmp_path / "eval.jsonl"
    evaluation.write_text(json.dumps({"question": "CVE-2024-1234"}) + "\n")
    cisa = tmp_path / "cisa"
    cisa.mkdir()
    record = Record(
        id="example", source="example", license="CC0-1.0", prompt="Q", response="CVE-2024-1234"
    )
    write_jsonl([record], cisa / "train.jsonl")
    for split in ("validation", "test"):
        write_jsonl([], cisa / f"{split}.jsonl")
    report = audit(archive, sha256_file(archive), [evaluation], cisa)
    assert report["counts"]["entries"] == 1
    assert report["counts"]["benchmark_cve_overlap"] == 1
    assert report["counts"]["cisa_cve_overlap"] == 1
    assert report["counts"]["has_fixed_event"] == 1
    assert report["counts"]["multiple_affected_packages"] == 1
    assert "CVE-2024-1234" not in json.dumps(report)
    with pytest.raises(ValueError, match="SHA-256"):
        audit(archive, "0" * 64, [evaluation], cisa)
