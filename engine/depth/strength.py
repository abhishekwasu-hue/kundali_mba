"""S7: the one strength weighting, used by the house analysis, the dasha rows, yogas and question answers."""

from engine.constants import SEVEN
from engine.depth.conditions import house_types, natural_benefics
from engine.depth.config import load_settings
from engine.models import Chart
from engine.positions import dignity
from engine.shadbala import ishta_kashta, sputa_drishti
from engine.vimshopaka import SCHEMES, vimshopaka


def band(table: list, value: float) -> float:
    return next((weight for floor, weight in table if value >= floor), table[-1][1])


def verdict(score: float, cfg: dict) -> str:
    return "strong" if score >= cfg["strong_min"] else "mild" if score <= cfg["mild_max"] else "moderate"


def clip(x: float) -> float:
    return max(-1.0, min(1.0, x))


def link_factors(prefix: str, others: list[str], good: set[str], cfg: dict) -> list[dict]:
    """The planets in or aspecting a house (whole signs)."""
    out = []
    split = {"benefic": [n for n in others if n in good], "malefic": [n for n in others if n not in good]}
    for kind, names in split.items():
        if names:
            weight = cfg[f"{kind}_link"] * len(names)
            cap = cfg["link_cap"]
            out.append({"id": f"{prefix}.{kind}_link", "value": names, "weight": max(-cap, min(cap, weight))})
    return out


def aspect_value(chart: Chart, planet: str, good: set[str]) -> float:
    """Benefic less malefic aspects on the planet: a planet in the same sign counts one, else its Sputa Drishti
    (BPHS ch. 26, the seven planets) out of 60 virupas. From -1 to 1."""
    target = chart.planets[planet]
    total = 0.0
    for name, p in chart.planets.items():
        if name == planet:
            continue
        if p.sign == target.sign:
            value = 1.0
        elif name in SEVEN:
            value = sputa_drishti(target.longitude - p.longitude, name) / 60
        else:
            continue
        total += value if name in good else -value
    return clip(total)


def _dasha_in_life(chart: Chart, planet: str, years: float) -> bool:
    born = chart.birth.birth_date
    last = born.toordinal() + years * chart.settings.dasha_year_days
    return any(p.lord == planet and p.start.toordinal() < last and p.end > born for p in chart.dashas)


def weigh(chart: Chart, planet: str, settings: dict | None = None) -> dict:
    """{planet, verdict, score, factors: [{id, value, weight}]}. `settings`: the dict of config/depth.yaml (or a
    part of it, as overrides).

    The rule: every classical measure is put on a scale of -1 to +1 with 0 at the point the text calls neutral,
    multiplied by its setting in `weights`, and added up.
      shadbala    (ratio to the required strength - 1) / `shadbala_span`      BPHS ch. 27 v. 32-33
      ishta       (Ishta phala - Kashta phala) / 60                           ch. 28 v. 2-6, 11-12
      vimshopaka  (points - 10) / 5: -1 at 5, +1 at 15                        ch. 7 v. 26-27
      avastha     2 x share of the result given - 1                           ch. 45 v. 3-4
      combust     -1 when combust                                             ch. 45 v. 10, ch. 7 v. 28-29
      aspects     see aspect_value                                            ch. 26
    Rahu and Ketu have none of the first three; their sign and Navamsa dignity are used (`node_dignity`). The place
    in the chart, the Ashtakavarga bindus and the Dasha within a lifetime are added with their own settings.
    """
    cfg = load_settings(settings)["strength"]
    w = cfg["weights"]
    p = chart.planets[planet]
    c = f"c.{planet}"
    factors: list[dict] = []

    def add(name: str, value, weight: float) -> None:
        factors.append({"id": f"{c}.{name}", "value": value, "weight": round(float(weight), 3)})

    bala = chart.shadbala.get(planet)  # the seven planets; the nodes have no Shadbala
    if bala:
        add("shadbala", round(bala.ratio, 2), w["shadbala"] * clip((bala.ratio - 1) / cfg["shadbala_span"]))
        longitudes = {n: chart.planets[n].longitude for n in ("sun", "moon")}
        ishta, kashta = ishta_kashta(planet, bala.parts, longitudes, chart.ayanamsa_degrees)
        add("ishta", round(ishta, 1), w["ishta"] * (ishta - kashta) / 60)
        points = vimshopaka(planet, chart.vargas, cfg["vimshopaka_scheme"])
        # change order 18 C4.3: the divisions whose lagna is near a boundary count for less
        scheme = SCHEMES[cfg["vimshopaka_scheme"]]
        doubtful = sum(full for name, full in scheme.items() if name in cfg.get("low_vargas", ())) / 20
        weight = w["vimshopaka"] * (1 - doubtful * (1 - cfg.get("low_weight", 1)))
        add("vimshopaka", round(points, 2), weight * clip((points - 10) / 5))
    else:
        add("dignity_d1", p.dignity, cfg["node_dignity"][p.dignity])
        d9 = dignity(planet, chart.vargas["D9"][planet])
        half = cfg.get("low_weight", 1) if "D9" in cfg.get("low_vargas", ()) else 1
        add("dignity_d9", d9, cfg["node_dignity"][d9] / 2 * half)
    add("avastha", p.baladi, w["avastha"] * (2 * cfg["avastha_share"][p.baladi] - 1))
    if p.combust:
        add("combust", True, -w["combust"])
    good = natural_benefics(chart)
    seen = aspect_value(chart, planet, good)
    if seen:
        add("aspects", round(seen, 2), w["aspects"] * seen)
    for kind in house_types(p.house):
        add(f"house.{kind}", p.house, cfg["house_type"][kind])
    bindus = chart.sav[p.house - 1]
    add("sav", bindus, band(cfg["sav"], bindus))
    runs = _dasha_in_life(chart, planet, cfg["life_span_years"])
    add("dasha_in_life", runs, cfg["dasha_in_life"] if runs else -cfg["dasha_in_life"])
    score = round(sum(f["weight"] for f in factors), 3)
    return {"planet": planet, "verdict": verdict(score, cfg), "score": score, "factors": factors}


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = tuple(
    f"c.{p}.{m}" for p in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
    for m in ("shadbala", "ishta", "vimshopaka", "dignity_d1", "dignity_d9", "avastha", "avastha.vriddha",
              "avastha.mrita", "combust", "aspects", "house.dusthana", "sav", "dasha_in_life")
)  # fmt: skip
