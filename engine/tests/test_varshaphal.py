from datetime import date, time, timedelta

import pytest

from engine.chart import compute_chart
from engine.models import BirthInput
from engine.varshaphal import HADDA, aspects_sign, mudda_dasha, mudda_lord, pancha_vargiya, varshaphal

BIRTH = BirthInput(birth_date=date(1990, 8, 15), birth_time=time(10, 30), latitude=18.52, longitude=73.86)


@pytest.fixture(scope="module")
def natal():
    return compute_chart(BIRTH)


def test_hadda_table_covers_each_sign_with_five_planets():
    for row in HADDA:
        assert row[-1][1] == 30 and len({p for p, _ in row}) == 5


def test_year_zero_is_the_birth_itself(natal):
    v = varshaphal(natal, 1990)
    assert abs(v.start_jd - natal.time.jd_ut) < 1e-5
    assert v.muntha_sign == natal.lagna.sign and v.muntha_house == 1
    assert v.mudda[0].lord == mudda_lord(natal.planets["moon"].nakshatra, 0)


def test_solar_return_and_muntha(natal):
    v = varshaphal(natal, 2026)
    assert v.chart.planets["sun"].longitude == pytest.approx(natal.planets["sun"].longitude, abs=1e-4)
    assert 365.2 < v.end_jd - v.start_jd < 365.3
    assert v.completed_years == 36 and v.muntha_sign == natal.lagna.sign  # 36 is three full rounds
    assert abs((v.chart.birth.birth_date - date(2026, 8, 15)).days) <= 2
    assert v.year_lord in [c.planet for c in v.claimants] or v.year_lord == v.muntha_lord
    assert v.mudda[0].start == v.chart.birth.birth_date
    assert abs(v.mudda[-1].end - (v.mudda[0].start + timedelta(days=365))) <= timedelta(days=1)


def test_mudda_order():
    # At birth it is the Vimshottari lord of the nakshatra: Ashwini Ketu, Krittika Sun; then one step a year.
    assert [mudda_lord(0, 0), mudda_lord(2, 0), mudda_lord(2, 1)] == ["ketu", "sun", "moon"]
    periods = mudda_dasha("sun", 2461000.0, 2461360.0, 330)
    assert [(p.end - p.start).days for p in periods][:3] == [18, 30, 21]


def test_strength_and_aspect():
    # Sun at deep exaltation, 10 Aries: sign of a friend (22.5), 20, Venus hadda (enemy, 3.75),
    # second drekkana Leo, its own (10), navamsa Cancer (friend, 3.75).
    assert pancha_vargiya("sun", 10.0) == pytest.approx((22.5 + 20 + 3.75 + 10 + 3.75) / 4)
    assert aspects_sign(0, 6) and not aspects_sign(0, 5)


def test_year_before_birth(natal):
    with pytest.raises(ValueError):
        varshaphal(natal, 1989)
