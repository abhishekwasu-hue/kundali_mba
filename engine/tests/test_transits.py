"""Transit snapshot and timeline against the Swiss Ephemeris reference (tests/golden/transits_swiss.json)."""

import json
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import pytest

from engine import BirthInput, compute_chart
from engine.constants import PLANETS
from engine.positions import aspected_signs, point
from engine.transits import compute_transits, natal_points

ORACLE = json.loads((Path(__file__).parents[2] / "tests/golden/transits_swiss.json").read_text())["rows"]
BIRTH = BirthInput(birth_date=date(1989, 3, 23), birth_time="07:45", latitude=18.5204, longitude=73.8567)


@cache
def case(day: str):
    chart = compute_chart(BIRTH)
    assert chart.time.utc_offset_minutes == 330  # the oracle's dates are Indian dates
    return chart, compute_transits(chart, date.fromisoformat(day))


def ist_date(jd: float) -> date:
    return date.fromordinal(int(jd + 330 / 1440 - 1721424.5))


@pytest.mark.parametrize("row", ORACLE, ids=lambda r: r["date"])
def test_snapshot_matches_the_reference(row):
    chart, transits = case(row["date"])
    assert [p.id for p in transits.planets] == PLANETS
    for p in transits.planets:
        expected = point(row["positions"][p.id])
        assert p.sign == expected["sign"] and abs(p.degree - expected["degree"]) <= 0.01, p.id
        assert (p.nakshatra, p.pada) == (expected["nakshatra"], expected["pada"]), p.id
        assert p.house_from_lagna == (p.sign - chart.lagna.sign) % 12 + 1
        assert p.house_from_moon == (p.sign - chart.moon_sign) % 12 + 1
        assert p.bav_bindus == (chart.bav[p.id][p.sign] if p.id in chart.bav else None)


@pytest.mark.parametrize("row", ORACLE, ids=lambda r: r["date"])
@pytest.mark.parametrize("kind", ["ingress", "retrograde", "direct"])
def test_ingress_and_station_dates_are_within_a_day(row, kind):
    _, transits = case(row["date"])
    start = date.fromisoformat(row["date"])
    last = start + timedelta(days=546)  # leave out events right at the end of the window
    ours = [e for e in transits.events if e.kind == kind and start < e.date < last]
    theirs = [e for e in row["events"] if e["kind"] == kind and start < ist_date(e["jd"]) < last]
    assert sorted((e.planet, e.sign) for e in ours) == sorted((e["planet"], e["sign"]) for e in theirs)
    for expected in theirs:
        nearest = min(
            (e for e in ours if e.planet == expected["planet"] and e.sign == expected["sign"]),
            key=lambda e: abs(e.date - ist_date(expected["jd"])),
        )
        assert abs((nearest.date - ist_date(expected["jd"])).days) <= 1, (expected, nearest)
        if kind != "ingress":
            assert abs(nearest.degree - expected["degree"]) <= 0.05


def test_crossings_hit_the_natal_degree_and_only_for_slow_planets():
    chart, transits = case("2026-12-22")
    natal = natal_points(chart)
    crossings = [e for e in transits.events if e.kind == "crossing"]
    assert crossings
    watched = {"lagna", "moon", "sun", *(d.lord for d in chart.running_dasha(transits.as_of))}
    for e in crossings:
        assert e.planet in ("mars", "jupiter", "saturn", "rahu", "ketu") and e.point in watched
        assert e.sign == int(natal[e.point] // 30) and abs(e.degree - natal[e.point] % 30) <= 0.01


def test_stays_follow_one_another_and_events_are_in_order():
    _, transits = case("2026-12-22")
    assert not [s for s in transits.stays if s.planet == "moon"]
    for planet in (p for p in PLANETS if p != "moon"):
        stays = [s for s in transits.stays if s.planet == planet]
        # the first and last stay carry their real boundaries, which lie at or past the range looked at
        assert stays[0].start <= date(2025, 12, 22) < stays[0].end
        assert stays[-1].start <= date(2028, 6, 22) < stays[-1].end
        assert all(a.end == b.start and a.sign != b.sign for a, b in zip(stays, stays[1:], strict=False))
    dates = [e.date for e in transits.events]
    assert dates == sorted(dates) and dates[0] >= transits.as_of


def test_natal_hits_are_conjunctions_or_full_aspects():
    chart, transits = case("2026-12-22")
    natal = natal_points(chart)
    for p in transits.planets:
        for hit in p.hits:
            natal_sign = int(natal[hit.point] // 30)
            if hit.kind == "conjunct":
                assert natal_sign == p.sign and hit.orb <= 5
            else:
                assert natal_sign in aspected_signs(p.id, p.sign)


def test_degree_hits_of_fast_planets_are_within_five_degrees():
    chart, transits = case("2026-12-22")
    natal = natal_points(chart)
    today = {p.id: p.sign * 30 + p.degree for p in transits.planets}
    assert transits.degree_hits
    for h in transits.degree_hits:
        assert h.planet in ("sun", "mars", "mercury", "venus") and 0 <= h.days <= 60
        assert h.place in ((1, 4, 7, 8) if h.planet == "mars" else (1, 7))
        if h.days == 0:
            gap = (today[h.planet] + (h.place - 1) * 30 - natal[h.point]) % 360
            assert min(gap, 360 - gap) <= 5.05
