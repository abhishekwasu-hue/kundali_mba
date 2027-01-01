"""Change order 18: the window engine, the chapter generators, past-event validation and birth-time sensitivity.
Every birth here is fictional."""

from datetime import date, time, timedelta
from functools import cache

import pytest
from pydantic import ValidationError

from engine.chart import compute_chart
from engine.complete import ChapterContext, CompleteInputs, compute_complete
from engine.complete.compare import compare
from engine.complete.config import load
from engine.complete.sensitivity import varga_sensitivity
from engine.complete.timeline import ORDER
from engine.complete.validation import check_events
from engine.complete.windows import double_transit_spans, for_purpose, windows
from engine.models import BirthInput
from engine.vargas import varga_sign
from tests.regression_set import cases

AS_OF = date(2026, 12, 27)
EVENTS = [{"kind": "first_job", "year": 2007, "month": 7}, {"kind": "marriage", "year": 2012, "month": 2}]
BIRTHS = {"a": (date(1985, 3, 14), time(7, 40)), "b": (date(1992, 11, 2), time(21, 5)),
          "c": (date(1998, 6, 30), time(4, 0))}  # fmt: skip
CHAPTER_KEYS = {"id", "provisional", "verdicts", "reasons", "windows", "actions", "factors", "data", "notes"}
LEVELS = {"strong", "good", "moderate", "weak"}


@cache
def chart(name="a", accuracy="exact"):
    day, clock = BIRTHS[name]
    return compute_chart(BirthInput(birth_date=day, birth_time=clock, latitude=18.52, longitude=73.86,
                                    utc_offset_minutes=330, time_accuracy=accuracy))  # fmt: skip


@cache
def result(name="a", accuracy="exact"):
    return compute_complete(chart(name, accuracy), AS_OF, CompleteInputs(events=EVENTS), "female")


def test_page_budget_is_within_the_limits():
    cfg = load()
    assert cfg["pages"] == {"max": 105}  # no minimum: the owner asked for a shorter report
    fixed = sum(s["pages"] for s in cfg["sections"])
    optional = sum(s["pages"] for s in cfg["sections"] if s.get("optional"))
    assert optional < fixed <= cfg["pages"]["max"]
    ids = [s["id"] for s in cfg["sections"]]
    assert len(ids) == len(set(ids)) == 29 and ids[0] == "cover" and ids[-1] == "glossary"


def test_inputs_are_optional_and_limited():
    assert CompleteInputs().events == []
    with pytest.raises(ValidationError):
        CompleteInputs(events=EVENTS * 3)
    with pytest.raises(ValidationError):
        CompleteInputs(questions=["q"] * 6)


@pytest.mark.parametrize("name", BIRTHS)
def test_window_engine(name):
    cx = ChapterContext(chart(name), AS_OF)
    houses, transit = [10, 11, 6, 2], [10]
    spans = double_transit_spans(cx, transit, cx.as_of, cx.horizon)
    found = windows(cx, houses, transit, limit=100)
    assert found == sorted(found, key=lambda w: w["start"])
    for w in found:
        assert cx.as_of <= w["start"] < w["end"] <= cx.horizon and w["mark"] == "opportunity"
        assert cx.signifies(w["ad"]) & set(houses) and all(cx.signifies(p) & set(houses) for p in w["pd"])
        assert any(a < w["end"] and b > w["start"] for a, b in spans)
        running = cx.chart.running_dasha(w["start"])
        assert (running[0].lord, running[1].lord) == (w["md"], w["ad"])
        assert running[2].lord in w["pd"]
    assert len(windows(cx, houses, transit)) <= cx.cfg["windows"]["max_per_purpose"]
    # without the transit a window needs only the period lords, so there is at least as much time
    loose = windows(cx, houses, transit, factors=("ad", "pd"), limit=1000)
    days = lambda rows: sum((w["end"] - w["start"]).days for w in rows)  # noqa: E731
    assert days(loose) >= days(windows(cx, houses, transit, factors=("ad", "pd", "double_transit"), limit=1000))


def test_window_edges_match_the_periods_to_within_a_pratyantar():
    cx = ChapterContext(chart(), AS_OF)
    edges = {d for m, a in cx.depth.antardashas_between(cx.as_of, cx.horizon) for p in a.children
             for d in (p.start, p.end)} | {cx.as_of, cx.horizon}  # fmt: skip
    edges |= {d for span in double_transit_spans(cx, [10], cx.as_of, cx.horizon) for d in span}
    for w in for_purpose(cx, "promotion"):
        assert w["start"] in edges and w["end"] in edges and w["purpose"] == "promotion"


@pytest.mark.parametrize("name", BIRTHS)
def test_chapters(name):
    out = result(name)
    assert set(out["chapters"]) == {"career", "income", "family", "wealth"}
    for cid, c in out["chapters"].items():
        assert set(c) == CHAPTER_KEYS and c["id"] == cid and not c["provisional"]
        assert c["reasons"] and c["actions"] and c["verdicts"]
        assert {v["level"] for v in c["verdicts"].values()} <= LEVELS
        assert all(r["condition_ids"] and r["polarity"] in ("supporting", "weakening", "neutral") for r in c["reasons"])
        ids = [f["condition_id"] for f in c["factors"]]
        assert len(ids) == len(set(ids))
        for w in (w for rows in c["windows"].values() for w in rows):
            assert out["as_of"] <= w["start"] < w["end"] and w["mark"] in ORDER
    career = out["chapters"]["career"]["data"]
    assert [f["id"] for f in career["foreign"]["factors"]] == list(load()["foreign"]["points"])
    assert career["foreign"]["score"] == sum(f["points"] for f in career["foreign"]["factors"])
    assert career["money"]["lean"] in ("abroad", "homeland", "balanced")
    assert career["stay"]["tendency"] in ("short", "medium", "long")
    family = out["chapters"]["family"]
    assert "spouse_judged_from_native_chart" in family["notes"]
    assert "not_financial_advice" in out["chapters"]["wealth"]["notes"]


def test_nothing_outside_the_home_is_computed():
    # C3.3 and C6.3: no chapter or table carries it
    for name in BIRTHS:
        text = str(result(name)).lower()
        assert not any(w in text for w in ("extramarital", "affair", "outside_home", "upapatya"))


def test_streams_are_ranked_and_family_business_needs_one():
    income = result()["chapters"]["income"]["data"]
    scores = [s["score"] for s in income["streams"]]
    assert scores == sorted(scores, reverse=True) and [s["rank"] for s in income["streams"]] == list(
        range(1, len(scores) + 1))  # fmt: skip
    assert "family_business" not in {s["stream"] for s in income["streams"]}
    owned = compute_complete(chart(), AS_OF, CompleteInputs(family_business={"kind": "shop", "wish": "expand"}))
    assert "family_business" in {s["stream"] for s in owned["chapters"]["income"]["data"]["streams"]}
    assert income["trading"]["read_as"] == "trade" and income["trading"]["current_phase"] == "learning"
    assert income["business"]["partnership_terms"] == ["skills_and_roles_in_writing", "no_pooled_money"]
    last = max(p["end"] for p in income["timeline"])
    assert last >= AS_OF + timedelta(days=int(14.5 * 365))


def test_married_person_gets_no_marriage_window():
    out = compute_complete(chart(), AS_OF, CompleteInputs(marital_status="married"))
    assert out["chapters"]["family"]["windows"]["marriage"] == []


def test_unknown_time_gives_no_windows():
    out = result("a", "unknown")
    assert out["provisional"] and out["sensitivity"]["applicable"] is False
    assert out["validation"]["confidence"] == "not_checked"
    for c in out["chapters"].values():
        assert c["provisional"]
        assert all(not rows for name, rows in c["windows"].items() if name != "consolidation")


def test_past_events_set_the_factors():
    cx = ChapterContext(chart(), AS_OF, CompleteInputs(events=EVENTS))
    found = check_events(cx)
    assert [e["kind"] for e in found["events"]] == ["first_job", "marriage"] and found["confidence"] == "checked"
    for e in found["events"]:
        running = [p.lord for p in cx.chart.running_dasha(date(e["year"], e["month"], 15))]
        assert [e["md"], e["ad"], e["pd"]] == running
    default = load()["windows"]["factors"]
    assert cx.factors == tuple(f for f in default if f in found["fired"])
    assert set(found["applied"]) == set(cx.factors)


def test_no_events_and_future_events():
    cx = ChapterContext(chart(), AS_OF)
    assert check_events(cx)["confidence"] == "not_checked"
    assert list(cx.factors) == load()["windows"]["factors"]
    ahead = CompleteInputs(events=[{"kind": "marriage", "year": 2040, "month": 1}])
    found = check_events(ChapterContext(chart(), AS_OF, ahead))
    assert found["events"] == [] and len(found["skipped"]) == 1


def test_varga_sensitivity():
    cx = ChapterContext(chart(), AS_OF)
    found = varga_sensitivity(cx)
    assert set(found["vargas"]) == {"D9", "D10", "D7", "D24", "D60"}
    from engine.ephemeris import get_ephemeris

    birth = cx.chart.birth

    def lagna(minutes, d):
        jd = cx.chart.time.jd_ut + minutes / 1440
        return varga_sign(get_ephemeris().angles(jd, birth.latitude, birth.longitude, cx.chart.settings.ayanamsa)[0], d)

    for name, row in found["vargas"].items():
        d = int(name[1:])
        assert row["low_weight"] == (row["minutes"] <= found["limit"])
        assert lagna(row["after"], d) != lagna(0, d) and lagna(row["after"] - 0.25, d) == lagna(0, d)
    assert found["vargas"]["D60"]["minutes"] <= 2.25 and "D60" in found["low"]


def test_compare_names_the_reason():
    base = chart()
    moon = base.planets["moon"].nakshatra
    given = {"lagna_sign": base.lagna.sign, "lagna_degree": base.lagna.degree, "moon_nakshatra": moon}
    rows = compare(ChapterContext(base, AS_OF, CompleteInputs(compare=given)))
    assert [r["match"] for r in rows] == [True, True]
    other = compute_chart(base.birth, base.settings.model_copy(update={"ayanamsa": "raman"}))
    given = {"lagna_sign": other.lagna.sign, "lagna_degree": other.lagna.degree}
    (row,) = compare(ChapterContext(base, AS_OF, CompleteInputs(compare=given)))
    assert not row["match"] and row["reason"] == "ayanamsa:raman"
    short = compute_chart(base.birth, base.settings.model_copy(update={"dasha_year_days": 360.0}))
    lord = short.dashas[0].lord
    days = (short.dashas[0].end - base.birth.birth_date).days
    given = {"balance_lord": lord, "balance_years": int(days // 365.25),
             "balance_months": min(11, int(days % 365.25 // 30)), "balance_days": int(days % 365.25 % 30)}  # fmt: skip
    (row,) = compare(ChapterContext(base, AS_OF, CompleteInputs(compare=given)))
    assert row["match"] or row["reason"] == "year_length:360.0"


def test_timeline():
    out = result()
    rows = out["timeline"]
    # the cap leaves out dasha phala rows only; a dated window of a chapter is never dropped (PROMPT 18 review)
    spare = [r for r in rows if r["chapter"] == "dasha" and r["mark"] == "opportunity"]
    assert rows and (len(rows) <= load()["timeline_max_rows"] or not spare)
    assert [r["start"] for r in rows] == sorted(r["start"] for r in rows)
    assert {r["mark"] for r in rows} <= set(ORDER)
    assert {r["source"] for r in rows} <= {"dasha_transit", "dasha", "transit"}


@pytest.mark.parametrize("case", cases(20), ids=lambda c: c["id"])
def test_properties(case):
    made = compute_chart(BirthInput(**case["birth"]))
    out = compute_complete(made, case["as_of"])
    assert out["provisional"] == made.time_dependent
    for c in out["chapters"].values():
        assert set(c) == CHAPTER_KEYS
        for rows in c["windows"].values():
            assert all(case["as_of"] <= w["start"] < w["end"] for w in rows)


def test_the_windows_take_the_houses_and_karakas_the_texts_name():
    """RESEARCH_ANSWERS_BOOKS.md B1001, B1002: what a future window counts, the check of a past event counts too."""
    cfg = load()
    plans, past = cfg["purposes"], cfg["events"]
    assert plans["marriage"]["planets"] == ["venus"] and plans["children"]["planets"] == ["jupiter"]
    assert plans["settle_abroad"]["houses"] == [12, 9, 10] and plans["settle_abroad"]["transit"] == [12]
    for plan, event in (("marriage", "marriage"), ("children", "child_birth"), ("go_abroad", "move_abroad"),
                        ("property_purchase", "property")):  # fmt: skip
        assert {k: plans[plan][k] for k in ("houses", "transit", "planets")} == {
            k: past[event][k] for k in ("houses", "transit", "planets")}  # fmt: skip


@pytest.mark.parametrize("name", BIRTHS)
def test_no_return_before_the_first_going_and_the_stay_is_one_run(name):
    """B1006."""
    career = result(name)["chapters"]["career"]
    going, back = career["windows"]["go_abroad"], career["windows"]["return_home"]
    assert not going or all(w["start"] >= going[0]["end"] for w in back)
    cx = ChapterContext(chart(name), AS_OF, CompleteInputs(events=EVENTS))
    start = going[0]["start"] if going else AS_OF
    total = sum((min(a.end, cx.horizon) - max(a.start, start)).days for _, a in
                cx.depth.antardashas_between(start, cx.horizon) if cx.signifies(a.lord) & {9, 12})  # fmt: skip
    assert career["data"]["stay"]["years_of_abroad_periods"] <= round(total / 365.25, 1)
    assert career["data"]["stay"]["told"] == (career["data"]["foreign"]["level"] != "weak")
