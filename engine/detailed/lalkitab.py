"""Lal Kitab chart, the engine part only (change order 14, D1.17). Pt. Roop Chand Joshi's text is in copyright to the
end of 2042 and none of it is here. The chart is the birth chart's houses read with fixed signs (the 1st house is
Aries, the 2nd Taurus and so on). What needs the owner's source pages (sleeping planets and houses, debts, the
year-by-age table, results and remedies) is returned as None and listed under "pending"."""

from datetime import date

from engine.constants import PLANETS
from engine.models import Chart

# The pakka ghar table as commonly published; not yet checked against the source pages (B505).
PAKKA_GHAR = {
    "sun": [1], "moon": [4], "mars": [3, 8], "mercury": [7], "jupiter": [2, 5, 9, 11, 12], "venus": [7],
    "saturn": [8, 10], "rahu": [12], "ketu": [6],
}  # fmt: skip
PENDING = ("sleeping_planets", "sleeping_houses", "rin", "varshphal", "results", "remedies")


def lalkitab(chart: Chart, as_of: date | None = None) -> dict | None:
    """{"planets": {planet: house}, "houses": {1..12: [planets]}, "empty_houses", "pakka_ghar", "in_pakka_ghar",
    "age" (running year of life at `as_of`), "sleeping", "rin", "varshphal" (None until the pages arrive), "pending"}.
    None without a birth time, since the houses need it."""
    if chart.time_dependent:
        return None
    planets = {p: chart.planets[p].house for p in PLANETS}
    houses = {h: [p for p in PLANETS if planets[p] == h] for h in range(1, 13)}
    age = None if as_of is None else int((as_of - chart.birth.birth_date).days // 365.25) + 1
    return {
        "planets": planets,
        "houses": houses,
        "empty_houses": [h for h, found in houses.items() if not found],
        "pakka_ghar": PAKKA_GHAR,
        "in_pakka_ghar": [p for p in PLANETS if planets[p] in PAKKA_GHAR[p]],
        "age": age,
        "sleeping": None,
        "rin": None,
        "varshphal": None,
        "pending": list(PENDING),
    }
