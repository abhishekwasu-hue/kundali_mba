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
    assert on(cal, "raksha_bandhan") == [date(2023, 8, 31)]  # the nija month, after Bhadra


def test_month_systems_differ_only_in_the_dark_half():
    assert month_name(6, False, 30, "amanta") == "ashwina"
    assert month_name(6, False, 30, "purnimanta") == "kartika"
    assert month_name(6, False, 15, "purnimanta") == "ashwina"
    assert month_name(4, True, 20, "purnimanta") == "shravana"
    hi = festival_calendar(2025, *PUNE, "hi")
    janmashtami = next(f for f in hi.festivals if f.id == "janmashtami")
    assert janmashtami.month == "bhadrapada" and janmashtami.date == date(2025, 8, 15)
    assert on(hi, "karwa_chauth") == [date(2025, 10, 10)] and on(hi, "vat_purnima") == []
