from pathlib import Path

import pytest
from scripts.audit_kev_dedup import audit, description_jaccard


def test_description_similarity_ignores_case_and_repetition() -> None:
    assert description_jaccard("Red BLUE red", "blue red") == 1.0
    assert description_jaccard("alpha beta", "beta gamma") == pytest.approx(1 / 3)
    assert description_jaccard("", "") == 1.0


def test_audit_refuses_unpinned_input(tmp_path: Path) -> None:
    raw = tmp_path / "raw.json"
    raw.write_text("{}", encoding="utf-8")
    config = tmp_path / "config.yaml"
    config.write_text(
        "schema_version: 1\nsources:\n  - name: cisa_kev\n    sha256: " + "a" * 64 + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="SHA-256"):
        audit(config, raw, tmp_path / "unused.jsonl")
