from datetime import date, datetime, timedelta

import pytest

from engine.daily import (
    BASIS,
    GULIKA_PART,
    RAHU_PART,
    YAMAGANDA_PART,
    choghadiya_names,
    day_divisions,
    day_panchang,
    hora_lords,
)
from engine.ephemeris import get_ephemeris

PUNE = (18.5204, 73.8567)
SIX = datetime(2026, 1, 4, 6, 0)  # a Sunday


def clock(period):
    return f"{period.start:%H:%M}-{period.end:%H:%M}"


@pytest.mark.parametrize(
    ("weekday", "rahu", "yamaganda", "gulika"),
    [
        (0, "16:30-18:00", "12:00-13:30", "15:00-16:30"),
        (1, "07:30-09:00", "10:30-12:00", "13:30-15:00"),
        (2, "15:00-16:30", "09:00-10:30", "12:00-13:30"),
        (3, "12:00-13:30", "07:30-09:00", "10:30-12:00"),
        (4, "13:30-15:00", "06:00-07:30", "09:00-10:30"),
        (5, "10:30-12:00", "15:00-16:30", "07:30-09:00"),
        (6, "09:00-10:30", "13:30-15:00", "06:00-07:30"),
    ],
)
def test_weekday_periods_for_a_six_to_six_day(weekday, rahu, yamaganda, gulika):
    d = day_divisions(weekday, SIX, SIX + timedelta(hours=12), SIX + timedelta(hours=24))
    assert (clock(d["rahu_kalam"]), clock(d["yamaganda"]), clock(d["gulika"])) == (rahu, yamaganda, gulika)
    assert clock(d["abhijit"]) == "11:36-12:24" and d["abhijit"].usable == (weekday != 3)


def test_weekday_orders():
    assert all(sorted(t) != t and len(set(t)) == 7 for t in (RAHU_PART, YAMAGANDA_PART))
    assert GULIKA_PART == [7, 6, 5, 4, 3, 2, 1]
    assert choghadiya_names(0)[:8] == ["udveg", "char", "labh", "amrit", "kaal", "shubh", "rog", "udveg"]
    assert choghadiya_names(0)[8:] == ["shubh", "amrit", "char", "rog", "kaal", "labh", "udveg", "shubh"]
    assert choghadiya_names(1)[0] == "amrit" and choghadiya_names(1)[8] == "char"
    assert [choghadiya_names(d)[0] for d in range(7)] == ["udveg", "amrit", "rog", "labh", "shubh", "char", "kaal"]
    assert hora_lords(0)[:4] == ["sun", "venus", "mercury", "moon"]
    # The 25th hora is the next day's first: that is what names the weekdays.
    for d in range(7):
        first = hora_lords((d + 1) % 7)[0]
        order = hora_lords(d)
        assert order[24 % 7] == first


def test_a_real_day():
    p = day_panchang(date(2026, 1, 14), *PUNE)
    assert p.vara == "wednesday" and p.zone == "Asia/Kolkata" and not p.abhijit.usable
    assert p.sunrise.utcoffset() == timedelta(hours=5, minutes=30)
    assert p.sunrise.hour == 7 and p.sunset.hour == 18
    assert len(p.choghadiya) == 16 and len(p.hora) == 24 and p.hora[0].id == "mercury"
    assert p.hora[-1].end == p.next_sunrise and p.choghadiya[7].end == p.sunset
    for limbs in (p.tithi, p.nakshatra, p.yoga, p.karana):
        ends = [x.ends for x in limbs]
        assert ends == sorted(ends) and ends[0] > p.sunrise and ends[-1] >= p.next_sunrise
        assert all(e < p.next_sunrise for e in ends[:-1])
    assert p.moonrise is not None and p.moonrise.date() == p.date
    assert p.basis == BASIS and not any(c.isdigit() for v in BASIS.values() for c in v)


@pytest.mark.parametrize("day", [date(2026, 3, 3), date(2026, 8, 12)])
def test_end_times_fall_on_the_boundaries(day):
    p = day_panchang(day, *PUNE)
    eph = get_ephemeris()

    def jd(moment):
        return moment.timestamp() / 86400 + 2440587.5

    def lon(body, moment):
        return eph.longitudes([jd(moment)], body, "lahiri")[0]

    for limbs, value, span in (
        (p.tithi, lambda t: lon("moon", t) - lon("sun", t), 12),
        (p.karana, lambda t: lon("moon", t) - lon("sun", t), 6),
        (p.nakshatra, lambda t: lon("moon", t), 360 / 27),
        (p.yoga, lambda t: lon("moon", t) + lon("sun", t), 360 / 27),
    ):
        for limb in limbs:
            off = (value(limb.ends) % 360 - limb.number * span + 180) % 360 - 180
            assert abs(off) < 0.001  # under ten seconds of motion


def test_moon_follows_its_phase():
    # On a full moon the Moon rises near sunset and sets near sunrise.
    p = day_panchang(date(2026, 1, 3), *PUNE)
    assert "purnima" in [t.id for t in p.tithi]
    assert abs(p.moonrise - p.sunset) < timedelta(minutes=75)
    # Once a month there is a civil day without a moonrise.
    days = [day_panchang(date(2026, 1, 1) + timedelta(days=i), *PUNE).moonrise for i in range(30)]
    assert days.count(None) == 1


def test_other_zones_and_polar_dates():
    p = day_panchang(date(2026, 6, 21), 40.71, -74.0)
    assert p.zone == "America/New_York" and p.sunrise.utcoffset() == timedelta(hours=-4)
    assert day_panchang(date(2026, 6, 21), *PUNE, utc_offset_minutes=0).zone == "explicit"
    with pytest.raises(ValueError):
        day_panchang(date(2026, 6, 21), 80.0, 15.0, utc_offset_minutes=60)


def test_periods_and_moon_events_across_a_clock_change():
    lat, lon = 40.7128, -74.0060
    night = day_panchang(date(2026, 3, 7), lat, lon)
    assert night.moonrise is None or night.moonrise.date() == date(2026, 3, 7)
    short = day_panchang(date(2026, 3, 8), lat, lon)
    assert short.moonrise is None
    lengths = [(h.end.timestamp() - h.start.timestamp()) / 60 for h in night.hora[12:]]
    assert max(lengths) - min(lengths) < 0.1
