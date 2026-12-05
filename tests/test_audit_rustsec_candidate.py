from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from scripts.audit_rustsec_candidate import audit


def test_rustsec_audit_counts_license_and_content_flags_without_exporting_text(
    tmp_path: Path,
) -> None:
    archive = tmp_path / "source.tar.gz"
    archive.write_bytes(b"pinned archive bytes")
    source = tmp_path / "advisory-db-test"
    (source / "LICENSE.txt").parent.mkdir(parents=True)
    (source / "LICENSE.txt").write_text("license")
    crate_dir = source / "crates" / "example"
    crate_dir.mkdir(parents=True)
    (crate_dir / "RUSTSEC-2024-0001.md").write_text(
        """```toml
[advisory]
id = "RUSTSEC-2024-0001"
package = "example"
aliases = ["CVE-2024-12345", "GHSA-abcd-1234-5678"]
categories = ["crypto-failure"]
```

# A safe description

This body has a fenced example and a contact test@example.invalid.
```text
inert example
```
"""
    )
    (crate_dir / "RUSTSEC-2024-0002.md").write_text(
        """```toml
[advisory]
id = "RUSTSEC-2024-0002"
package = "example"
license = "CC-BY-4.0"
url = "https://github.com/example/repo/security/advisories/GHSA-abcd-1234-5678"
```

# Another safe description

This text must not appear in the count-only report.
"""
    )

    result = audit(archive, source, hashlib.sha256(archive.read_bytes()).hexdigest(), "test")

    assert result["advisories"]["files"] == 2
    assert result["advisories"]["license_counts"] == {"CC-BY-4.0": 1, "CC0-1.0": 1}
    assert result["advisories"]["cc0_records_with_ghsa_alias"] == 1
    assert result["advisories"]["ccby_records_with_direct_ghsa_url"] == 1
    assert result["content_risk_counts"]["records_with_code_fences"] == 1
    assert result["content_risk_counts"]["records_with_email_pattern_in_body"] == 1
    assert "must not appear" not in str(result)


def test_rustsec_audit_fails_on_archive_hash_mismatch(tmp_path: Path) -> None:
    archive = tmp_path / "source.tar.gz"
    archive.write_bytes(b"pinned archive bytes")
    with pytest.raises(ValueError, match="SHA-256"):
        audit(archive, tmp_path, "0" * 64, "test")


def test_rustsec_audit_fails_when_source_directory_revision_mismatches(
    tmp_path: Path,
) -> None:
    archive = tmp_path / "source.tar.gz"
    archive.write_bytes(b"pinned archive bytes")
    source = tmp_path / "advisory-db-other"
    source.mkdir()
    (source / "LICENSE.txt").write_text("license")
    with pytest.raises(ValueError, match="pinned revision"):
        audit(archive, source, hashlib.sha256(archive.read_bytes()).hexdigest(), "test")
