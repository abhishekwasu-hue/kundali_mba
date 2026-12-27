"""Graha drishti values in virupas (60 = full), BPHS ch. 26 v. 2-12 (Santhanam).

The value function is the Shadbala one (engine.shadbala.sputa_drishti). Only the seven planets cast it (the text
gives the nodes none); Rahu and Ketu can receive it. A house is represented by its Sripati bhava madhya.
"""

from engine.constants import PLANETS, SEVEN
from engine.shadbala import sputa_drishti


def drishti(chart) -> dict:
    """{"planets": {aspecting: {aspected: value}}, "houses": {aspecting: [value on house 1..12]}}."""
    at = {p: chart.planets[p].longitude for p in PLANETS}
    return {
        "planets": {p: {q: sputa_drishti(at[q] - at[p], p) for q in PLANETS if q != p} for p in SEVEN},
        "houses": {p: [sputa_drishti(cusp - at[p], p) for cusp in chart.chalit.midpoints] for p in SEVEN},
    }
