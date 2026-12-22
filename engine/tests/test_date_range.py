"""Births across the whole supported range (1850-2149), and the Vimshottari cycle repeating after 120 years."""

from datetime import date, timedelta

import pytest

from engine import BirthInput, compute_chart
from engine.ephemeris import EphemerisRangeError


def chart(day: str, clock: str = "12:00"):
    return compute_chart(BirthInput(birth_date=day, birth_time=clock, latitude=18.52, longitude=73.86))


@pytest.mark.parametrize("day", ["1850-01-01", "1850-01-06", "1900-07-04", "1912-06-04", "2149-12-14", "2149-12-31"])
def test_births_inside_the_range_are_calculated(day):
    assert len(chart(day).dashas) == 9


@pytest.mark.parametrize("day", ["1700-01-01", "1848-12-31", "1849-12-31", "2150-01-01", "2150-01-23", "2300-05-05"])
def test_births_outside_the_range_raise_the_translatable_error(day):
    with pytest.raises(EphemerisRangeError) as error:
        chart(day)
    assert error.value.code == "date_out_of_range"


@pytest.mark.parametrize("day", ["1850-01-01", "1900-07-04", "1912-06-04"])
def test_dasha_continues_into_the_next_cycle(day):
    c = chart(day)
    first, timeline = c.dashas, c.timeline
    assert first[-1].end < date(2036, 12, 22)  # over, or ending within the 10 years a report shows (1912: Feb 2027)
    assert [p.lord for p in timeline[9:18]] == [p.lord for p in first]
    assert timeline[9].start == first[-1].end
    assert all(a.end == b.start for a, b in zip(timeline, timeline[1:], strict=False))
    assert timeline[9].end - timeline[9].start == pytest.approx(
        first[0].end - first[0].start, abs=timedelta(days=1)
    )
    for day_after in (date(2028, 1, 1), date(2036, 1, 1)):
        running = c.running_dasha(day_after)
        assert len(running) == 3 and running[0].start >= first[-1].end
