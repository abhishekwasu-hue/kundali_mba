"""The personality chapter (change order 15, K3A). Independent of the guidance library: cards are stubbed."""

from datetime import date, time, timedelta

import pytest

from backend.karma.chapter import SECTION_IDS, chapter
from backend.karma.contract import FactorCard
from engine.chart import compute_chart
from engine.models import BirthInput

AS_OF = date(2026, 6, 1)
LANGS = ("mr", "hi", "en")
TRACK = {"years_in_field": 6, "past_results": "good", "systems": ["savings", "risk_limit", "fixed_routine"],
         "hard_times": "recovered"}  # fmt: skip
CARD_TEXT = ("what", "why", "daily", "reduces", "improves", "closing")


def stub_card(rule_ids, lang, facts):
    line = "one two three four five six seven"
    why = facts.get("why") or line
    compact = bool(facts.get("compact"))
    return FactorCard(factor_id="stub." + rule_ids[0].split(".")[1], rule_ids=rule_ids, what=line, why=why,
                      source="", daily=line, reduces=line, actions=[line] if compact else [line, line],
                      improves=line, closing=line, compact=compact)  # fmt: skip


def chart(day, accuracy="exact", hour=7):
    return compute_chart(BirthInput(birth_date=day, birth_time=time(hour, 40),
                                    latitude=18.52, longitude=73.86, utc_offset_minutes=330,
                                    time_accuracy=accuracy))  # fmt: skip


CHARTS = [chart(date(1950, 1, 1) + timedelta(days=997 * k), hour=(5 * k) % 24) for k in range(24)]
CHARTS.append(chart(date(1990, 5, 5), "unknown"))


def blocks(out):
    return [b for s in out["sections"] for b in s["blocks"]]


def texts(out):
    for b in blocks(out):
        if b["type"] == "paragraph":
            yield b["text"]
        else:
            yield from (b[k] for k in CARD_TEXT if not (b["compact"] and k == "closing"))
            yield from b["actions"]


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("track", [None, TRACK])
def test_sections_and_full_sentences(lang, track):
    for c in CHARTS:
        out = chapter(c, lang, AS_OF, track, make_card=stub_card)
        assert [s["id"] for s in out["sections"]] == list(SECTION_IDS)
        assert all(s["blocks"] and s["heading"] for s in out["sections"])
        short = [t for t in texts(out) if len(t.split()) < 6]
        assert not short
        assert not [t for t in texts(out) if "{" in t or "}" in t]


def test_weaknesses_carry_a_card_beneath():
    for c in CHARTS:
        for s in chapter(c, "en", AS_OF, make_card=stub_card)["sections"]:
            if s["id"] == "manage":
                continue
            carded = {i for b in s["blocks"] if b["type"] == "factor" for i in b["rule_ids"]}
            for b in s["blocks"]:
                if b["type"] == "paragraph":
                    assert {
                        f for f in b["factors"] if f.endswith((".combust", ".war.lost", ".strength.mild"))
                    } <= carded


def test_two_factor_rule():
    for c in CHARTS:
        for b in blocks(chapter(c, "en", AS_OF, make_card=stub_card)):
            synthesis = b["type"] == "paragraph" and b["id"].startswith("synthesis.")
            if synthesis and len(b["factors"]) < 2:
                assert b["tendency"] and "only as a tendency" in b["text"]
        out = chapter(c, "en", AS_OF, make_card=stub_card)
        synth = next(s for s in out["sections"] if s["id"] == "synthesis")["blocks"]
        assert len([b for b in synth if b["type"] == "paragraph"]) == 7


def test_unknown_birth_time_claims_no_houses():
    out = chapter(CHARTS[-1], "en", AS_OF, make_card=stub_card)
    assert out["provisional"]
    by_id = {s["id"]: s["blocks"] for s in out["sections"]}
    for key in ("lagna", "nakshatra", "lagna_planets", "arudha"):
        assert [b["id"] for b in by_id[key]] == [f"{key}.no_time"]
    ids = [i for b in blocks(out) for i in b.get("factors", b.get("rule_ids", []))]
    assert not [i for i in ids if i.startswith(("c.house.", "c.lagna.")) or ".house." in i]


def test_track_record_and_maturity():
    given = chapter(CHARTS[0], "en", AS_OF, TRACK, make_card=stub_card)
    none = chapter(CHARTS[0], "en", AS_OF, make_card=stub_card)
    said = " ".join(texts(given))
    assert "6 years of experience" in said and "Traditional practice" in said
    assert "nothing has been assumed" in " ".join(texts(none))


def test_stated_system_answers_a_classical_trait():
    hits = 0
    for c in CHARTS:
        out = chapter(c, "en", AS_OF, TRACK, make_card=stub_card)
        hits += any("your own record counts for more" in t for t in texts(out))
    assert hits
