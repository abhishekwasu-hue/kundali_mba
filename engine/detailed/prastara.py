"""Prastara ashtakavarga and the reductions, BPHS ch. 66-69 (Santhanam).

Contributors are the seven planets and the lagna. ch. 67 trikona shodhana: the least of the three signs of a trine is
taken from each (nothing if one of them is zero). ch. 68 ekadhipatya shodhana on the two signs of one lord, occupied
meaning by one of the seven planets: nothing if either is zero or both are occupied; both empty: both get the smaller,
equal ones become zero; one occupied: a larger empty one is made equal to the occupied one (the Sanskrit of v. 3-5 and
Phaladeepika ch. 24), otherwise zero. ch. 69 pinda with the Rasimana and Grahamana multipliers; Virgo 5, as in the
Sanskrit.
"""

from engine.constants import ASHTAKAVARGA, SEVEN

CONTRIBUTORS = SEVEN + ["lagna"]
RASI_MULTIPLIER = (7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12)
GRAHA_MULTIPLIER = {"sun": 5, "moon": 5, "mars": 8, "mercury": 5, "jupiter": 10, "venus": 7, "saturn": 5}
OWNED_PAIRS = ((0, 7), (1, 6), (2, 5), (8, 11), (9, 10))  # Mars, Venus, Mercury, Jupiter, Saturn


def _signs(chart) -> dict[str, int]:
    # the lagna of the existing BAV: the first house's sign (the Moon sign when the birth time is unknown)
    return {**{p: chart.planets[p].sign for p in SEVEN}, "lagna": chart.houses[0].sign}


def prastara(chart) -> dict[str, dict[str, list[int]]]:
    """{planet: {contributor: [0 or 1 per sign]}}; the column sums are the existing BAV."""
    signs = _signs(chart)
    out: dict[str, dict[str, list[int]]] = {}
    for planet, contributors in ASHTAKAVARGA.items():
        rows = {}
        for who in CONTRIBUTORS:
            places = {(signs[who] + place - 1) % 12 for place in contributors[who]}
            rows[who] = [int(s in places) for s in range(12)]
        out[planet] = rows
    return out


def trikona(bindus: list[int]) -> list[int]:
    out = list(bindus)
    for first in range(4):
        trine = (first, first + 4, first + 8)
        least = min(bindus[s] for s in trine)
        for s in trine:
            out[s] = bindus[s] - least
    return out


def ekadhipatya(bindus: list[int], occupied: set[int]) -> list[int]:
    out = list(bindus)
    for a, b in OWNED_PAIRS:
        x, y = bindus[a], bindus[b]
        if not x or not y or (a in occupied and b in occupied):
            continue
        if a not in occupied and b not in occupied:
            out[a] = out[b] = 0 if x == y else min(x, y)
            continue
        full, empty = (a, b) if a in occupied else (b, a)
        out[empty] = bindus[full] if bindus[empty] > bindus[full] else 0
    return out


def shodhana(chart) -> dict[str, dict]:
    """{planet: {trikona: [12], ekadhipatya: [12], rasi_pinda, graha_pinda, pinda}}, by sign."""
    signs = _signs(chart)
    occupied = {signs[p] for p in SEVEN}
    out = {}
    for planet, bindus in chart.bav.items():
        first = trikona(bindus)
        second = ekadhipatya(first, occupied)
        rasi = sum(v * m for v, m in zip(second, RASI_MULTIPLIER, strict=True))
        graha = sum(second[signs[p]] * GRAHA_MULTIPLIER[p] for p in SEVEN)
        out[planet] = {
            "trikona": first, "ekadhipatya": second,
            "rasi_pinda": rasi, "graha_pinda": graha, "pinda": rasi + graha,
        }  # fmt: skip
    return out
