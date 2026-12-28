"""C4.7: the person's values from another provider beside ours, with the likely reason of a difference."""

from engine.complete.context import ChapterContext
from engine.constants import VIMSHOTTARI
from engine.ephemeris import get_ephemeris
from engine.positions import NAK, body_positions, separation

AYANAMSAS = ("lahiri", "kp", "raman", "true_chitra")
YEAR_DAYS = (365.25, 365.2425, 360.0)
MONTH, YEAR = 30, 365.25


def _balance(moon: float, year_days: float) -> tuple[str, float]:
    """(first Mahadasha lord, days of it left at birth)."""
    nak = moon % 360 / NAK
    lord, years = VIMSHOTTARI[int(nak) % 9]
    return lord, (1 - (nak - int(nak))) * years * year_days


def compare(cx: ChapterContext) -> list[dict]:
    """[{field: lagna | moon_nakshatra | dasha_balance, ours, theirs, match, reason}]; only the fields given.
    `reason`: "ayanamsa:<id>", "year_length:<days>" or "unexplained" (check the birth time and place)."""
    given = cx.inputs.compare
    if given is None:
        return []
    chart, cfg, eph = cx.chart, cx.cfg["compare"], get_ephemeris()
    jd, settings = chart.time.jd_ut, chart.settings
    others = [a for a in AYANAMSAS if a != settings.ayanamsa]

    def moon(ayanamsa: str) -> float:
        return body_positions(jd, settings.model_copy(update={"ayanamsa": ayanamsa}))["moon"].longitude

    out = []

    def row(field: str, ours, theirs, match: bool, explains) -> None:
        reason = None if match else next((why for why, fits in explains if fits()), "unexplained")
        out.append({"field": field, "ours": ours, "theirs": theirs, "match": match, "reason": reason})

    if cx.timed and given.lagna_sign is not None and given.lagna_degree is not None:
        theirs = given.lagna_sign * 30 + given.lagna_degree

        def near(lon: float) -> bool:
            return separation(lon, theirs) <= cfg["lagna_degrees"]

        row("lagna", round(chart.lagna.longitude, 2), round(theirs, 2), near(chart.lagna.longitude),
            [(f"ayanamsa:{a}", lambda a=a: near(eph.angles(jd, chart.birth.latitude, chart.birth.longitude, a)[0]))
             for a in others])  # fmt: skip
    if given.moon_nakshatra is not None:
        row("moon_nakshatra", chart.planets["moon"].nakshatra, given.moon_nakshatra,
            chart.planets["moon"].nakshatra == given.moon_nakshatra,
            [(f"ayanamsa:{a}", lambda a=a: int(moon(a) / NAK) == given.moon_nakshatra) for a in others])  # fmt: skip
    if given.balance_lord:
        days = given.balance_years * YEAR + given.balance_months * MONTH + given.balance_days

        def fits(longitude: float, year_days: float) -> bool:
            lord, left = _balance(longitude, year_days)
            return lord == given.balance_lord and abs(left - days) <= cfg["balance_days"] + MONTH / 6

        lord, left = _balance(chart.planets["moon"].longitude, settings.dasha_year_days)
        explains = [(f"year_length:{y}", lambda y=y: fits(chart.planets["moon"].longitude, y))
                    for y in YEAR_DAYS if y != settings.dasha_year_days]  # fmt: skip
        explains += [(f"ayanamsa:{a}", lambda a=a: fits(moon(a), settings.dasha_year_days)) for a in others]
        row("dasha_balance", {"lord": lord, "days": round(left)}, {"lord": given.balance_lord, "days": round(days)},
            fits(chart.planets["moon"].longitude, settings.dasha_year_days), explains)  # fmt: skip
    return out
