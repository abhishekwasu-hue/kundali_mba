from datetime import date, time

import pytest

from engine import BirthInput, EngineSettings, compute_chart
from engine.ashtakavarga import CalculationError, sarvashtakavarga
from engine.cli import main
from engine.constants import ASHTAKAVARGA, SAV_TOTAL, SEVEN
from engine.ephemeris import EphemerisRangeError, get_ephemeris
from engine.jaimini import arudha
from engine.panchang import karana_name
from engine.positions import baladi_avastha, dignity, is_combust, point
from engine.shadbala import sputa_drishti
from engine.timezones import TimeZoneError, resolve_time
from engine.tools.check_agpl import ROOT, offenders
from engine.transits import compute_transits
from engine.vargas import VARGAS, varga_sign

PUNE = {"latitude": 18.5204, "longitude": 73.8567}


def birth(day="1989-03-23", clock="07:45", **kw):
    return BirthInput(birth_date=day, birth_time=clock, **{**PUNE, **kw})


@pytest.fixture(scope="module")
def chart():
    return compute_chart(birth())


def test_sav_total_is_337(chart):
    assert sum(chart.sav) == SAV_TOTAL == sum(len(v) for t in ASHTAKAVARGA.values() for v in t.values())
    with pytest.raises(CalculationError):
        sarvashtakavarga({"sun": [0] * 12})


def test_chart_shape(chart):
    assert chart.lagna.near_border and chart.lagna.border_sign == 0
    assert len(chart.houses) == 12 and set(chart.shadbala) == set(SEVEN)
    assert chart.planets["rahu"].retrograde
    assert chart.planets["venus"].dignity == "exalted" and chart.planets["venus"].combust
    assert set(chart.chalit.houses.values()) <= set(range(1, 13))
    assert chart.house_of_sign(chart.moon_sign, "moon") == 1
    assert [d.lord for d in chart.dashas][0] == "moon" and len(chart.dashas) == 9
    maha, antar, pratyantar = chart.running_dasha(date(2026, 12, 22))
    assert (maha.lord, antar.lord, pratyantar.lord) == ("jupiter", "ketu", "mars")
    assert len(set(chart.jaimini.karakas.values())) == 7


def test_unknown_time_uses_noon_and_moon_reference():
    c = compute_chart(birth(time_accuracy="unknown"))
    assert c.time_dependent and c.analysis_reference == "moon" and not c.lagna.near_border
    assert c.time.utc.hour == 6 and c.time.utc.minute == 30


def test_settings_change_the_result(chart):
    other = compute_chart(birth(), EngineSettings(ayanamsa="raman", true_node=True, dasha_year_days=360))
    assert other.ayanamsa_degrees < chart.ayanamsa_degrees - 1
    assert other.planets["rahu"].longitude != chart.planets["rahu"].longitude
    assert other.dashas[1].start != chart.dashas[1].start


@pytest.mark.parametrize(
    ("day", "clock", "where", "standard", "ambiguous", "note"),
    [
        ("1943-01-01", "10:00", PUNE, "war_time", True, "war_time"),
        ("1942-01-01", "10:00", PUNE, "ist", True, "early_war_time"),
        ("1900-01-01", "10:00", PUNE, "madras_time", True, "before_ist"),
        ("1950-01-01", "10:00", {"latitude": 19.07, "longitude": 72.87}, "bombay_time", True, "bombay_time"),
        ("1955-06-01", "10:00", {"latitude": 19.07, "longitude": 72.87}, "bombay_time", True, "bombay_time_last_year"),
        ("1956-06-01", "10:00", {"latitude": 19.07, "longitude": 72.87}, "ist", False, None),
        ("1944-01-01", "10:00", {"latitude": 22.57, "longitude": 88.36}, "war_time", True, "calcutta_time"),
    ],
)
def test_indian_time_overrides(day, clock, where, standard, ambiguous, note):
    r = resolve_time(birth(day, clock, **where))
    assert (r.standard, r.ambiguous) == (standard, ambiguous)
    assert note is None or note in r.notes


def test_user_choice_explicit_offset_and_clock_change():
    chosen = resolve_time(birth("1943-01-01", "10:00", time_standard="ist"))
    assert chosen.utc_offset_minutes == 330 and not chosen.ambiguous
    assert resolve_time(birth(utc_offset_minutes=0)).standard == "explicit"
    with pytest.raises(TimeZoneError):
        resolve_time(birth(time_standard="war_time"))
    london = {"latitude": 51.5, "longitude": -0.12}
    twice = resolve_time(birth("2021-10-31", "01:30", **london))
    assert twice.notes == ["clock_change"] and [o.utc_offset_minutes for o in twice.options] == [60, 0]


def test_leap_day_and_midnight():
    utc = compute_chart(birth("2000-02-29", "00:00")).time.utc
    assert (utc.day, utc.hour, utc.minute) == (28, 18, 30)


@pytest.mark.parametrize("day", ["1849-06-01", "2150-03-01"])
def test_years_outside_the_ephemeris_are_refused(day):
    with pytest.raises(EphemerisRangeError) as error:
        compute_chart(birth(day))
    assert error.value.code == "date_out_of_range"


def test_unknown_body_and_polar_day():
    with pytest.raises(ValueError, match="unknown body"):
        get_ephemeris().position(2451545.0, "pluto", "lahiri")
    assert get_ephemeris().next_sun_event(2451716.0, 80.0, 0.0, "rise") is None


def test_vargas():
    assert varga_sign(0.0, 9) == 0 and varga_sign(30.0, 9) == 9 and varga_sign(60.0, 9) == 6
    assert varga_sign(1.0, 2) == 4 and varga_sign(31.0, 2) == 3
    assert varga_sign(6.0, 30) == 10 and varga_sign(36.0, 30) == 5
    assert all(0 <= varga_sign(x * 7.3, d) < 12 for x in range(50) for d in VARGAS)
    with pytest.raises(ValueError, match="unsupported"):
        varga_sign(0, 5)


def test_dignity_combustion_avastha():
    assert dignity("moon", 1, 1) == "exalted" and dignity("moon", 1, 10) == "moolatrikona"
    assert dignity("mercury", 5, 25) == "own" and dignity("mercury", 5, 10) == "exalted"
    assert dignity("sun", 6) == "debilitated" and dignity("sun", 4, 25) == "own"
    assert dignity("rahu", 1) == "exalted" and dignity("ketu", 1) == "debilitated" and dignity("rahu", 3) == "neutral"
    assert is_combust("mercury", 13, 0, False) and not is_combust("mercury", 13, 0, True)
    assert not is_combust("sun", 0, 0, False)
    assert baladi_avastha(0, 1) == "bala" and baladi_avastha(1, 1) == "mrita"
    assert point(359.999)["pada"] == 4 and point(360)["sign"] == 0


def test_small_tables():
    assert arudha(0, 0) == 9 and arudha(0, 1) == 2
    assert [karana_name(x) for x in (0, 6, 342, 348, 354)] == ["kimstughna", "bava", "shakuni", "chatushpada", "naga"]
    assert sputa_drishti(180, "sun") == 60 and sputa_drishti(20, "sun") == 0
    assert sputa_drishti(90, "mars") == 60 and sputa_drishti(120, "jupiter") == 60
    assert sputa_drishti(60, "saturn") == 60


def test_transits(chart):
    t = compute_transits(chart, date(2026, 12, 22))
    assert len(t.planets) == 9 and t.planets[0].bav_bindus is not None and t.planets[-1].bav_bindus is None
    assert all(a.end == b.start for a, b in zip(t.jupiter_signs, t.jupiter_signs[1:], strict=False))
    assert all(s.end > t.as_of for s in t.saturn_periods)
    assert {d.house for d in t.double_transits} <= {2, 7, 10, 11}
    # Saturn over Virgo's 8th (Aries) from mid 2027: Ashtama Shani for a Virgo Moon.
    assert t.saturn_periods[0].kind == "ashtama_shani" and t.saturn_periods[0].start.year == 2027


def test_cli(capsys):
    main(["--date", "1989-03-23", "--time", "07:45", "--lat", "18.52", "--lon", "73.86", "--as-of", "2026-12-22"])
    assert "Lagna      Pisces" in capsys.readouterr().out
    main(["--date", "1989-03-23", "--lat", "18.52", "--lon", "73.86", "--json"])
    assert '"sav_by_sign"' in capsys.readouterr().out


def test_no_agpl_in_production(tmp_path):
    assert offenders(ROOT) == []
    (tmp_path / "a.py").write_text("import swisseph as swe\nfrom jhora import utils\n")
    (tmp_path / "requirements.txt").write_text("pyswisseph==2\n")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools/b.py").write_text("import swisseph\n")
    assert len(offenders(tmp_path)) == 3


def test_time_type():
    assert birth().birth_time == time(7, 45)
