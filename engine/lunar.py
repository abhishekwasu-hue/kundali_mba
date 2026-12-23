"""Tithi boundaries over a long span, and the lunar month each tithi belongs to.

Months are named by the amanta rule: the sidereal sign of the Sun at the new moon that opens the month (Sun in Pisces
opens Chaitra). A month with no solar ingress is adhik and carries the name of the one after it. A month with two
ingresses is kshaya: it carries its own name and the next one, so that neither name's observances are lost.
"""

from typing import Literal, NamedTuple

import numpy as np

from engine.ephemeris import get_ephemeris

MONTHS = [
    "chaitra", "vaishakha", "jyeshtha", "ashadha", "shravana", "bhadrapada",
    "ashwina", "kartika", "margashirsha", "pausha", "magha", "phalguna",
]  # fmt: skip
MonthSystem = Literal["amanta", "purnimanta"]
MONTH_BASIS = "Widely published standard method: amanta month named by the Sun's sign at the opening new moon"


class Tithi(NamedTuple):
    number: int  # 1..30, 30 = amavasya
    start: float  # JD (UT)
    end: float
    month: int  # amanta, 0 = chaitra
    adhik: bool
    also: int | None = None  # the second month name of a kshaya month


def _elongation(jds, ayanamsa: str) -> np.ndarray:
    eph = get_ephemeris()
    moon = np.array(eph.longitudes(jds, "moon", ayanamsa))
    return (moon - np.array(eph.longitudes(jds, "sun", ayanamsa))) % 360


def tithi_span(first_jd: float, last_jd: float, ayanamsa: str = "lahiri") -> list[Tithi]:
    """Every tithi touching the span, with its amanta month."""
    # A month and a half of margin so that the first and last months are whole.
    grid = np.arange(first_jd - 45, last_jd + 75, 0.25)
    angle = np.degrees(np.unwrap(np.radians(_elongation(grid, ayanamsa))))
    targets = np.arange(np.ceil(angle[0] / 12), np.floor(angle[-1] / 12) + 1) * 12
    edges = np.interp(targets, angle, grid)
    for _ in range(2):  # Newton steps with the local rate
        gap = (targets - _elongation(edges, ayanamsa) + 180) % 360 - 180
        edges = edges + gap / np.interp(edges, grid[:-1] + 0.125, np.diff(angle) / 0.25)
    numbers = (np.round(targets[:-1] / 12).astype(int) % 30) + 1  # the tithi that starts at each edge
    moons = [float(edges[i]) for i in range(len(numbers)) if numbers[i] == 1]
    signs = [int(x // 30) for x in get_ephemeris().longitudes(moons, "sun", ayanamsa)]
    out, k = [], -1
    for i, number in enumerate(numbers):
        if number == 1:
            k += 1
        if k < 0 or k + 1 >= len(moons):
            continue
        start, end = float(edges[i]), float(edges[i + 1])
        if end < first_jd or start > last_jd:
            continue
        also = (signs[k] + 2) % 12 if (signs[k + 1] - signs[k]) % 12 == 2 else None
        out.append(Tithi(int(number), start, end, (signs[k] + 1) % 12, signs[k] == signs[k + 1], also))
    return out


def month_name(month: int, adhik: bool, number: int, system: MonthSystem) -> str:
    """Purnimanta months start a fortnight earlier, so a dark half takes the next name (not in an adhik month)."""
    if system == "purnimanta" and number > 15 and not adhik:
        month = (month + 1) % 12
    return MONTHS[month]
