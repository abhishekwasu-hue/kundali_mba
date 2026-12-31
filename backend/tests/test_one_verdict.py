"""One period, one verdict: the plan, the antardasha and career tables, the income timeline, the phala, the windows and
the trade reading of a report never say opposite things about the same dates and topic (docs/KUNDLI_RULES.md)."""

import random
from datetime import date
from functools import cache

import pytest

from backend.app import service
from backend.app.detailed import builder as detailed
from backend.app.schemas import BirthData
from backend.findings.windows import plan_tones, settled
from backend.i18n import fmt_date
from backend.narrator.career_section import Reader
from backend.narrator.depth_section import agreed
from engine import compute_chart
from engine.career import compute_career
from engine.complete import compute_complete
from engine.depth import compute_depth
from engine.transits import compute_transits

TODAY = date(2026, 12, 31)
PLACES = [("Pune", 18.52, 73.86), ("Nagpur", 21.15, 79.09), ("Lucknow", 26.85, 80.95), ("Chennai", 13.08, 80.27),
          ("Guwahati", 26.14, 91.74)]  # fmt: skip
OPPOSITE = {("favourable", "prepare"), ("care", "support"), ("opportunity", "prepare")}


def births() -> list[BirthData]:
    """Fictional births; two of them (the audit's) showed the defect, the rest are drawn with a fixed seed."""
    draw = random.Random(20261231)
    known = [("1986-11-05", "11:10", *PLACES[0]), ("2004-08-19", "03:42", "Nashik", 19.99, 73.79)]
    made = [(f"{draw.randint(1950, 2006)}-{draw.randint(1, 12):02d}-{draw.randint(1, 28):02d}",
             f"{draw.randint(0, 23):02d}:{draw.randint(0, 59):02d}", *draw.choice(PLACES))
            for _ in range(20)]  # fmt: skip
    return [BirthData(birth_date=d, birth_time=t, place_name=p, latitude=a, longitude=b, time_accuracy="exact")
            for d, t, p, a, b in known + made]


BIRTHS = births()


@cache
def chart_and_tones(n: int):
    chart = compute_chart(service.birth_input(BIRTHS[n]))
    return chart, tuple(plan_tones(chart, compute_transits(chart, TODAY), TODAY))


def clashes(tones, start, end, verdict) -> list:
    """The parts of the plan that say the opposite of `verdict` for these dates."""
    return [(t.start, t.end, t.tone, verdict) for t in tones
            if t.start < end and t.end > start and (verdict, t.tone) in OPPOSITE]


@pytest.mark.parametrize("n", range(len(BIRTHS)))
def test_no_table_says_the_opposite_of_another_for_the_same_dates(n):
    chart, tones = chart_and_tones(n)
    settle = settled(chart, tones)
    wrong = []
    career = compute_career(chart, TODAY, settle=settle)
    rows = [*career["dasha"], *career["phases"]["preparation"]["periods"], *career["phases"]["results"]["periods"],
            *(a for w in career["windows"] for a in w["antardashas"])]  # fmt: skip
    wrong += [("career", *c) for r in rows for c in clashes(tones, r["start"], r["end"], r["verdict"])]

    found = compute_complete(chart, TODAY, settle=settle)
    phala = found["dasha_phala"]["rows"]
    wrong += [("phala", *c) for r in phala for c in clashes(tones, r["start"], r["end"], r["verdict"])]
    income = found["chapters"]["income"]["data"]["timeline"]
    wrong += [("income", *c) for r in income for c in clashes(tones, r["start"], r["end"], r["tone"])]

    # a period read with care in one table of the complete patrika is no opportunity in another
    work = found["career_engine"]["dasha"]
    care = [(r["start"], r["end"]) for r in [*phala, *work] if r["verdict"] == "care"]
    for r in found["timeline"]:
        if r["source"] == "dasha_transit" and r["mark"] == "opportunity":
            wrong += [("window", r["subject"], a, b) for a, b in care if a < r["end"] and b > r["start"]]
    kinds = {}
    for r in [*phala, *work]:
        kinds.setdefault((r["md"], r["ad"], r["end"]), set()).add(r["verdict"])
    wrong += [("two readings", k) for k, v in kinds.items() if {"favourable", "care"} <= v]
    assert not wrong


@pytest.mark.parametrize("n", range(len(BIRTHS)))
def test_trade_has_one_verdict_in_every_ranking(n):
    chart, tones = chart_and_tones(n)
    found = compute_complete(chart, TODAY, settle=settled(chart, tones))["chapters"]
    said = {(found["income"]["verdicts"]["trading"]["level"], "top"),
            (found["income"]["data"]["trading"]["verdict"]["level"], "chapter")}  # fmt: skip
    said |= {(s["level"], "streams") for s in found["income"]["data"]["streams"] if s["stream"] == "trading"}
    said |= {(a["level"], "assets") for a in found["wealth"]["data"]["assets"] if a["asset"] == "market_as_trade"}
    assert len({level for level, _ in said}) == 1, said


@pytest.mark.parametrize("n", range(4))
def test_the_detailed_periods_do_not_oppose_the_plan(n):
    chart, tones = chart_and_tones(n)
    ctx = detailed.Ctx(chart=chart, birth=BIRTHS[n], name="Sample", lang="en", as_of=TODAY)
    section = detailed.build(ctx, only=("dashas",)).sections[0]
    claims = {b.title: b for b in section.blocks if b.type == "claim"}
    seen = 0
    for md in chart.timeline:
        for ad in md.children:
            tone = {t.tone for t in tones if t.start == ad.start and t.end == ad.end}
            named = [c for title, c in claims.items() if fmt_date(ad.end, "en") in title and
                     title.startswith(f"{md.lord.title()} - {ad.lord.title()} ")]  # fmt: skip
            if len(tone) != 1 or len(named) != 1:
                continue
            seen += 1
            assert (named[0].status, *tone) not in {("met", "prepare"), ("not_met", "support")}, named[0].title
    assert seen


@pytest.mark.parametrize("n,lords", [(0, ("moon", "ketu")), (1, ("rahu", "jupiter"))])
def test_the_audited_periods_read_alike_in_the_standard_report(n, lords):
    chart, tones = chart_and_tones(n)
    reader = Reader(chart, TODAY, "en", "seed", tones=tones)
    rows = compute_depth(chart, TODAY)["antardashas"]
    said = {r["verdict"] for r in reader.r["dasha"] if (r["md"], r["ad"]) == lords}
    said |= {agreed(chart, r, tones)["verdict"] for r in rows if (r["md"], r["ad"]) == lords}
    assert said and not {"favourable", "care"} <= said
    results = [p for p in reader.r["phases"]["results"]["periods"] if p["verdict"] != "favourable"]
    table = reader.phase_table()
    slow = reader.say("value", "results_slow")
    assert sum(row[0] == slow for row in table["rows"]) == min(len(results), sum(
        p["verdict"] != "favourable" for p in reader.r["phases"]["results"]["periods"][:3]))
