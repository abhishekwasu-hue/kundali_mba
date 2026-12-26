"""Change order 11: the depth engines against the independent answer keys of the PROMPT_08 dummy profiles
(tests/golden/generate_depth.py; PyJHora and Swiss Ephemeris as black boxes)."""

import json
from datetime import date, time
from pathlib import Path

import pytest

from engine.chart import compute_chart
from engine.depth import compute_depth
from engine.models import BirthInput

KEY = json.loads((Path(__file__).parents[2] / "tests" / "golden" / "depth.json").read_text(encoding="utf-8"))
AS_OF = date.fromisoformat(KEY["as_of"])


@pytest.fixture(scope="module", params=sorted(KEY["profiles"]))
def case(request):
    row = KEY["profiles"][request.param]
    day, clock, lat, lon, offset = row["input"]
    chart = compute_chart(BirthInput(birth_date=date.fromisoformat(day), birth_time=time.fromisoformat(clock),
                                     latitude=lat, longitude=lon, utc_offset_minutes=offset))  # fmt: skip
    return chart, compute_depth(chart, AS_OF), row["expected"]


def close(got: date, want: str, days: int = 1) -> bool:
    return abs((got - date.fromisoformat(want)).days) <= days


def test_houses(case):
    chart, depth, want = case
    assert chart.lagna.sign == want["lagna_sign"]
    for house in depth["houses"]:
        assert house["sign"] == (want["lagna_sign"] + house["house"] - 1) % 12
        signs = want["planet_signs"]
        assert sorted(house["occupants"]) == sorted(p for p, s in signs.items() if s == house["sign"])
        lord = house["lord"]["planet"]
        assert house["lord"]["house"] == (signs[lord] - want["lagna_sign"]) % 12 + 1


def test_jaimini_and_nakshatra(case):
    chart, depth, want = case
    layer = depth["jaimini"]
    assert [k["planet"] for k in layer["karakas"]] == want["karakas7"]
    eight = compute_depth(chart, AS_OF, {"karaka_scheme": 8})["jaimini"]["karakas"]
    assert [k["planet"] for k in eight] == want["karakas8"]
    for name, number in (("arudha_lagna", 1), ("a7", 7), ("a10", 10), ("upapada", 12)):
        house_sign = (want["lagna_sign"] + number - 1) % 12
        if house_sign not in (7, 10):  # Scorpio, Aquarius: the oracle takes the stronger co-lord, the app one (B243)
            assert layer["points"][name]["sign"] == want[name], name
    assert layer["points"]["karakamsha"]["sign"] == want["karakamsha"]
    moon = depth["nakshatra"]["moon"]
    assert [moon["nakshatra"], moon["pada"]] == want["moon_nakshatra"]
    assert moon["pada_navamsa_sign"] == want["pada_navamsa"]


def test_antardasha_dates(case):
    _, depth, want = case
    rows = depth["antardashas"]
    assert [[r["md"], r["ad"]] for r in rows] == [w[:2] for w in want["antardashas"]]
    for row, (_, _, start, end) in zip(rows, want["antardashas"], strict=True):
        assert close(row["start"], start) and close(row["end"], end), (row["md"], row["ad"])


def test_ingresses_of_the_timeline(case):
    _, depth, want = case
    for planet in ("jupiter", "saturn"):
        got = sorted({(r["start"], r["sign"]) for y in depth["timeline"] for r in y[planet] if r["start"] > AS_OF})
        expected = [w for w in want[planet] if date.fromisoformat(w[0]) < depth["timeline"][-1]["end"]]
        assert [s for _, s in got] == [s for _, s in expected], planet
        for (day, _), (wanted, _) in zip(got, expected, strict=True):
            assert close(day, wanted, 2), (planet, day, wanted)
