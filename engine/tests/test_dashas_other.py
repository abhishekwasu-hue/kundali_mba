from datetime import date, time

import pytest

from engine.chart import compute_chart
from engine.constants import SIGNS
from engine.dashas_other import YOGINIS, char_dasha, char_sequence, char_years, running, yogini_dasha, yogini_start
from engine.models import BirthInput

BIRTH = BirthInput(birth_date=date(1990, 8, 15), birth_time=time(10, 30), latitude=18.52, longitude=73.86)


@pytest.fixture(scope="module")
def chart():
    return compute_chart(BIRTH)


def signs(**over):
    base = dict.fromkeys(["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"], 0)
    return base | over


def test_yogini_start():
    # Ashwini: (1 + 3) = 4th, Bhramari. Ardra (6th): 9 -> Mangala. Mrigashira (5th): 8 -> Sankata.
    assert [YOGINIS[yogini_start(n)][0] for n in (0, 5, 4)] == ["bhramari", "mangala", "sankata"]


def test_yogini_periods(chart):
    periods = yogini_dasha(chart)
    assert periods[0].start <= BIRTH.birth_date < periods[0].end
    assert (periods[8].start - periods[0].start).days == round(36 * 365.25)
    for p in periods:
        assert p.children[0].lord == p.lord and p.children[0].start == p.start and p.children[-1].end == p.end


def test_char_years():
    assert char_years(0, signs(mars=0)) == 12  # Aries lord at home
    assert char_years(0, signs(mars=3)) == 2  # 4th from Aries, debilitated in Cancer: 3 - 1
    assert char_years(0, signs(mars=9)) == 10  # 10th, exalted: 9 + 1
    assert char_years(3, signs(moon=1)) == 3  # Cancer counts backwards: 3rd sign, Moon exalted: 2 + 1
    assert char_years(7, signs(mars=7, ketu=7)) == 12
    assert char_years(7, signs(mars=7, ketu=9)) == 2  # only Ketu is away: Scorpio to Capricorn
    assert char_years(10, signs(saturn=11, rahu=2, sun=2)) == 8  # Rahu has company: 9th, backwards


def test_char_order():
    assert char_sequence(0)[:3] == [0, 1, 2]  # ninth from Aries is Sagittarius: forwards
    assert char_sequence(7)[:3] == [7, 6, 5]  # ninth from Scorpio is Cancer: backwards


def test_char_periods(chart):
    periods = char_dasha(chart)
    assert [p.lord for p in periods[:12]] == [SIGNS[s] for s in char_sequence(chart.lagna.sign)]
    assert periods[0].start == BIRTH.birth_date
    for p in periods:
        assert p.children[-1].lord == p.lord and p.children[-1].end == p.end
    assert [p.lord for p in running(periods, BIRTH.birth_date)][0] == periods[0].lord
