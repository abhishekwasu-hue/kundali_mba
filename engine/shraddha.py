"""Annual observances by lunar date (PROMPT 17 B1, B2): the shraddha tithi of an ancestor, the Pitru Paksha day,
Sarva Pitru Amavasya and the tithi birthday. Pure functions; `lunar.py` and `festivals.py` are only used.

The annual day is the tithi of the event in the same (nija) lunar month. A shraddha is observed on the day whose
Aparahna kala (the fourth of five equal parts of the daytime) the tithi covers; as for the period rules of
`festivals.py`, on two days the one it covers more is taken, and on neither the sunrise-to-sunrise day on which the
tithi begins. Both cases are flagged, so that the caller can say that the day is in doubt."""

from datetime import date, datetime, timedelta
from typing import NamedTuple

from engine.festivals import _Days, _observed
from engine.lunar import MONTHS, Tithi, tithi_span

APARAHNA = (0.6, 0.8)  # fractions of the daytime, sunrise to sunset
SHUKLA_PURNIMA, AMAVASYA = 15, 30
BHADRAPADA = MONTHS.index("bhadrapada")  # amanta: its dark half is the Pitru Paksha


class Observance(NamedTuple):
    date: date
    candidates: tuple[date, ...]  # two days when the choice is in doubt
    flags: tuple[str, ...]  # "two_days", "no_day", "adhik_month", "adhik_kept", "kshaya_month"
    tithi: int
    month: int  # amanta, 0 = chaitra


def days_of(latitude: float, longitude: float, utc_offset_minutes: float | None = None) -> _Days:
    return _Days(latitude, longitude, utc_offset_minutes)


def tithi_at(jd_ut: float, ayanamsa: str = "lahiri") -> Tithi:
    """The tithi running at an instant, with its amanta month."""
    return next(t for t in tithi_span(jd_ut - 2, jd_ut + 2, ayanamsa) if t.start <= jd_ut < t.end)


def amanta_month(month: int, number: int, system: str) -> int:
    """The amanta month of a month name given in `system` (a purnimanta dark half is named one month later)."""
    return (month - 1) % 12 if system == "purnimanta" and number > SHUKLA_PURNIMA else month


def _about(jd: float) -> date:
    return (datetime(2000, 1, 1) + timedelta(days=jd - 2451544.5)).date()


def _aparahna(days: _Days, tithi: Tithi) -> tuple[date, tuple[date, ...], tuple[str, ...]]:
    first = _about(tithi.start) - timedelta(days=2)
    around = [first + timedelta(days=k) for k in range(5)]
    covered = {}
    for day in around:
        rise, sset, _ = days.sun(day)
        length = sset - rise
        overlap = min(tithi.end, rise + APARAHNA[1] * length) - max(tithi.start, rise + APARAHNA[0] * length)
        if overlap > 0:
            covered[day] = overlap
    if covered:
        best = max(covered, key=covered.get)  # the first of equals
        if len(covered) == 1:
            return best, (best,), ()
        return best, tuple(sorted(covered)), ("two_days",)
    for day in around:
        rise, _, following = days.sun(day)
        if rise <= tithi.start < following:
            return day, (day, day + timedelta(days=1)), ("no_day",)
    return _about(tithi.start), (_about(tithi.start),), ("no_day",)


def next_observance(number: int, month: int, after: date, days: _Days, moment: str = "aparahna",
                    ayanamsa: str = "lahiri", death: date | None = None,
                    died_adhik: bool = False) -> Observance:  # fmt: skip
    """The first day on or after `after` of tithi `number` (1..30) of amanta `month`. `moment`: "aparahna" for a
    shraddha, "sunrise" for a birthday. An adhik month is passed over for the nija one, with the two exceptions of
    Dharmasindhu (third pariccheda): the first yearly shraddha after `death`, and, after a death in an adhik month
    (`died_adhik`), every year in which that same month is adhik again."""
    start = days.midnight(after)
    # a year with a thirteenth month is up to 385 days
    tithis = tithi_span(start - (40 if death else 3), start + 430, ayanamsa)
    adhik = kept = False
    for t in tithis:
        if t.number != number or month not in (t.month, t.also):
            continue
        own = bool(death) and t.adhik and (died_adhik or 200 < (_about(t.start) - death).days < 400)
        if t.adhik and not own:  # observed in the nija month which follows (docs/OPEN_QUESTIONS.md B903)
            adhik = _about(t.end) >= after
            continue
        if kept:  # this year's day stood in the adhik month just before
            kept = False
            continue
        if moment == "aparahna":
            day, candidates, flags = _aparahna(days, t)
        else:
            day, hit = _observed(days, t, moment)
            rise, sset, _ = days.sun(day)
            if hit and t.end - rise < (sset - rise) * 2 / 15:  # Dharmasindhu: more than two muhurtas after sunrise
                day -= timedelta(days=1)
            candidates, flags = (day,), () if hit else ("no_day",)
        if day < after:
            adhik, kept = False, own
            continue
        flags += ("adhik_kept",) if own else ()
        flags += ("adhik_month",) if adhik else ()
        flags += ("kshaya_month",) if t.also is not None else ()
        return Observance(day, candidates, flags, number, month)
    raise ValueError("no such tithi within the span")


def pitru_paksha_tithi(number: int) -> int:
    """The tithi of the Pitru Paksha for a death tithi of either paksha. Dharmasindhu (Mahalaya) moves a Purnima and a
    Chaturdashi death to Sarva Pitru Amavasya (docs/RESEARCH_ANSWERS_BOOKS.md B950); the Chaturdashi itself is for a
    violent death."""
    if number % 15 in (0, 14):
        return AMAVASYA
    return 15 + (number - 1) % 15 + 1
