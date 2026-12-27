"""S6: one row per year from the report date, with the dashas, Jupiter and Saturn, their contacts and a key theme."""

from engine.depth.conditions import lord
from engine.depth.context import Context
from engine.depth.ingress import stays
from engine.positions import aspected_signs

SADE_SATI = {12: 1, 1: 2, 2: 3}
# weights of the key theme: what brings a house forward in a year
THEME = {"md_lord": 1.0, "ad_lord": 2.0, "jupiter": 1.5, "saturn": 1.0, "both": 1.0}


def _field(window, name, default=None):
    return window.get(name, default) if isinstance(window, dict) else getattr(window, name, default)


def _theme(ctx: Context, dashas: list, transits: dict, start, end) -> list[dict]:
    chart = ctx.chart
    score: dict[int, float] = {}
    why: dict[int, list[str]] = {}

    def add(house: int, weight: float, condition: str) -> None:
        score[house] = score.get(house, 0) + weight
        if condition not in why.setdefault(house, []):
            why[house].append(condition)

    def share(a, b) -> float:
        return max(0, (min(b, end) - max(a, start)).days) / max(1, (end - start).days)

    for m, a in dashas:
        for role, name in (("md_lord", m.lord), ("ad_lord", a.lord)):
            p = chart.planets[name]
            for house in {p.house, *p.lord_of}:
                add(house, THEME[role] * share(a.start, a.end), f"c.year.{role}.{name}.house.{house}")
    touched = {}
    for planet, rows in transits.items():
        touched[planet] = set()
        for s in rows:
            house = s["house_from_lagna"]
            weight = share(s["start"], s["end"])
            add(house, THEME[planet] * weight, f"c.year.{planet}.house.{house}")
            if weight:
                touched[planet] |= {(x - chart.houses[0].sign) % 12 + 1
                                    for x in (s["sign"], *aspected_signs(planet, s["sign"]))}  # fmt: skip
    for house in touched["jupiter"] & touched["saturn"]:
        add(house, THEME["both"], f"c.year.double_transit.house.{house}")
    best = sorted(score, key=lambda h: (-score[h], h))[:2]
    return [{"house": h, "score": round(score[h], 3), "condition_ids": why[h]} for h in best]


def years(ctx: Context, windows=()) -> list[dict]:
    chart, cfg = ctx.chart, ctx.cfg
    n = cfg["timeline_years"]
    horizon = ctx.add_years(ctx.as_of, n)
    args = (chart.settings.ayanamsa, chart.time.utc_offset_minutes)
    signs = {p: stays(p, ctx.as_of, horizon, *args) for p in ("jupiter", "saturn")}
    lagna_sign, moon_sign = chart.houses[0].sign, chart.moon_sign
    out = []
    for k in range(n):
        start, end = ctx.add_years(ctx.as_of, k), ctx.add_years(ctx.as_of, k + 1)
        dashas = list(ctx.antardashas_between(start, end))
        points = {"moon": moon_sign}
        if not chart.time_dependent:
            points["lagna"] = lagna_sign
            points["lagna_lord"] = chart.planets[lord(chart, 1)].sign
        for m, a in dashas:
            points.setdefault(f"md_lord.{m.lord}", chart.planets[m.lord].sign)
            points.setdefault(f"ad_lord.{a.lord}", chart.planets[a.lord].sign)
        transits, contacts, phases, ids = {}, [], [], []
        for planet, periods in signs.items():
            transits[planet] = []
            for s in periods:
                if not (s.end > start and s.start < end):
                    continue
                from_moon = (s.sign - moon_sign) % 12 + 1
                row = {"sign": s.sign, "start": s.start, "end": s.end,
                       "house_from_lagna": (s.sign - lagna_sign) % 12 + 1,
                       "house_from_moon": from_moon, "bav": chart.bav[planet][s.sign],
                       "enters_this_year": s.start >= start}  # fmt: skip
                transits[planet].append(row)
                ids += [f"c.year.{planet}.from_moon.{from_moon}", f"c.year.{planet}.bav.{row['bav']}"]
                for name, sign in points.items():
                    kind = ("conjunct" if s.sign == sign else
                            "aspect" if sign in aspected_signs(planet, s.sign) else None)  # fmt: skip
                    if kind and s.sign == chart.planets[planet].sign == sign and name.endswith(planet):
                        kind = "return"
                    if kind:
                        contacts.append({"planet": planet, "point": name, "kind": kind, "start": s.start, "end": s.end,
                                         "condition_id": f"c.year.{planet}.{kind}.{name}"})  # fmt: skip
                if s.sign == chart.planets[planet].sign:
                    contacts.append({"planet": planet, "point": planet, "kind": "return", "start": s.start,
                                     "end": s.end, "condition_id": f"c.year.{planet}.return"})  # fmt: skip
                if planet == "saturn":
                    kinds = []
                    if from_moon in SADE_SATI:
                        kinds.append(("sade_sati", SADE_SATI[from_moon]))
                    if from_moon == 8:
                        kinds.append(("ashtama", 1))
                    if from_moon in cfg["kantaka_houses"]:
                        kinds.append(("kantaka", cfg["kantaka_houses"].index(from_moon) + 1))
                    for kind, phase in kinds:
                        phases.append({"kind": kind, "phase": phase, "start": s.start, "end": s.end,
                                       "condition_id": f"c.year.saturn.{kind}.{phase}"})  # fmt: skip
        contacts = list({(c["condition_id"], c["start"]): c for c in contacts}.values())
        active = [
            {"subject": _field(w, "subject"), "kind": _field(w, "kind", _field(w, "tone")),
             "start": _field(w, "start"), "end": _field(w, "end")}
            for w in windows
            if _field(w, "end") > start and _field(w, "start") < end
        ]  # fmt: skip
        theme = _theme(ctx, dashas, transits, start, end)
        ids += [c["condition_id"] for c in contacts] + [p["condition_id"] for p in phases]
        ids += [c for t in theme for c in t["condition_ids"]]
        out.append(
            {
                "year": k + 1,
                "start": start,
                "end": end,
                "dashas": [{"md": m.lord, "ad": a.lord, "start": a.start, "end": a.end,
                            "changes_this_year": a.start >= start} for m, a in dashas],  # fmt: skip
                **transits,
                "saturn_phases": phases,
                "contacts": contacts,
                "windows": active,
                "key_theme": theme,
                "condition_ids": list(dict.fromkeys(ids)),
                "rule_ids": [],
            }
        )
    return out


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
_PLANETS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
_POINTS = ("moon", "lagna", "lagna_lord", *(f"{k}_lord.{p}" for k in ("md", "ad") for p in _PLANETS))
FACTOR_IDS = tuple(
    [f"c.year.saturn.sade_sati.{n}" for n in (1, 2, 3)]
    + ["c.year.saturn.ashtama.1", *(f"c.year.saturn.kantaka.{n}" for n in (1, 2, 3))]
    + [f"c.year.{p}.{k}.{t}" for p in ("saturn", "rahu", "ketu") for k in ("conjunct", "aspect") for t in _POINTS]
)  # fmt: skip
