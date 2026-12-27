"""PROMPT 14: KP, Sade Sati lists, transits, Lal Kitab engine part and birth factors.

The golden values (tests/golden/detailed_time.json, written by generate_detailed_time.py) come from the Swiss
Ephemeris and PyJHora's table of the 249 KP divisions. Tolerances:
- KP cusp and planet longitudes: 3 arcseconds. Sign, star, sub lord and the 249 number: exact, except for a point
  within those 3 arcseconds of a division's edge.
- Sade Sati and Ashtama Shani stays: the same list of stays; each date within 1 day."""

import json
from datetime import UTC, date, datetime
from functools import cache
from pathlib import Path

import pytest

from engine.chart import compute_chart
from engine.constants import PLANETS, VIMSHOTTARI
from engine.detailed import birthflags, gochara, kp, lalkitab, saturn
from engine.models import BirthInput

GOLDEN = json.loads((Path(__file__).parents[2] / "tests/golden/detailed_time.json").read_text())["profiles"]
ARCSEC = 3 / 3600
DAYS = 1
LORD_KEYS = ("number", "sign_lord", "star_lord", "sub_lord")


@cache
def chart(day, clock, lat, lon, offset, accuracy="exact"):
    return compute_chart(
        BirthInput(birth_date=day, birth_time=clock, latitude=lat, longitude=lon, utc_offset_minutes=offset,
                   time_accuracy=accuracy)
    )  # fmt: skip


def near(a: float, b: float) -> bool:
    return abs((a - b + 180) % 360 - 180) <= ARCSEC


def at_edge(longitude: float) -> bool:
    return any(near(longitude, row[0]) for row in kp.SUBS)


@pytest.mark.parametrize("name", GOLDEN)
def test_kp_cusps_and_lords_match_the_oracle(name):
    golden = GOLDEN[name]["kp"]
    out = kp.kp(chart(*GOLDEN[name]["input"]), datetime(2026, 12, 26, 6, tzinfo=UTC))
    pairs = list(zip(out["cusps"], golden["cusps"], strict=True))
    pairs += [(out["planets"][p], golden["planets"][p]) for p in PLANETS]
    for ours, (longitude, *lords) in pairs:
        assert near(ours["longitude"], longitude)
        if not at_edge(longitude):
            assert [ours[k] for k in LORD_KEYS] == lords


@pytest.mark.parametrize("name", GOLDEN)
def test_sade_sati_stays_match_the_oracle(name):
    out = saturn.saturn_table(chart(*GOLDEN[name]["input"]))
    ours = [(e["kind"], s["sign"], s["start"], s["end"]) for e in out["episodes"] for s in e["stays"]]
    theirs = GOLDEN[name]["saturn"]
    assert len(ours) == len(theirs)
    for (kind, sign, start, end), (k, s, a, b) in zip(sorted(ours, key=lambda x: x[2]), theirs, strict=True):
        assert (kind, sign) == (k, s)
        assert abs((start - date.fromisoformat(a)).days) <= DAYS
        assert abs((end - date.fromisoformat(b)).days) <= DAYS


def test_249_divisions():
    assert len(kp.SUBS) == 249
    assert kp.SUBS[0][0] == 0 and kp.SUBS[-1][1] == pytest.approx(360)
    assert all(a[1] == pytest.approx(b[0]) for a, b in zip(kp.SUBS, kp.SUBS[1:], strict=False))
    assert kp.kp_lords(0.0) == {"sign_lord": "mars", "star_lord": "ketu", "sub_lord": "ketu", "number": 1}
    # the first sub is 7 / 120 of the nakshatra; Venus follows Ketu
    first = 360 / 27 * dict(VIMSHOTTARI)["ketu"] / 120
    assert kp.kp_lords(first + 1e-6)["sub_lord"] == "venus"
    assert kp.kp_lords(359.999)["number"] == 249


def test_kp_significators_and_ruling_planets():
    c = chart(*GOLDEN["rohan"]["input"])
    out = kp.kp(c, datetime(2026, 12, 26, 6, tzinfo=UTC))
    sig = out["significators"]
    for p, levels in sig["planets"].items():
        for level, houses in levels.items():
            assert all(p in sig["houses"][h][level] for h in houses)
    assert sum(len(sig["houses"][h][2]) for h in sig["houses"]) == 9
    assert sum(len(sig["houses"][h][4]) for h in sig["houses"]) == 12
    assert out["ruling"]["day_lord"] == "saturn"  # 26 December 2026, after sunrise, is a Saturday


def test_kp_without_a_birth_time_has_no_cusps():
    c = chart(*GOLDEN["rohan"]["input"], "unknown")
    out = kp.kp(c, datetime(2026, 12, 26, 6, tzinfo=UTC))
    assert out["cusps"] is None and out["significators"] is None
    assert lalkitab.lalkitab(c) is None


def test_saturn_table_facts():
    c = chart(*GOLDEN["rohan"]["input"])
    out = saturn.saturn_table(c)
    assert out["complete"]
    assert any(s["returned"] for e in out["episodes"] for s in e["stays"])
    for e in out["episodes"]:
        assert e["start"] < e["end"] and e["age_start"] <= 100
        assert all(s["bav"] == c.bav["saturn"][s["sign"]] for s in e["stays"])


def test_vedha_table_and_exceptions():
    houses = dict.fromkeys(PLANETS, 2)
    houses |= {"sun": 3, "saturn": 9, "mars": 9}
    assert gochara.vedha("sun", 3, houses) == (True, 9, ["mars"])  # Saturn never obstructs the Sun
    assert gochara.vedha("sun", 4, houses) == (False, None, [])
    for places in gochara.VEDHA.values():
        assert len(set(places.values())) == len(places)


def test_gochara_of_a_date():
    c = chart(*GOLDEN["meera"]["input"])
    out = gochara.gochara(c, date(2026, 12, 26))
    assert [p["id"] for p in out["planets"]] == PLANETS
    dates = [e["date"] for e in out["ingresses"]]
    assert dates == sorted(dates) and dates and (dates[-1] - date(2026, 12, 26)).days <= 365
    assert all(e["planet"] != "moon" for e in out["ingresses"])
    assert all(1 <= p["house_moon"] <= 12 and 1 <= p["house_lagna"] <= 12 for p in out["planets"])


def test_lalkitab_engine_part():
    out = lalkitab.lalkitab(chart(*GOLDEN["arjun"]["input"]), date(2026, 12, 26))
    assert sorted(p for found in out["houses"].values() for p in found) == sorted(PLANETS)
    assert out["sleeping"] is None and out["rin"] is None and out["varshphal"] is None
    assert out["age"] == 49


def flags(day, clock, **kw):
    out = birthflags.birth_flags(chart(day, clock, 18.52, 73.86, 330, **kw))
    return {f["id"]: f for f in out["flags"]}


def test_birth_factors_on_known_sky_events():
    """Public astronomy: the total solar eclipse of 11 August 1999 (greatest about 16:33 IST) and the total lunar
    eclipse of 16 July 2000 (greatest about 19:26 IST); the first is a new moon."""
    solar = flags("1999-08-11", "16:33")
    assert solar["eclipse"]["detail"]["kind"] == "solar"
    lunar = flags("2000-07-16", "19:26")
    assert lunar["eclipse"]["detail"]["kind"] == "lunar"
    assert not flags("1999-08-20", "12:00")["eclipse"]["present"]


def test_gandanta_and_abhukta_mula_at_the_moon_s_entry_into_mula():
    from engine.ephemeris import get_ephemeris
    from engine.timezones import jd_to_datetime

    eph = get_ephemeris()
    lo = 2461000.5
    step = 0.05
    while not (int(eph.longitudes([lo], "moon", "lahiri")[0] * 27 / 360) == 17
               and int(eph.longitudes([lo + step], "moon", "lahiri")[0] * 27 / 360) == 18):  # fmt: skip
        lo += step
    hi = lo + step
    while hi - lo > 1e-4:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if int(eph.longitudes([mid], "moon", "lahiri")[0] * 27 / 360) == 17 else (lo, mid)

    def at(minutes: float) -> dict:
        moment = jd_to_datetime(hi + minutes / 1440)
        local = datetime.fromtimestamp(moment.timestamp() + 330 * 60, UTC)
        return flags(local.date().isoformat(), local.strftime("%H:%M:%S"))

    inside = at(-30)  # within 2 ghatikas (48 minutes) before Mula
    assert inside["nakshatra_gandanta"]["detail"]["side"] == "end"
    assert inside["abhukta_mula"]["detail"]["side"] == "end"
    wider = at(150)  # past the Gandanta, still within 8 ghatikas of Mula
    assert not wider["nakshatra_gandanta"]["present"]
    assert wider["abhukta_mula"]["detail"]["side"] == "start"
    assert not at(300)["abhukta_mula"]["present"]


def test_birth_factors_without_a_time_skip_the_lagna():
    assert "lagna_gandanta" not in flags("1999-08-20", "12:00", accuracy="unknown")
