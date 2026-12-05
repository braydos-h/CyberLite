from __future__ import annotations

import io
import json
import tarfile
from pathlib import Path

import pytest
from scripts.audit_psf_candidate import audit_archive


def _write_member(archive: tarfile.TarFile, name: str, content: bytes) -> None:
    info = tarfile.TarInfo(name)
    info.size = len(content)
    archive.addfile(info, io.BytesIO(content))


def _make_archive(path: Path, *, unsafe: bool = False) -> str:
    root = "advisory-database-888015b3259f27b08439109e29c6ea8d2eaf0c8a"
    payload = {
        "id": "PSF-2024-1",
        "aliases": ["CVE-2024-12345"],
        "published": "2024-01-01T00:00:00Z",
        "modified": "2024-02-01T00:00:00Z",
        "summary": "A sample vulnerability summary.",
        "details": "A sample description with contact person@example.test.",
        "affected": [],
    }
    with tarfile.open(path, "w:gz") as archive:
        _write_member(archive, f"{root}/LICENSE", b"CC BY 4.0")
        _write_member(archive, f"{root}/README.md", b"Historical CVE-derived entries.")
        _write_member(
            archive,
            f"{root}/advisories/python/PSF-2024-1.json",
            json.dumps(payload).encode(),
        )
        if unsafe:
            _write_member(archive, "../outside.txt", b"unsafe")
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_psf_source_audit_is_count_only_and_hash_bound(tmp_path: Path) -> None:
    archive = tmp_path / "source.tar.gz"
    digest = _make_archive(archive)

    report = audit_archive(archive, expected_sha256=digest, expected_count=1)

    assert report["advisory_files"] == 1
    assert report["product_directory_counts"] == {"python": 1}
    assert report["alias_prefix_counts"] == {"CVE": 1}
    assert report["records_with_email_shaped_strings"] == 1
    assert "person@example.test" not in json.dumps(report)
    assert report["license_bytes"] == len(b"CC BY 4.0")
    assert report["readme_bytes"] == len(b"Historical CVE-derived entries.")

    with pytest.raises(ValueError, match="SHA-256"):
        audit_archive(archive, expected_sha256="0" * 64, expected_count=1)


def test_psf_source_audit_rejects_unsafe_archive_members(tmp_path: Path) -> None:
    archive = tmp_path / "unsafe.tar.gz"
    digest = _make_archive(archive, unsafe=True)

    with pytest.raises(ValueError, match="unsafe"):
        audit_archive(archive, expected_sha256=digest, expected_count=1)
