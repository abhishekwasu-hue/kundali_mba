"""Change order 15 in the existing report and the question answers: cards beneath weak factors, tempering notes,
full-sentence notes under tables, and the free-text note redacted before any model sees it."""

from datetime import date

import pytest

from backend.app.part1 import build_part1
from backend.app.pdf import render_html
from backend.app.schemas import KundliRequest
from backend.app.service import compute, person_of
from backend.karma import library
from backend.narrator import karma_cards, llm
from backend.narrator.composer import RulesNarrator
from backend.narrator.validator import karma_texts, validate

AS_OF = date(2026, 12, 24)
LINES = {
    "term": "This is a plain stand-in sentence about the factor.",
    "daily": "For example, a plan may take longer than first thought.",
    "reduces": "This can slow the pace of the matters it touches.",
    "improves": "Practice and experience make this easier over the years.",
    "closing": "You can build this up with small steady steps.",
}


def _text(value: str) -> library.Text:
    return library.Text(mr=value, hi=value, en=value)


@pytest.fixture
def guidance(monkeypatch):
    """A library that covers every factor, so that placement is tested apart from its content."""

    def find(ids, folder=None):
        return library.Entry(
            id=f"g.{ids[-1]}", domain="work", applies_to={}, rationale="test",
            actions=[_text("Write the decision down before you act on it."), _text("Review it again after one week.")],
            **{k: _text(v) for k, v in LINES.items()},
        )  # fmt: skip

    monkeypatch.setattr(library, "find", find)


def _request(**karma) -> KundliRequest:
    return KundliRequest(
        name="Asha Rao", lang="en", consent_age=True, consent_storage=True, karma=karma,
        questions=[{"category": "career", "text": "What direction should my career take?"}],
        birth={"birth_date": "1942-09-01", "birth_time": "00:30", "place_name": "Pune", "latitude": 18.52,
               "longitude": 73.86},
    )  # fmt: skip


def _build(data: KundliRequest):
    chart, transits, report = compute(data.birth, AS_OF)
    person = person_of(data)
    part1 = build_part1(chart, transits, report, data.lang, person=person)
    analysis = RulesNarrator().narrate(chart, report, person, data.lang)
    return chart, transits, report, person, part1, analysis


def _all_cards(part1, analysis):
    blocks = part1["partb"]["blocks"]
    lists = [part1["planet_cards"], part1["saturn_cards"], *(r["cards"] for r in part1["house_scores"]),
             *(r["cards"] for r in part1["yogas"]), *(b.get("cards", []) for b in blocks),
             *(g.get("cards", []) for b in blocks for g in b["groups"]),
             *(p.cards for s in analysis.sections for p in s.paragraphs)]  # fmt: skip
    return [c for cards in lists for c in cards]


def test_weak_factors_carry_cards(guidance):
    data = _request()
    chart, transits, report, person, part1, analysis = _build(data)
    assert not validate(analysis, "en", chart, transits, report, person)
    weak = [r for r in part1["house_scores"] if r["sav"] < 25]
    assert weak and all(r["cards"] for r in weak)
    assert part1["planet_cards"]
    cards = _all_cards(part1, analysis)
    # KUNDLI_RULES 14: a layer said earlier in the report is left out and named in `said`
    assert all(len(c["actions"]) <= 4 and (c["compact"] or len(c["actions"]) >= 2 or "actions" in c["said"])
               for c in cards)  # fmt: skip
    assert any(p.cards for s in analysis.sections for p in s.paragraphs)
    assert all(len(t.split()) >= 6 for c in cards for t in karma_texts([c]))
    html = render_html({"name": data.name, "birth": data.birth.model_dump(mode="json"), "part1": part1,
                        "sections": analysis.model_dump()["sections"]}, "en")  # fmt: skip
    assert html.count('class="factor"') == len(cards)


def test_without_guidance_the_report_is_still_written(monkeypatch):
    monkeypatch.setattr(library, "find", lambda ids, folder=None: None)
    *_, part1, analysis = _build(_request())
    # only the chapter's own temperament cards (content/rules_personality/themes.yaml) need no guidance entry
    assert not [c for c in _all_cards(part1, analysis) if not c["factor_id"].startswith("pers.theme.")]
    assert karma_cards.MISSING


def test_strong_track_record_tempers_without_removing(guidance):
    plain = _build(_request())[4]
    strong = _build(_request(track={"years_in_field": 20, "past_results": "good",
                                    "systems": ["savings", "mentor", "risk_limit"],
                                    "hard_times": "recovered_stronger"}))[4]  # fmt: skip

    def groups(part1):
        return [g for b in part1["partb"]["blocks"] if b["id"] in ("antardasha", "pratyantar") for g in b["groups"]]

    assert [g["lines"] for g in groups(plain)] == [g["lines"] for g in groups(strong)]  # nothing is deleted
    notes = [n for g in groups(strong) for n in g["notes"]]
    assert any(n.startswith("Challenging: a period to consolidate") for n in notes)
    assert any("years of practice" in n for n in notes)
    assert not any(n for g in groups(plain) for n in g["notes"])


def test_hard_times_note_is_never_sent_to_the_model():
    data = _request(track={"hard_times_note": "Asha Rao of Pune, born 1 September 1942, call 9876543210, a hard loss"})
    chart, transits, report = compute(data.birth, AS_OF)
    person = person_of(data)
    person.private_name, person.private_places = data.name, ("Pune",)
    sent = str(llm.payload(chart, transits, report, person)["person"]["track"])
    for private in ("Asha", "Rao", "Pune", "September", "1942", "9876543210", "hard loss"):
        assert private not in sent
