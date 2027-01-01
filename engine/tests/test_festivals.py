"""Dates checked by hand against widely published Indian almanacs, for Pune."""

from datetime import date

import pytest

from engine.festivals import festival_calendar
from engine.lunar import month_name

PUNE = (18.5204, 73.8567)


@pytest.fixture(scope="module")
def mr_2025():
    return festival_calendar(2025, *PUNE, "mr")


def on(calendar, name):
    return [f.date for f in calendar.festivals if f.id == name]


@pytest.mark.parametrize(
    ("name", "day"),
    [
        ("makar_sankranti", date(2025, 1, 14)),
        ("maha_shivratri", date(2025, 2, 26)),
        ("gudi_padwa", date(2025, 3, 30)),
        ("ram_navami", date(2025, 4, 6)),
        ("ashadhi_ekadashi", date(2025, 7, 6)),
        ("raksha_bandhan", date(2025, 8, 9)),
        ("janmashtami", date(2025, 8, 15)),
        ("ganesh_chaturthi", date(2025, 8, 27)),
        ("dussehra", date(2025, 10, 2)),
        ("dhanteras", date(2025, 10, 18)),
        ("bali_pratipada", date(2025, 10, 22)),
        ("tripuri_purnima", date(2025, 11, 5)),
        ("lakshmi_puja", date(2025, 10, 21)),  # Dharmasindhu, and the Maharashtra holiday list
    ],
)
def test_published_dates(mr_2025, name, day):
    assert on(mr_2025, name) == [day]


def test_monthly_vrats(mr_2025):
    assert 23 <= len(on(mr_2025, "ekadashi")) <= 26
    assert 12 <= len(on(mr_2025, "sankashti_chaturthi")) <= 13
    tuesdays = [f for f in mr_2025.festivals if "angarki" in f.flags]
    assert tuesdays and all(f.date.weekday() == 1 for f in tuesdays)


def test_adhik_month_of_2023():
    cal = festival_calendar(2023, *PUNE)
    adhik = [f for f in cal.festivals if f.adhik]
    assert {f.month for f in adhik} == {"shravana"}
    assert min(f.date for f in adhik) >= date(2023, 7, 18) and max(f.date for f in adhik) <= date(2023, 8, 16)
    assert on(cal, "raksha_bandhan") == [date(2023, 8, 30)]  # the nija month, the evening after Bhadra


def test_month_systems_differ_only_in_the_dark_half():
    assert month_name(6, False, 30, "amanta") == "ashwina"
    assert month_name(6, False, 30, "purnimanta") == "kartika"
    assert month_name(6, False, 15, "purnimanta") == "ashwina"
    assert month_name(4, True, 20, "purnimanta") == "shravana"
    hi = festival_calendar(2025, *PUNE, "hi")
    janmashtami = next(f for f in hi.festivals if f.id == "janmashtami")
    assert janmashtami.month == "bhadrapada" and janmashtami.date == date(2025, 8, 15)
    assert on(hi, "karwa_chauth") == [date(2025, 10, 10)] and on(hi, "vat_purnima") == []


def test_published_dates_of_2026():
    cal = festival_calendar(2026, *PUNE, "mr")
    assert on(cal, "janmashtami") == [date(2026, 9, 4)]  # midnight misses the tithi on both days
    assert on(cal, "akshaya_tritiya") == [date(2026, 4, 19)]
    assert on(cal, "bhau_beej") == [date(2026, 11, 11)]
    pradosh = on(cal, "pradosh")
    assert date(2026, 3, 1) in pradosh and date(2026, 2, 28) not in pradosh


def test_kshaya_month_keeps_the_festivals_of_both_names():
    found = []
    for year in (1982, 1983):
        cal = festival_calendar(year, *PUNE)
        found += [f for f in cal.festivals if "kshaya_month" in f.flags]
        for name in ("vasant_panchami", "maha_shivratri", "datta_jayanti"):
            assert len(on(cal, name)) == 1, (year, name)
    assert found and len({f.date.month for f in found}) <= 2


@pytest.mark.parametrize(
    ("year", "name", "day"),
    [(2027, "ganesh_chaturthi", date(2027, 9, 4)), (2024, "vasant_panchami", date(2024, 2, 14))],
)
def test_astro4_midday_period_and_not_the_midday_point(year, name, day):
    assert on(festival_calendar(year, *PUNE, "mr"), name) == [day]


@pytest.mark.parametrize(("year", "expected"), [(2023, date(2023, 1, 26)), (2024, date(2024, 2, 14))])
def test_n3_vasant_panchami_takes_the_forenoon(year, expected):
    days = {f.id: f.date for f in festival_calendar(year, 18.5204, 73.8567).festivals}
    assert days["vasant_panchami"] == expected


def test_raksha_bandhan_leaves_bhadra_and_keeps_the_published_dates():
    """Pune. 2023: the Purnima ends within an hour of sunrise on 31 August, so the 30th, after Bhadra."""
    want = {2022: (8, 11), 2023: (8, 30), 2024: (8, 19), 2025: (8, 9), 2026: (8, 28), 2027: (8, 17), 2028: (8, 5)}
    for year, (month, day) in want.items():
        assert on(festival_calendar(year, *PUNE), "raksha_bandhan") == [date(year, month, day)], year


@pytest.mark.parametrize(
    ("year", "tradition", "day"),
    [
        (2023, "mr", (11, 12)),
        (2024, "mr", (11, 1)),  # Amavasya also reaches the second evening; official Maharashtra holiday
        (2024, "hi", (10, 31)),
        (2025, "mr", (10, 21)),  # it fills more than three quarters of the second day and the Pratipada is longer
        (2025, "hi", (10, 20)),
        (2026, "mr", (11, 8)),
    ],
)
def test_lakshmi_puja_follows_dharmasindhu_in_marathi_calendars(year, tradition, day):
    assert on(festival_calendar(year, *PUNE, tradition), "lakshmi_puja") == [date(year, *day)]


@pytest.mark.parametrize(("year", "day"), [(2024, (11, 13)), (2027, (11, 11))])
def test_tulsi_vivah_is_on_the_day_after_ekadashi(year, day):
    assert on(festival_calendar(year, *PUNE), "tulsi_vivah") == [date(year, *day)]
