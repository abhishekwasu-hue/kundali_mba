"""Regression tests for the minor findings of the independent review (ASTRO-5, ASTRO-7)."""

from datetime import UTC, date, datetime, timedelta

import pytest

import engine.transits
from engine import compute_chart
from engine.daily import day_panchang
from engine.models import BirthInput
from engine.muhurta import day_windows


def _birth() -> BirthInput:
    return BirthInput(birth_date=date(1995, 1, 26), birth_time="05:45", latitude=21.15, longitude=79.09)


def test_astro5_abhijit_is_offered_across_the_noon_choghadiya_boundary():
    seen = 0
    for offset in range(120):
        p = day_panchang(date(2027, 1, 1) + timedelta(days=offset), 18.52, 73.86)
        for kind in ("travel", "vehicle", "business_start", "property"):
            windows, _ = day_windows(kind, p, [])
            for w in windows:
                if any(r.id == "abhijit" for r in w.reasons):
                    seen += 1
                    assert p.vara != "wednesday"
                    assert w.start >= p.abhijit.start - timedelta(seconds=1)
                    assert w.end <= p.abhijit.end + timedelta(seconds=1)
                    assert w.end - w.start >= timedelta(minutes=30)
            assert all(a.end <= b.start for a, b in zip(windows, windows[1:], strict=False))
    assert seen


@pytest.mark.parametrize("server_clock", ["2026-12-24T19:00:00", "2026-12-25T05:00:00"])
def test_astro7_today_is_the_date_in_india_not_on_the_server(monkeypatch, server_clock):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            utc = datetime.fromisoformat(server_clock).replace(tzinfo=UTC)
            return utc.astimezone(tz) if tz else utc.replace(tzinfo=None)

    monkeypatch.setattr(engine.transits, "datetime", Clock)
    assert engine.transits.compute_transits(compute_chart(_birth()), years_ahead=1).as_of == date(2026, 12, 25)
