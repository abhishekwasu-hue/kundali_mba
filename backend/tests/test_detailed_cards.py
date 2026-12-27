"""Change order 15 in the patrika: cards under weakening points, one full card per guidance entry, tempering.
Made-up births only."""

from datetime import date, time

from backend.app import pdf as _pdf  # noqa: F401 - the import order of the app
from backend.app.detailed import cards
from backend.app.detailed.contract import Claim, Factor, Rule, Section
from backend.karma import contract


def _rule(rule_id: str, polarity: str = "care") -> Rule:
    return Rule(text="A sentence about this weak point.", rule_ids=[rule_id], source="BPHS 1", polarity=polarity)


def _card(factor_id: str) -> Factor:
    words = "A full sentence with enough words here."
    return Factor(factor_id=factor_id, rule_ids=["c.x"], what=words, why=words, source="", daily=words,
                  reduces=words, actions=[words, words], improves=words, closing=words)  # fmt: skip


def _section(*blocks) -> Section:
    return Section(id="houses", title="t", intro=["a", "b"], blocks=list(blocks))


def test_a_repeat_is_compact_and_the_first_card_stays_full():
    claim = Claim(title="t", status="partly", against=[_card("g.a"), _card("g.a")], net="n")
    section = _section(claim, _card("g.b"), _card("g.a"))
    cards.compact_repeats([section], "en")
    found = [*claim.against, *section.blocks[1:]]
    assert [c.compact for c in found] == [False, True, False, True]
    assert [len(c.actions) for c in found] == [2, 1, 2, 1]


def test_without_guidance_the_weak_point_stays_as_it_was(monkeypatch):
    def missing(*args):
        raise contract.MissingGuidance("x")

    monkeypatch.setattr(cards, "card", missing)
    claim = Claim(title="t", status="not_met", against=[_rule("r.1")], net="n")
    cards.attach([_section(claim)], "en")
    assert isinstance(claim.against[0], Rule)
    assert cards.make_card(["r.1"], "en").factor_id == cards.MISSING
    assert cards.computed(["c.x"], "en") == []


def test_supporting_points_and_practices_get_no_card(monkeypatch):
    asked: list = []
    monkeypatch.setattr(cards, "factor", lambda ids, *a, **kw: asked.append(ids))
    monkeypatch.setattr(cards.library, "record", lambda rule_id: {"polarity": "care"})
    cards.attach([_section(_rule("r.good", "good"), _rule("rm.x"), _rule("r.care"))], "en")
    assert asked == [["r.care"]]


def test_tempering_and_years_of_practice_follow_capacity():
    class Ctx:
        lang, as_of = "en", date(2026, 1, 1)
        cache = {"capacity": {
            "resilience": {"level": "medium", "indicators": []},
            "track": {"given": True, "level": "strong", "facts": {"years_in_field": 4}},
            "experience": [{"end": date(2030, 1, 1)}],
        }}  # fmt: skip

    label, notes = cards.tempered(Ctx, "care")
    assert label and len(notes) == 4  # three conditions and the offset sentence
    assert cards.tempered(Ctx, "good") == (None, [])
    assert "6" in cards.practice_note(Ctx, date(2028, 3, 1))[0]
    assert cards.practice_note(Ctx, date(2040, 1, 1)) == []


def test_a_given_track_record_builds_the_coming_periods():
    """Years of practice are printed under coming dashas and Saturn periods."""
    from backend.app.detailed import builder
    from backend.app.schemas import BirthData
    from backend.app.service import birth_input
    from engine import compute_chart

    birth = BirthData(birth_date=date(1991, 3, 14), birth_time=time(6, 40), time_accuracy="exact",
                      place_name="Testgaon", latitude=18.52, longitude=73.86)  # fmt: skip
    ctx = builder.Ctx(chart=compute_chart(birth_input(birth)), birth=birth, name="Sample", lang="en",
                      as_of=date(2026, 12, 26), settings={"track": {"years_in_field": 12}})  # fmt: skip
    for section_id in ("nature", "dashas", "saturn"):
        assert builder.build_section(section_id, ctx).blocks
