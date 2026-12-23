"""Yogini dasha and Jaimini Char dasha.

`basis` strings name the source only; they are not for user-facing reports.
"""

from datetime import date, timedelta

from engine.constants import EXALTATION, NODE_EXALTATION, SIGN_LORDS, SIGNS
from engine.models import Chart, DashaPeriod
from engine.positions import NAK
from engine.timezones import jd_to_datetime

BASIS = {
    "yogini": "BPHS tradition: Yogini dasha of thirty-six years from the Moon's nakshatra",
    "yogini_antar": "Widely published standard method: sub-periods in proportion, starting with the period's own",
    "char_order": "Jaimini tradition, widely published K. N. Rao method: direction from the ninth sign",
    "char_years": "Jaimini tradition, widely published K. N. Rao method: count from the sign to its lord, less one",
    "char_antar": "Jaimini tradition, widely published K. N. Rao method: twelve equal parts, own sign last",
}

# name, planet, years: the order of the eight Yoginis.
YOGINIS = [
    ("mangala", "moon", 1), ("pingala", "sun", 2), ("dhanya", "jupiter", 3), ("bhramari", "mars", 4),
    ("bhadrika", "mercury", 5), ("ulka", "saturn", 6), ("siddha", "venus", 7), ("sankata", "rahu", 8),
]  # fmt: skip
YOGINI_CYCLE = 36
# Signs counted forwards (odd-footed); the other six are counted backwards.
DIRECT_SIGNS = frozenset({0, 1, 2, 6, 7, 8})
# Signs with two lords.
CO_LORDS = {7: ("mars", "ketu"), 10: ("saturn", "rahu")}


def _day(chart: Chart):
    def day(jd: float) -> date:
        return (jd_to_datetime(jd) + timedelta(minutes=chart.time.utc_offset_minutes)).date()

    return day


def yogini_start(nakshatra: int) -> int:
    """Index of the first Yogini: (nakshatra number + 3) by eight, a remainder of 0 being Sankata."""
    return (nakshatra + 1 + 3 - 1) % 8


def yogini_dasha(chart: Chart, cycles: int = 4) -> list[DashaPeriod]:
    """Periods with antardashas; `lord` is the Yogini (see YOGINIS for her planet). The first starts before birth."""
    day, year_days = _day(chart), chart.settings.dasha_year_days
    nak = chart.planets["moon"].longitude / NAK
    first = yogini_start(int(nak))
    cursor = chart.time.jd_ut - (nak - int(nak)) * YOGINIS[first][2] * year_days
    out = []
    for k in range(8 * cycles):
        name, _, years = YOGINIS[(first + k) % 8]
        children, at = [], cursor
        for j in range(8):
            sub, _, sub_years = YOGINIS[(first + k + j) % 8]
            end = at + years * sub_years / YOGINI_CYCLE * year_days
            children.append(DashaPeriod(lord=sub, start=day(at), end=day(end)))
            at = end
        out.append(DashaPeriod(lord=name, start=day(cursor), end=day(cursor + years * year_days), children=children))
        cursor += years * year_days
    return out


def _count(sign: int, to: int) -> int:
    """Places from the sign to another, both ends counted, in the sign's own direction."""
    return ((to - sign) if sign in DIRECT_SIGNS else (sign - to)) % 12 + 1


def _exaltation(planet: str) -> int:
    return NODE_EXALTATION[planet] if planet in NODE_EXALTATION else EXALTATION[planet][0]


def _years_to(sign: int, lord: str, signs: dict[str, int]) -> int:
    at = signs[lord]
    years = _count(sign, at) - 1 or 12  # lord in its own sign: twelve years
    if at != sign:
        if at == _exaltation(lord):
            years += 1
        elif at == (_exaltation(lord) + 6) % 12:
            years -= 1
    return max(years, 1)


def char_years(sign: int, signs: dict[str, int]) -> int:
    """`signs` holds the sign of all nine planets."""
    if sign not in CO_LORDS:
        return _years_to(sign, SIGN_LORDS[sign], signs)
    pair = CO_LORDS[sign]
    away = [p for p in pair if signs[p] != sign]
    if not away:
        return 12
    if len(away) == 1:
        return _years_to(sign, away[0], signs)

    def strength(planet: str) -> tuple[int, int]:  # more planets with it, then the longer period
        company = sum(1 for p, s in signs.items() if s == signs[planet] and p != planet)
        return company, _years_to(sign, planet, signs)

    return _years_to(sign, max(away, key=strength), signs)


def char_sequence(lagna: int) -> list[int]:
    step = 1 if (lagna + 8) % 12 in DIRECT_SIGNS else -1
    return [(lagna + step * i) % 12 for i in range(12)]


def char_dasha(chart: Chart, cycles: int = 2) -> list[DashaPeriod]:
    """Sign periods from birth, with antardashas; `lord` is the sign id."""
    day, year_days = _day(chart), chart.settings.dasha_year_days
    signs = {name: p.sign for name, p in chart.planets.items()}
    order = char_sequence(chart.lagna.sign)
    step = 1 if order[1] == (order[0] + 1) % 12 else -1
    out, cursor = [], chart.time.jd_ut
    for sign in order * cycles:
        years = char_years(sign, signs)
        part = years * year_days / 12
        children = [
            DashaPeriod(
                lord=SIGNS[(sign + step * j) % 12], start=day(cursor + (j - 1) * part), end=day(cursor + j * part)
            )
            for j in range(1, 13)
        ]
        out.append(
            DashaPeriod(lord=SIGNS[sign], start=day(cursor), end=day(cursor + years * year_days), children=children)
        )
        cursor += years * year_days
    return out


def running(periods: list[DashaPeriod], day: date) -> list[DashaPeriod]:
    """The period and sub-period running on a day."""
    out: list[DashaPeriod] = []
    while found := next((p for p in periods if p.start <= day < p.end), None):
        out.append(found)
        periods = found.children
    return out
