"""Change order 14 D2: maitri, drishti, bhava bala, prastara, shodhana and avasthas.

Answer key: tests/golden/detailed_strength.json (PyJHora, tests/golden/generate_detailed_strength.py), dummy profiles.
Tolerances and the places where the text (BPHS, Santhanam) is followed instead of PyJHora:
- maitri, prastara, trikona: exact.
- Sputa drishti: 0.2 virupa (longitudes of two ephemeris set-ups). PyJHora's Saturn exceeds 60 near his 3rd
  aspect; it is capped to 60 before comparing.
- Bhava middles: 0.001 degree. Bhava dig bala: PyJHora steps in whole houses, so 10 virupas; Cancer cusps are not
  compared (ch. 27 v. 27 measures them from the lagna, PyJHora from the 10th).
- Ekadhipatya: ch. 68 keeps the excess of a larger empty sign over the occupied one; PyJHora copies the occupied
  number. Pinda is compared where the reduced rows agree.
- Bhava bala totals are not compared: PyJHora adds its own Shadbala and counts aspects by whole signs.
"""

import json
import random
from datetime import date, time, timedelta
from pathlib import Path

import pytest

from engine.chart import compute_chart
from engine.constants import SEVEN
from engine.detailed import avastha, bhavabala, drishti, maitri, prastara
from engine.models import BirthInput

GOLDEN = json.loads((Path(__file__).parents[2] / "tests" / "golden" / "detailed_strength.json").read_text())["profiles"]


def chart_of(day, clock, lat, lon, offset):
    return compute_chart(BirthInput(birth_date=date.fromisoformat(day), birth_time=time.fromisoformat(clock),
                                    latitude=lat, longitude=lon, utc_offset_minutes=offset))  # fmt: skip


@pytest.fixture(scope="module", params=list(GOLDEN))
def case(request):
    key = GOLDEN[request.param]
    return chart_of(*key["input"]), key


def test_maitri(case):
    chart, key = case
    found = maitri.maitri(chart)["compound"]
    for i, p in enumerate(SEVEN):
        for j, q in enumerate(SEVEN):
            if p != q:
                assert found[p][q] + 2 == key["compound"][i][j], (p, q)


def test_drishti(case):
    chart, key = case
    found = drishti.drishti(chart)
    for i, p in enumerate(SEVEN):
        assert len(found["houses"][p]) == 12 and all(0 <= v <= 60 for v in found["houses"][p])
        for j, q in enumerate(SEVEN):
            if p != q:
                assert found["planets"][p][q] == pytest.approx(min(key["drishti"][i][j], 60), abs=0.2), (p, q)


def test_bhava_middles_and_dig(case):
    chart, key = case
    cusps = chart.chalit.midpoints
    assert cusps == pytest.approx(key["cusps"], abs=0.001)
    for cusp, theirs in zip(cusps, key["bhava_dig"], strict=True):
        value = bhavabala.dig(cusp, cusps)
        assert 0 <= value <= 60
        if int(cusp // 30) != 3:
            assert value == pytest.approx(theirs, abs=10)


def test_bhava_bala_parts(case):
    chart, _ = case
    rows = bhavabala.bhava_bala(chart)
    assert [r["house"] for r in rows] == list(range(1, 13))
    assert sorted(r["rank"] for r in rows) == list(range(1, 13))
    for r in rows:
        assert r["lord_bala"] == chart.shadbala[r["lord"]].total
        assert r["rising"] in (0, 15) and r["occupant"] % 60 == 0
        parts = ("lord_bala", "dig", "drishti", "occupant", "rising")
        assert r["total"] == pytest.approx(sum(r[k] for k in parts))


def test_powerless_house_by_sign():
    # ch. 27 v. 26-28: Gemini from the 7th, Aries from the 4th, Scorpio from the 1st, Pisces from the 10th
    assert [bhavabala.powerless_house(x) for x in (65, 5, 215, 335)] == [6, 3, 0, 9]
    # the halves of Sagittarius and Capricorn
    assert [bhavabala.powerless_house(x) for x in (250, 260, 280, 290)] == [6, 3, 3, 9]


def test_prastara_sums_to_the_bav(case):
    chart, key = case
    found = prastara.prastara(chart)
    for i, p in enumerate(SEVEN):
        assert list(found[p]) == prastara.CONTRIBUTORS
        assert [sum(column) for column in zip(*found[p].values(), strict=True)] == chart.bav[p]
        assert list(found[p].values()) == key["prastara"][i]


def test_shodhana(case):
    chart, key = case
    found = prastara.shodhana(chart)
    occupied = {chart.planets[p].sign for p in SEVEN}
    for i, p in enumerate(SEVEN):
        row = found[p]
        assert row["trikona"] == key["trikona"][i]
        same = True
        for s in range(12):
            if row["ekadhipatya"][s] != key["ekadhipatya"][i][s]:
                same = False
                other = next(b if a == s else a for a, b in prastara.OWNED_PAIRS if s in (a, b))
                assert s not in occupied and other in occupied
                assert row["ekadhipatya"][s] == row["trikona"][s] - row["trikona"][other] > 0
        if same:
            assert (row["rasi_pinda"], row["graha_pinda"]) == (key["rasi_pinda"][i], key["graha_pinda"][i])
        assert row["pinda"] == row["rasi_pinda"] + row["graha_pinda"]


def test_reductions_by_hand():
    assert prastara.trikona([5, 0, 3, 4, 2, 6, 3, 4, 4, 1, 3, 4]) == [3, 0, 0, 0, 0, 6, 0, 0, 2, 1, 0, 0]
    # pair (Aries, Scorpio): both empty, unequal; (Taurus, Libra): both occupied; (Gemini, Virgo): one occupied,
    # the empty larger; (Sagittarius, Pisces): both empty, equal; (Capricorn, Aquarius): one is zero
    row = [5, 3, 2, 1, 1, 6, 4, 3, 2, 0, 5, 2]
    assert prastara.ekadhipatya(row, {1, 6, 2}) == [3, 3, 2, 1, 1, 4, 4, 3, 0, 0, 5, 0]
    assert prastara.ekadhipatya(row, {5})[2] == 0  # the empty smaller beside an occupied larger


def test_avasthas(case):
    chart, _ = case
    for p, found in avastha.avasthas(chart).items():
        assert found["baladi"] == chart.planets[p].baladi
        assert found["jagradadi"] in ("jagrat", "swapna", "sushupti")


def test_random_births_hold_the_limits():
    rng = random.Random(14)
    for _ in range(40):
        day = date(1900, 1, 1) + timedelta(days=rng.randrange(80000))
        clock = f"{rng.randrange(24):02d}:{rng.randrange(60):02d}"
        chart = chart_of(day.isoformat(), clock, rng.uniform(-60, 60), rng.uniform(-180, 180), 330)
        assert all(0 <= chart.shadbala[p].dig <= 60 for p in SEVEN)
        assert all(0 <= r["dig"] <= 60 for r in bhavabala.bhava_bala(chart))
        for p, rows in prastara.prastara(chart).items():
            assert [sum(column) for column in zip(*rows.values(), strict=True)] == chart.bav[p]
        assert all(v >= 0 for r in prastara.shodhana(chart).values() for v in r["ekadhipatya"])
