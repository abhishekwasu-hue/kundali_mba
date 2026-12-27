"""Today's transits and the next twelve months of ingresses (change order 14, D1.12).

Favourable places from the natal Moon and their vedha (obstruction) places are Phaladeepika ch. 26 v. 2-8. Each vedha
place is paired with one favourable place; a planet standing there cancels the good result. The stated exceptions are
Saturn for the Sun, the Sun for Saturn, Mercury for the Moon and the Moon for Mercury. The text gives no vedha places
for Rahu and Ketu, whose favourable places v. 2 gives as the Sun's."""

from datetime import UTC, date, datetime, time, timedelta

from engine.constants import PLANETS
from engine.models import Chart
from engine.positions import body_positions, point
from engine.transits import timeline

SOURCE = "Phaladeepika ch. 26 v. 2-8"
INGRESS_DAYS = 365
# planet -> {favourable place from the Moon: its vedha place}
VEDHA = {
    "sun": {11: 5, 3: 9, 10: 4, 6: 12},
    "moon": {7: 2, 1: 5, 6: 12, 11: 8, 10: 4, 3: 9},
    "mars": {3: 12, 11: 5, 6: 9},
    "mercury": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12},
    "jupiter": {2: 12, 11: 8, 9: 10, 5: 4, 7: 3},
    "venus": {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 12: 6, 11: 3},
    "saturn": {3: 12, 11: 5, 6: 9},
}
# v. 2: Rahu and Ketu are good where the Sun is; no vedha places are stated for them
NODE_PLACES = (3, 6, 10, 11)
EXEMPT = {"sun": "saturn", "saturn": "sun", "moon": "mercury", "mercury": "moon"}


def vedha(planet: str, house_from_moon: int, houses: dict[str, int]) -> tuple[bool, int | None, list[str]]:
    """(favourable place, its vedha place, planets obstructing it). `houses`: transit house from the Moon."""
    place = VEDHA.get(planet, {}).get(house_from_moon)
    if place is None:
        return False, None, []
    by = [p for p in PLANETS if p != planet and p != EXEMPT.get(planet) and houses[p] == place]
    return True, place, by


def gochara(chart: Chart, as_of: date | None = None) -> dict:
    """{"as_of", "planets": [{id, sign, degree, retrograde, house_lagna (None without a birth time), house_moon, bav
    (None for the nodes), favourable, vedha_house, vedha_by}], "ingresses": [{planet, date,
    sign, degree}] in date order, every planet but the Moon, `as_of` to a year ahead}. Positions are for local noon
    at the birth place's offset."""
    today = as_of or (datetime.now(UTC) + timedelta(minutes=chart.time.utc_offset_minutes)).date()
    noon = datetime.combine(today, time(12)) - timedelta(minutes=chart.time.utc_offset_minutes)
    jd = noon.toordinal() + 1721424.5 + (noon.hour + noon.minute / 60) / 24
    positions = body_positions(jd, chart.settings)
    signs = {p: int(positions[p].longitude // 30) for p in PLANETS}
    from_moon = {p: (s - chart.moon_sign) % 12 + 1 for p, s in signs.items()}
    rows = []
    for name in PLANETS:
        good, place, by = vedha(name, from_moon[name], from_moon)
        data = point(positions[name].longitude)
        rows.append(
            {
                "id": name,
                "sign": signs[name],
                "degree": data["degree"],
                "retrograde": positions[name].speed < 0,
                "house_lagna": None if chart.time_dependent else (signs[name] - chart.lagna.sign) % 12 + 1,
                "house_moon": from_moon[name],
                "bav": chart.bav[name][signs[name]] if name in chart.bav else None,
                "favourable": good if name in VEDHA else from_moon[name] in NODE_PLACES,
                "vedha_house": place,
                "vedha_by": by,
            }
        )
    end = today + timedelta(days=INGRESS_DAYS)
    _, events, _ = timeline(chart, today)
    ingresses = [
        {"planet": e.planet, "date": e.date, "sign": e.sign, "degree": e.degree}
        for e in events
        if e.kind == "ingress" and e.date <= end
    ]
    return {"as_of": today, "planets": rows, "ingresses": ingresses}


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = tuple(f"c.transit.{p}.{k}" for p in PLANETS for k in ("unfavourable", "vedha"))
