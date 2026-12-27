"""Sade Sati and Ashtama Shani from birth to age 100 (change order 14, D1.11 and D2.7). Saturn over the 12th, 1st
and 2nd and the 8th from the Moon (Phaladeepika ch. 26); Saturn's own bindus per sign from BPHS ch. 66."""

from datetime import date

from engine.models import Chart
from engine.transits import saturn_lifetime

SPAN_YEARS = 100


def _age(birth: date, day: date) -> float:
    return round(max(0.0, (day - birth).days / 365.25), 1)


def saturn_table(chart: Chart) -> dict:
    """{"episodes": [{kind, start, end, age_start, age_end, stays: [{phase, sign, start, end, bav, returned}]}],
    "bav": [Saturn's bindus, Aries first], "moon_sign": int, "complete": bool}. Dates are local dates at the birth
    place's offset. `returned` marks a stay whose phase Saturn had already been in during the same episode."""
    episodes, complete = saturn_lifetime(chart, SPAN_YEARS)
    moon, bav = chart.moon_sign, chart.bav["saturn"]
    birth = chart.birth.birth_date
    out = []
    for e in episodes:
        seen: set[int] = set()
        stays = []
        for s in e.stays:
            place = {1: 12, 2: 1, 3: 2}[s.phase] if e.kind == "sade_sati" else 8
            sign = (moon + place - 1) % 12
            stays.append(
                {"phase": s.phase, "sign": sign, "start": s.start, "end": s.end, "bav": bav[sign],
                 "returned": s.phase in seen}
            )  # fmt: skip
            seen.add(s.phase)
        out.append(
            {"kind": e.kind, "start": e.start, "end": e.end, "age_start": _age(birth, e.start),
             "age_end": _age(birth, e.end), "stays": stays}
        )  # fmt: skip
    return {"episodes": out, "bav": list(bav), "moon_sign": moon, "complete": complete}


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = ("c.saturn.sade_sati", "c.saturn.ashtama_shani")
