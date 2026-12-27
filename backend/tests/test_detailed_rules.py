"""The detailed-patrika rule library: checker, loader and review export."""

from backend.app.detailed import rules
from tools import check_detailed_rules, export_detailed_rules_review


def test_library_passes_the_checker():
    assert check_detailed_rules.problems() == []


def test_every_planet_sign_and_house_has_a_record():
    signs = {(r["when"]["planet"], r["when"]["sign"]) for r in rules.load("planets_sign")}
    seven = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
    assert signs == {(p, s) for p in seven for s in range(12)}
    houses = {(r["when"]["planet"], r["when"]["house"]) for r in rules.load("planets_house")}
    assert houses == {(p, h) for p in (*seven, "rahu", "ketu") for h in range(1, 13)}
    assert {r["when"]["house"] for r in rules.load("houses")} == set(range(1, 13)) - {8}  # ch. 19 is lifespan (B520)


def test_match_and_by_id():
    found = rules.match("planets_sign", {"planet": "sun", "sign": 0})
    assert [r["id"] for r in found] == ["ps.sun.aries.1", "ps.sun.aries.2"]
    assert rules.match("planets_sign", {"planet": "sun"}) == []
    assert rules.by_id("ps.sun.aries.1") == found[0]
    assert rules.by_id("no.such.rule") is None


def test_the_checker_catches_bad_records():
    good = rules.by_id("ps.sun.aries.1")
    bad = {**good, "text": {**good["text"], "en": "A dangerous placement."}, "source": {**good["source"], "url": ""}}
    found = check_detailed_rules.record_problems("planets_sign", bad)
    assert any("banned" in p for p in found) and "source.url missing" in found


def test_review_export_is_current():
    assert export_detailed_rules_review.main(["--check"]) == 0
