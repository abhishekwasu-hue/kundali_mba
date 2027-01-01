from datetime import UTC, date, datetime, timedelta

import pytest

from engine.constants import NAKSHATRAS
from engine.daily import DayPanchang, Limb, day_divisions
from engine.matching import MoonPosition
from engine.muhurta import RULES, day_windows, find_muhurta, kind_rule

PUNE = (18.5204, 73.8567)


def plain_day(weekday_name="thursday", tithi=5, star="rohini", karana="bava") -> DayPanchang:
    """A 06:00-18:00 Thursday on which nothing changes."""
    rise = datetime(2026, 1, 8, 6, 0, tzinfo=UTC)
    sset, following = rise + timedelta(hours=12), rise + timedelta(hours=24)

    def limb(number, name):
        return [Limb(number=number, id=name, ends=following)]

    return DayPanchang(
        date=rise.date(), zone="UTC", vara=weekday_name, sunrise=rise, sunset=sset, next_sunrise=following,
        moonrise=None, moonset=None, moon_sign=1, tithi=limb(tithi, "t"),
        nakshatra=limb(NAKSHATRAS.index(star) + 1, star), yoga=limb(2, "priti"), karana=limb(2, karana),
        basis={}, **day_divisions(4, rise, sset, following),
    )  # fmt: skip


def test_windows_avoid_the_three_periods():
    day = plain_day()
    windows, met = day_windows("business_start", day, [])
    assert windows and met == {"rahu_kalam", "yamaganda", "gulika"}
    for w in windows:
        assert w.end - w.start >= timedelta(minutes=30)
        for x in (day.rahu_kalam, day.yamaganda, day.gulika):
            assert w.end <= x.start or w.start >= x.end
    # 50 + nakshatra, weekday, tithi and a good choghadiya. The overlap with Abhijit is under 30 minutes.
    assert max(w.score for w in windows) == 90


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"tithi": 4}, "tithi"),
        ({"star": "bharani"}, "nakshatra"),
        ({"karana": "vishti"}, "karana"),
    ],
)
def test_hard_rules(change, reason):
    windows, met = day_windows("business_start", plain_day(**change), [])
    assert windows == [] and reason in met


def test_tara_and_chandra_bala():
    # Born in Ashwini (Aries): Rohini is the 4th tara (good); Bharani-born makes it the 3rd (vipat).
    good, _ = day_windows("business_start", plain_day(), [MoonPosition.from_longitude(1)])
    bad, _ = day_windows("business_start", plain_day(), [MoonPosition.from_longitude(14)])
    assert "tara_bala" in [r.id for r in good[0].reasons]
    assert "tara_vipat" in [r.id for r in bad[0].reasons]


def test_range_search_is_ranked_and_in_range():
    result = find_muhurta("vehicle", date(2026, 1, 1), date(2026, 1, 31), *PUNE)
    assert result.windows
    assert [w.score for w in result.windows] == sorted((w.score for w in result.windows), reverse=True)
    for w in result.windows:
        assert w.nakshatra in RULES["vehicle"].nakshatras and w.date.weekday() != 1


def test_no_marriage_in_chaturmas():
    result = find_muhurta("marriage", date(2025, 8, 1), date(2025, 8, 31), *PUNE)
    assert result.windows == [] and result.rejected_days["chaturmas"] >= 25


def test_bad_arguments():
    with pytest.raises(ValueError):
        find_muhurta("vehicle", date(2026, 2, 1), date(2026, 1, 1), *PUNE)


@pytest.mark.parametrize("kind", ["marriage", "griha_pravesh"])
def test_ast2_1_no_marriage_or_house_entry_in_pausha_or_chaitra(kind):
    for start, end in ((date(2027, 1, 8), date(2027, 2, 5)), (date(2027, 4, 8), date(2027, 5, 5))):
        result = find_muhurta(kind, start, end, *PUNE, utc_offset_minutes=330, limit=400)
        assert result.windows == [] and result.rejected_days["month"] >= 20
    # an allowed month (Vaishakha 2027) still gives windows
    assert find_muhurta(kind, date(2027, 5, 7), date(2027, 6, 4), *PUNE, utc_offset_minutes=330).windows


def test_ast2_1_month_lists_are_per_kind():
    assert "ashadha" in kind_rule("marriage").months and "ashadha" not in kind_rule("griha_pravesh").months
    assert {"shravana", "kartika"} <= kind_rule("griha_pravesh_renovation").months
    assert kind_rule("vehicle").months is None


def test_v8_entry_into_a_rebuilt_house_follows_its_own_verse():
    """Muhurta Chintamani, griha pravesha 2: more stars and months, and Guru or Shukra may be combust."""
    new, old = kind_rule("griha_pravesh"), kind_rule("griha_pravesh_renovation")
    assert old.nakshatras - new.nakshatras == {"shatabhisha", "pushya", "swati", "dhanishta"}
    assert old.combustion_allowed and not new.combustion_allowed
    result = find_muhurta("griha_pravesh_renovation", date(2027, 1, 1), date(2027, 12, 31), *PUNE, limit=400)
    assert result.windows and "guru_shukra_asta" not in result.rejected_days
    assert "punarvasu" not in kind_rule("bhoomi_puja").nakshatras  # V9: in neither Dharmasindhu nor Chintamani
