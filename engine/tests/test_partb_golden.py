"""Part B computations against the Swiss Ephemeris and PyJHora (tests/golden/part_b.json)."""

import json
from datetime import date
from pathlib import Path

import pytest

from engine import BirthInput, compute_chart
from engine.constants import SEVEN, WEEKDAYS
from engine.manglik import manglik_from_signs
from engine.matching import NAKSHATRA_GANA, NAKSHATRA_YONI
from engine.panchang import karana_name
from engine.partb import birth_panchang, divisional, load_settings, sensitivity
from engine.partb.doshas import kalsarpa_from_longitudes
from engine.vargas import varga_sign

DATA = json.loads((Path(__file__).parents[2] / "tests/golden/part_b.json").read_text())
ROWS = DATA["rows"]
AS_OF = date(2026, 12, 25)


def chart_of(row):
    i = row["input"]
    return compute_chart(
        BirthInput(birth_date=i["date"], birth_time=i["time"], latitude=i["lat"], longitude=i["lon"],
                   utc_offset_minutes=i["offset"])
    )  # fmt: skip


def near_boundary(value: float, width: float, tolerance: float = 0.01) -> bool:
    return min(value % width, width - value % width) < tolerance


def test_yoni_and_gana_tables_match_the_oracle():
    assert [y.replace("serpant", "serpent") for y in DATA["tables"]["yoni"]] == NAKSHATRA_YONI
    assert [("deva", "manushya", "rakshasa")[i] for i in DATA["tables"]["gana"]] == NAKSHATRA_GANA


@pytest.mark.parametrize("row", ROWS, ids=lambda r: f"{r['input']['date']}_{r['input']['time']}")
def test_panchang_divisional_and_doshas(row):
    chart = chart_of(row)
    panchang = birth_panchang(chart)
    sun, moon = row["longitudes"]["sun"], row["longitudes"]["moon"]
    if abs(row["sunrise_gap_minutes"]) > 0.2 and abs(row["sunrise_gap_minutes"] - 1440) > 3:
        assert panchang.vaar == WEEKDAYS[row["weekday"]]
    if not near_boundary((moon - sun) % 360, 6):
        assert panchang.tithi == row["tithi"]
        assert panchang.karana == karana_name(row["half_tithi"] * 6 + 3)
    if not near_boundary((moon + sun) % 360, 360 / 27):
        assert panchang.yoga == row["yoga"]
    if not near_boundary(moon, 360 / 108):
        assert panchang.nakshatra == row["nakshatra"]

    reading = divisional(chart)
    for n, varga in ((9, reading.d9), (10, reading.d10)):
        expected = row[f"d{n}"]
        got = {p.planet: p.sign for p in varga.planets}
        got["lagna"] = varga.lagna
        for name, sign in expected.items():
            longitude = row["lagna"]["0"] if name == "lagna" else row["longitudes"][name]
            if not near_boundary(longitude, 30 / n, 0.02):
                assert got[name] == sign, (n, name)

    signs = {p: int(v // 30) for p, v in row["longitudes"].items()}
    lagna = int(row["lagna"]["0"] // 30)
    mars = manglik_from_signs(signs, lagna, load_settings().manglik.houses)
    assert mars.references[0].afflicted == row["mars_from_lagna_dosha"]

    by_sign = load_settings().model_copy(deep=True)
    by_sign.kalsarpa.basis = "sign"
    assert (kalsarpa_from_longitudes(row["longitudes"], by_sign).status == "full") == row["kalsarpa_by_sign"]


@pytest.mark.parametrize("row", ROWS, ids=lambda r: f"{r['input']['date']}_{r['input']['time']}")
def test_sensitivity_matches_the_oracle_five_minutes_each_way(row):
    result = sensitivity(chart_of(row))
    lagnas = {m: row["lagna"][m] for m in ("-5", "0", "5")}
    for key, division, width in (("lagna", 1, 30), ("d9_lagna", 9, 30 / 9), ("d10_lagna", 10, 3)):
        if any(near_boundary(v, width, 0.02) for v in lagnas.values()):
            continue
        signs = [varga_sign(v, division) for v in lagnas.values()]
        assert (key in result.changes) == (len(set(signs)) > 1), key
    moons = [row["moon_around"]["-5"], row["longitudes"]["moon"], row["moon_around"]["5"]]
    if not any(near_boundary(v, 360 / 27) for v in moons):
        assert ("moon_nakshatra" in result.changes) == (len({int(v // (360 / 27)) for v in moons}) > 1)


def test_kalsarpa_full_partial_and_direction():
    base = {"rahu": 10.0, **{p: 20.0 + i * 20 for i, p in enumerate(SEVEN)}}
    assert kalsarpa_from_longitudes(base).status == "full"
    assert kalsarpa_from_longitudes(base).direction == "rahu_to_ketu"
    one_out = {**base, "saturn": 200.0}
    assert (kalsarpa_from_longitudes(one_out).status, kalsarpa_from_longitudes(one_out).outside) == (
        "partial",
        ["saturn"],
    )
    assert kalsarpa_from_longitudes({**one_out, "venus": 210.0}).status == "not_present"
    mirrored = {"rahu": 190.0, **{p: 20.0 + i * 20 for i, p in enumerate(SEVEN)}}
    assert kalsarpa_from_longitudes(mirrored).direction == "ketu_to_rahu"
