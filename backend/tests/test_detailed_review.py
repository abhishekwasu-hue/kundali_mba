"""PROMPT 14 review: what a paying reader must never be told. Made-up births only."""

from datetime import date
from functools import cache

import pytest

from backend.app.detailed import builder, rules, validator
from backend.app.detailed.contract import dump
from backend.app.detailed.sections import houses, lalkitab, yogas
from engine.chart import compute_chart
from engine.models import BirthInput


@cache
def chart(day="1990-08-15", clock="10:30", accuracy="exact"):
    return compute_chart(
        BirthInput(birth_date=day, birth_time=clock, latitude=18.52, longitude=73.86, time_accuracy=accuracy)
    )


def ctx(c, lang="en"):
    return builder.Ctx(c, c.birth, "Sample", lang, date(2026, 12, 26))


def section(section_id, c, lang="en"):
    return dump(builder.build(ctx(c, lang), only=(section_id,)))["sections"][0]


def test_a_birth_condition_is_not_judged_without_a_birth_time():
    for day in ("1999-08-11", "1999-08-20", "1990-08-15"):  # the first is an eclipse day
        assert yogas.birth_conditions(chart(day, "12:00", "unknown")) == ([], [])
    text = str(section("yogas", chart("1999-08-11", "12:00", "unknown")))
    assert "not judged" in text and "rm.birth" not in text


def test_jyeshtha_needs_the_gandanta_of_the_moon(monkeypatch):
    c = next(
        chart(f"1990-{m:02d}-{d:02d}")
        for m in range(1, 13)
        for d in range(1, 28)
        if int(chart(f"1990-{m:02d}-{d:02d}").planets["moon"].longitude // (360 / 27)) == 17
    )
    found = {"flags": [{"id": "lagna_gandanta", "present": True}]}
    monkeypatch.setattr(yogas, "birth_flags", lambda _: found)
    assert yogas.birth_conditions(c)[0] == ["gandanta"]
    found["flags"].append({"id": "nakshatra_gandanta", "present": True})
    assert yogas.birth_conditions(c)[0] == ["gandanta", "jyeshtha"]


def test_manglik_names_the_rule_that_cancels_it():
    tables = [b for b in section("yogas", chart())["blocks"] if b["type"] == "table"][1:]
    assert len(tables) == 2
    for table in tables:
        assert table["head"][-1] == "Cancelled because"
        assert all((row[2] == "cancelled") == (row[3] != "-") for row in table["rows"])


def test_a_formed_yoga_that_asks_for_care_is_not_shown_as_a_strength(monkeypatch):
    found = [y for y in yogas.rated_yogas(chart())]
    fake = found[0].model_copy(update={"id": "kemadruma", "status": "present", "strength": "strong"})
    monkeypatch.setattr(yogas, "rated_yogas", lambda _: [fake])
    blocks = section("yogas", chart())["blocks"]
    row = next(r for r in blocks[0]["rows"] if r[0] == "Kemadruma yoga")
    assert row[1]["tone"] == "mid"
    assert next(b for b in blocks if b["type"] == "claim")["status"] == "not_met"  # shown as "Needs care"


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_the_badge_of_a_claim_never_says_that_a_cited_result_does_not_apply(lang):
    from backend import i18n

    assert i18n.t("dpNotMet", lang) not in ("Not met", "लागू नाही", "लागू नहीं")


def test_house_pages_show_bhava_bala():
    rows = [r for b in section("houses", chart())["blocks"] if b["type"] == "kv" for r in b["rows"]]
    assert sum(k == "Bhava bala" for k, _ in rows) == 12
    unknown = section("houses", chart(accuracy="unknown"))
    assert not any(k == "Bhava bala" for b in unknown["blocks"] if b["type"] == "kv" for k, _ in b["rows"])


def test_house_conditions_say_what_their_text_says():
    when = lambda rule_id: rules.by_id(rule_id)["when"]  # noqa: E731
    assert when("hr.01.g")["benefic_in"] is False  # "only malefic influence"
    assert when("hr.09.b")["lord_strong"] and when("hr.09.b")["lord1_strong"]
    assert when("hr.12.d") == {"house": 12, "lord_in": [6, 8]}
    assert when("md.rahu.1")["md_benefic"]
    assert "lord1_strong" in houses.house_facts(chart(), 9)


def test_private_lal_kitab_records_pass_the_check(tmp_path, monkeypatch):
    record = (
        "- {id: lk.test.1, status: ready, edition: '1952', page: 1, condition: {planet: sun, house: 1},"
        " result: {en: A made-up test line.}}\n"
    )
    (tmp_path / "rules.yaml").write_text(record, encoding="utf-8")
    monkeypatch.setenv(lalkitab.ENV, str(tmp_path))
    assert validator.resolver()("lk.test.1")


def test_an_absent_yoga_is_not_painted_as_a_weakness():
    rows = section("yogas", chart())["blocks"][0]["rows"]
    assert all(isinstance(r[1], str) for r in rows if r[1] == "Not formed" or r[2] == "-")
    assert any(r[1] == "Not formed" for r in rows)
