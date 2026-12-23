"""The focus-planet ranking, on a chart with made-up transit fixtures."""

import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from backend.findings.scoring import config, lord_of
from backend.findings.transits import PlanetScore, _comparable, focus_planets, score_planets
from engine import BirthInput, compute_chart
from engine.models import DegreeHit, SignStay, TransitPlanet, Transits
from engine.transits import DEGREE_HIT_DAYS, compute_transits

TODAY = date(2026, 12, 22)
CHART = compute_chart(BirthInput(birth_date=date(1989, 3, 23), birth_time="07:45", latitude=18.52, longitude=73.86))


def fixture(signs: dict[str, int], bindus: dict[str, int] | None = None, stays=None) -> Transits:
    """Every planet stands still in one sign, unless stays are given."""
    start, end = TODAY - timedelta(days=365), TODAY + timedelta(days=548)
    planets = [
        TransitPlanet(id=p, sign=s, degree=10, retrograde=False, house_from_lagna=1, house_from_moon=1,
                      bav_bindus=(bindus or {}).get(p))
        for p, s in signs.items()
    ]  # fmt: skip
    stays = stays or [SignStay(planet=p, sign=s, start=start, end=end) for p, s in signs.items() if p != "moon"]
    return Transits(as_of=TODAY, planets=planets, saturn_periods=[], saturn_signs=[], jupiter_signs=[],
                    double_transits=[], stays=stays)  # fmt: skip


SIGNS = dict.fromkeys(CHART.planets, 5)


def reasons(scores: list[PlanetScore], planet: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for r in next(s for s in scores if s.planet == planet).reasons:
        out[r.code] = out.get(r.code, 0) + r.points
    return out


def test_each_component_has_its_default_weight():
    maha, antar = (d.lord for d in CHART.running_dasha(TODAY)[:2])
    scores = score_planets(CHART, fixture(SIGNS))
    assert reasons(scores, maha)["dasha"] >= 3
    assert reasons(scores, antar)["dasha"] >= 3
    for planet in {p for y in CHART.yogas if y.status == "present" for p in y.planets} - {"moon"}:
        assert reasons(scores, planet)["natal_yoga"] == 1
    assert reasons(scores, lord_of(CHART, 1))["lagna_lord"] == 1
    for planet in ("jupiter", "saturn", "rahu", "ketu"):
        assert reasons(scores, planet)["slow_planet"] == 2
    assert all("slow_planet" not in reasons(scores, p) for p in ("sun", "mars", "mercury", "venus"))
    assert "moon" not in [s.planet for s in scores]
    assert [s.score for s in scores] == sorted((s.score for s in scores), reverse=True)
    assert all(s.score == sum(r.points for r in s.reasons) for s in scores)


def test_fast_planets_count_only_degree_hits_inside_their_window():
    def hit(planet, point, days):
        return DegreeHit(planet=planet, point=point, place=1, days=days)

    hits = [hit("sun", "moon", 31), hit("mars", "moon", 60), hit("mars", "sun", 0), hit("mars", "lagna", 5),
            hit("venus", "moon", 30)]  # fmt: skip
    scores = score_planets(CHART, fixture(SIGNS).model_copy(update={"degree_hits": hits}))
    assert "natal_hit" not in reasons(scores, "sun")  # a day too late
    assert reasons(scores, "venus")["natal_hit"] == 1
    assert reasons(scores, "mars")["natal_hit"] == 2  # three points, capped at 2
    assert "natal_hit" not in reasons(scores, "mercury")  # the same sign is not enough


def test_slow_planets_count_whole_sign_hits_up_to_four_points():
    scores = score_planets(CHART, fixture(SIGNS | {"saturn": CHART.moon_sign}))
    assert reasons(scores, "saturn")["natal_hit"] in (2, 4)
    assert all(r.points <= 4 for s in scores for r in s.reasons if r.code == "natal_hit")


def test_bindus_of_a_fast_planet_are_read_in_the_current_sign():
    for planet in ("sun", "mars", "mercury", "venus"):
        for sign, bindus in enumerate(CHART.bav[planet]):
            found = set(reasons(score_planets(CHART, fixture(SIGNS | {planet: sign})), planet))
            assert ("bindus_high" in found) == (bindus >= 5) and ("bindus_low" in found) == (bindus <= 2)


def test_an_antardasha_starting_within_a_year_counts():
    periods = [a for m in CHART.timeline for a in m.children]
    current = CHART.running_dasha(TODAY)[1]
    coming = periods[next(i for i, a in enumerate(periods) if a.start == current.start) + 1]
    day = coming.start - timedelta(days=100)
    transits = fixture(SIGNS).model_copy(update={"as_of": day})
    assert reasons(score_planets(CHART, transits), coming.lord)["dasha"] >= 3


def _tie_key(s: PlanetScore, slow: set[str], lords: set[str]):
    hits = sum(r.points for r in s.reasons if r.code == "natal_hit")
    return (s.planet not in slow, s.planet not in lords, -hits)


def test_ties_go_to_the_slow_planet_then_the_dasha_lord():
    scores = score_planets(CHART, fixture(SIGNS))
    lords = {d.lord for d in CHART.running_dasha(TODAY)}
    slow = {"jupiter", "saturn", "rahu", "ketu"}
    for a, b in zip(scores, scores[1:], strict=False):
        if a.score == b.score:
            assert _tie_key(a, slow, lords) <= _tie_key(b, slow, lords)


def test_two_or_three_focus_planets():
    def scores(*values):
        planets = ("jupiter", "saturn", "mars")
        return [PlanetScore(planet=p, score=v, reasons=[]) for p, v in zip(planets, values, strict=False)]

    assert focus_planets(scores(10, 5, 4)) == ["jupiter", "saturn", "mars"]
    assert focus_planets(scores(10, 5, 3.9)) == ["jupiter", "saturn"]


def test_the_earlier_comparable_period_is_the_same_sign_first():
    def stay(sign, begin, end):
        return SignStay(planet="jupiter", sign=sign, start=TODAY + timedelta(days=begin),
                        end=TODAY + timedelta(days=end))  # fmt: skip

    transits = fixture(SIGNS, stays=[stay(3, -365, -200), stay(4, -200, -100), stay(3, -100, 90), stay(4, 90, 548)])
    found = _comparable(CHART, transits.model_copy(update={"planets": fixture({"jupiter": 4}).planets}), "jupiter", [])
    assert (found.past.sign, found.past.end) == (4, TODAY - timedelta(days=100))
    assert found.ahead.start == TODAY + timedelta(days=90)


GOLDEN = json.loads((Path(__file__).parents[2] / "tests/golden/focus.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", GOLDEN["charts"], ids=lambda c: c["name"])
def test_golden_top_three(case):
    chart = compute_chart(BirthInput(**case["birth"]))
    scores = score_planets(chart, compute_transits(chart, date.fromisoformat(case["report_date"])))
    assert [(s.planet, s.score) for s in scores[:3]] == [tuple(x) for x in case["top3"]]


def test_the_engine_looks_far_enough_for_every_configured_window():
    assert max(config()["transit_focus"]["fast_window_days"].values()) <= DEGREE_HIT_DAYS
