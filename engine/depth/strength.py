"""S7: the one strength weighting, used by the house analysis, the dasha rows, yogas and question answers."""

from engine.depth.conditions import house_types, links, natural_benefics
from engine.depth.config import load_settings
from engine.models import Chart
from engine.positions import dignity


def band(table: list, value: float) -> float:
    return next((weight for floor, weight in table if value >= floor), table[-1][1])


def verdict(score: float, cfg: dict) -> str:
    return "strong" if score >= cfg["strong_min"] else "mild" if score <= cfg["mild_max"] else "moderate"


def link_factors(prefix: str, others: list[str], good: set[str], cfg: dict) -> list[dict]:
    out = []
    split = {"benefic": [n for n in others if n in good], "malefic": [n for n in others if n not in good]}
    for kind, names in split.items():
        if names:
            weight = cfg[f"{kind}_link"] * len(names)
            cap = cfg["link_cap"]
            out.append({"id": f"{prefix}.{kind}_link", "value": names, "weight": max(-cap, min(cap, weight))})
    return out


def _dasha_in_life(chart: Chart, planet: str, years: float) -> bool:
    born = chart.birth.birth_date
    last = born.toordinal() + years * chart.settings.dasha_year_days
    return any(p.lord == planet and p.start.toordinal() < last and p.end > born for p in chart.dashas)


def weigh(chart: Chart, planet: str, settings: dict | None = None) -> dict:
    """{planet, verdict, score, factors: [{id, value, weight}]}. `settings`: the dict of config/depth.yaml (or a
    part of it, as overrides)."""
    cfg = load_settings(settings)["strength"]
    p = chart.planets[planet]
    c = f"c.{planet}"
    factors: list[dict] = []

    def add(name: str, value, weight: float) -> None:
        factors.append({"id": f"{c}.{name}", "value": value, "weight": round(float(weight), 3)})

    add("dignity_d1", p.dignity, cfg["dignity_d1"][p.dignity])
    d9 = dignity(planet, chart.vargas["D9"][planet])
    add("dignity_d9", d9, cfg["dignity_d9"][d9])
    if p.combust:
        add("combust", True, cfg["combust"])
    add("avastha", p.baladi, (cfg["avastha_share"][p.baladi] - 0.5) * cfg["avastha_scale"])
    bala = chart.shadbala.get(planet)  # not defined for the nodes
    if bala:
        add("shadbala", round(bala.ratio, 2), band(cfg["shadbala"], bala.ratio))
    for kind in house_types(p.house):
        add(f"house.{kind}", p.house, cfg["house_type"][kind])
    factors += link_factors(c, links(chart, planet), natural_benefics(chart), cfg)
    bindus = chart.sav[p.house - 1]
    add("sav", bindus, band(cfg["sav"], bindus))
    runs = _dasha_in_life(chart, planet, cfg["life_span_years"])
    add("dasha_in_life", runs, cfg["dasha_in_life"] if runs else -cfg["dasha_in_life"])
    score = round(sum(f["weight"] for f in factors), 3)
    return {"planet": planet, "verdict": verdict(score, cfg), "score": score, "factors": factors}
