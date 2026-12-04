from __future__ import annotations

from cyberlite.data.schema import Record
from cyberlite.data.semantic import deduplicate_near, find_near_duplicates, shingles


def _record(identifier: str, text: str) -> Record:
    return Record(
        id=identifier,
        source="test",
        license="Synthetic",
        task="knowledge",
        prompt="q",
        response=text,
        metadata={"group": identifier},
    )


def test_shingles_are_stable() -> None:
    assert shingles("a b c d e f") == shingles("a b c d e f")
    assert shingles("") == set()


def test_near_duplicate_detected() -> None:
    base = " ".join(f"word{index}" for index in range(60))
    first = _record("a", base)
    second = _record("b", base + " extra")
    third = _record("c", " ".join(f"other{index}" for index in range(60)))
    pairs = find_near_duplicates([first, second, third], threshold=0.8)
    assert any(pair.left_id == "a" and pair.right_id == "b" for pair in pairs)
    kept, removed = deduplicate_near([first, second, third], threshold=0.8)
    assert {record.id for record in kept} == {"a", "c"}
    assert removed


def test_unrelated_records_are_kept() -> None:
    first = _record("a", " ".join(f"alpha{index}" for index in range(60)))
    second = _record("b", " ".join(f"beta{index}" for index in range(60)))
    assert find_near_duplicates([first, second], threshold=0.8) == []


def test_candidate_cap_is_reported_and_strict_dedup_fails() -> None:
    import pytest

    rows = [_record(str(i), "identical detailed security text " * 20) for i in range(4)]
    stats: dict[str, int | bool] = {}
    find_near_duplicates(rows, max_pairs=1, stats=stats)
    assert stats["candidate_cap_hit"] is True
    assert stats["records_started"] < len(rows)
    with pytest.raises(ValueError, match="screen is incomplete"):
        deduplicate_near(rows, max_pairs=1, require_complete=True)


def test_synthesis_candidate_limit_is_configurable(tmp_path) -> None:
    import pytest
    from cyberlite.data.build_synthesis import BuildOptions
    from scripts.synthesize_dataset import _resolve, build_parser

    args = build_parser().parse_args(["--semantic-max-pairs", "1234"])
    assert _resolve(args).semantic_max_pairs == 1234
    options = BuildOptions(
        packs_dir=tmp_path, out_dir=tmp_path, manifest_dir=tmp_path, semantic_max_pairs=0
    )
    with pytest.raises(ValueError, match="semantic_max_pairs"):
        options.validate()


def test_cross_split_minhash_preserves_heldout_and_quarantines_group() -> None:
    from cyberlite.data.semantic import quarantine_cross_split_near

    text = "a distinctive detailed security explanation " * 30
    train = _record("train", text)
    train.split = "train"
    train.metadata["group"] = "g"
    sibling = _record("sibling", "different content " * 40)
    sibling.split = "train"
    sibling.metadata["group"] = "g"
    heldout = _record("heldout", text)
    heldout.split = "validation"
    splits = {"train": [train, sibling], "validation": [heldout], "test": []}
    result, report = quarantine_cross_split_near(splits, max_pairs=100)
    assert result["train"] == []
    assert result["validation"] == [heldout]
    assert report["cross_split_pairs"] == 1
    assert report["removed_by_split"] == {"train": 2, "validation": 0, "test": 0}


def test_cross_split_minhash_rejects_candidate_cap() -> None:
    import pytest
    from cyberlite.data.semantic import quarantine_cross_split_near

    rows = [_record(str(i), "identical source text " * 20) for i in range(4)]
    for row in rows:
        row.split = "train"
    with pytest.raises(ValueError, match="screen is incomplete"):
        quarantine_cross_split_near({"train": rows, "validation": [], "test": []}, max_pairs=1)


def test_cross_split_minhash_rejects_unknown_split() -> None:
    import pytest
    from cyberlite.data.semantic import quarantine_cross_split_near

    with pytest.raises(ValueError, match="unknown dataset split"):
        quarantine_cross_split_near({"holdout": [_record("h", "example text")]})


def test_saturated_minhash_does_not_hash_remaining_records(monkeypatch) -> None:
    from cyberlite.data import semantic

    rows = [_record(str(i), "identical source text " * 20) for i in range(20)]
    original = semantic.minhash_signature
    calls = 0

    def count_calls(values, *, count=64):
        nonlocal calls
        calls += 1
        return original(values, count=count)

    monkeypatch.setattr(semantic, "minhash_signature", count_calls)
    stats: dict[str, int | bool] = {}
    semantic.find_near_duplicates(rows, max_pairs=1, stats=stats)
    assert stats["candidate_cap_hit"] is True
    assert calls == 2


def test_minhash_candidate_budget_is_not_exceeded_within_a_bucket() -> None:
    rows = [_record(str(i), "identical source text " * 20) for i in range(10)]
    stats: dict[str, int | bool] = {}
    find_near_duplicates(rows, max_pairs=2, stats=stats)
    assert stats["candidate_cap_hit"] is True
    assert stats["candidate_pairs"] == 2
