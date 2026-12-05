import pytest
from scripts import shadow_go_vulndb_dedup as shadow


def test_shadow_retains_new_anchor_and_uses_it_later(monkeypatch: pytest.MonkeyPatch) -> None:
    hashes = {"alpha": 0, "bravo": 1, "charlie": 3}
    monkeypatch.setattr(shadow, "simhash64", hashes.__getitem__)
    rule = shadow.ShadowDeduper(0.9)
    assert rule.consider("alpha", frozenset({"first"}), frozenset())
    # b is SimHash-near a, but source confirmation fails so b becomes an anchor.
    assert rule.consider("bravo", frozenset({"second"}), frozenset())
    # c does not match a's description; it is removed using the new b anchor.
    assert not rule.consider("charlie", frozenset({"second"}), frozenset())
    assert rule.stats()["kept"] == 2
    assert rule.stats()["near_removed"] == 1
    assert rule.stats()["retained_after_unconfirmed_near"] == 1


def test_alias_confirmation_is_optional_and_exact_duplicates_still_drop(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    hashes = {"alpha": 0, "bravo": 1}
    monkeypatch.setattr(shadow, "simhash64", hashes.__getitem__)
    rule = shadow.ShadowDeduper(1.0, allow_alias=True)
    assert rule.consider("alpha", frozenset({"first"}), frozenset({"shared"}))
    assert not rule.consider("bravo", frozenset({"different"}), frozenset({"shared"}))
    assert not rule.consider("alpha", frozenset({"changed"}), frozenset())
    assert rule.stats()["confirmed_by_alias"] == 1
    assert rule.stats()["exact_removed"] == 1
