from datetime import date

import pytest

from backend.findings import build
from engine import BirthInput, compute_chart
from engine.transits import compute_transits

TODAY = date(2026, 12, 22)
BIRTHS = [
    ("1989-03-23", "07:45", 18.5204, 73.8567, "exact"),
    ("1974-05-18", "08:05", 26.9124, 75.7873, "exact"),
    ("2001-01-09", "05:50", 40.7128, -74.0060, "unknown"),
    ("1943-01-23", "13:25", 22.5726, 88.3639, "approximate_15min"),
    ("2009-07-22", "06:25", 25.5941, 85.1376, "exact"),
]


def make_case(row):
    day, clock, lat, lon, accuracy = row
    chart = compute_chart(
        BirthInput(birth_date=day, birth_time=clock, latitude=lat, longitude=lon, time_accuracy=accuracy)
    )
    transits = compute_transits(chart, TODAY)
    return chart, transits, build(chart, transits)


@pytest.fixture(scope="session")
def cases():
    return [make_case(row) for row in BIRTHS]
