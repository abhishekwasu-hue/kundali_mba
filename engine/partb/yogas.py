"""B6: the full yoga list with a strength for every yoga that is present.

The score and its factors are internal (astrologer view); a customer report shows only the strength.
"""

from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel

from engine.constants import NATURAL_BENEFICS, NATURAL_MALEFICS, SEVEN
from engine.models import Chart, Planet, Yoga
from engine.partb.day import positions_over, unknown_time
from engine.partb.settings import PartBSettings, YogaSettings, load_settings
from engine.positions import aspected_signs, dignity, is_combust, point
from engine.vargas import varga_sign
from engine.yogas.evaluate import STARS, Context, evaluate_yogas, load_rules

BENEFICS = ("mercury", "jupiter", "venus")
ADVERSE = {"kemadruma", "shakata"}
Strength = Literal["strong", "moderate", "weak"]


class Factor(BaseModel):
    planet: str
    factor: str
    points: float


class PlanetDasha(BaseModel):
    planet: str
    start: date
    end: date


class RatedYoga(Yoga):
    nature: Literal["good", "adverse"]
    strength: Strength | None = None  # None: the yoga is not present
    score: float | None = None
    factors: list[Factor] = []
    dashas: list[PlanetDasha] = []  # Mahadashas of its planets within the ages of the settings


@lru_cache(maxsize=1)
def extra_rules() -> list[dict]:
    return yaml.safe_load((Path(__file__).parent / "yogas_extra.yaml").read_text(encoding="utf-8"))


def _extra(c: Context, cfg: YogaSettings) -> list[Yoga]:
    moon, sun = c.sign("moon"), c.sign("sun")

    def at(planets, base: int, houses) -> list[str]:
        return [p for p in planets if c.house(p, base) in houses]

    found: dict[str, tuple[list[str], str]] = {}  # id -> (planets, detail)
    second, twelfth = at(STARS, moon, (2,)), at(STARS, moon, (12,))
    if second and twelfth:
        found["durudhara"] = (second + twelfth, "")
    elif second:
        found["sunapha"] = (second, "")
    elif twelfth:
        found["anapha"] = (twelfth, "")
    second, twelfth = at(STARS, sun, (2,)), at(STARS, sun, (12,))
    if second and twelfth:
        found["ubhayachari"] = (second + twelfth, "")
    elif second:
        found["veshi"] = (second, "")
    elif twelfth:
        found["voshi"] = (twelfth, "")
    adhi = at(BENEFICS, moon, (6, 7, 8))
    if len(adhi) >= cfg.adhi_min_benefics:
        found["adhi"] = (adhi, "moon")
    for reference, base in (("lagna", c.lagna), ("moon", moon)):
        tenth = [p for p in c.planets if c.house(p, base) == 10]
        if tenth and all(p in BENEFICS for p in tenth):
            found["amala"] = (tenth, reference)
            break
    if len(at(BENEFICS, moon, (3, 6, 10, 11))) == len(BENEFICS):
        found["vasumati"] = (list(BENEFICS), "moon")
    if len(at(BENEFICS, c.lagna, (1, 2, 4, 5, 7, 9, 10))) == len(BENEFICS) and c.planets["jupiter"].dignity in (
        "own", "exalted", "moolatrikona", "friend",
    ):  # fmt: skip
        found["saraswati"] = (list(BENEFICS), "")
    shakata = c.house("moon", c.sign("jupiter")) in (6, 8, 12)
    out = []
    for rule in extra_rules():
        planets, detail = found.get(rule["id"], ([], ""))
        status = "present" if planets else "absent"
        if rule["id"] == "shakata" and shakata:
            planets = ["moon", "jupiter"]
            cancelled = c.house("moon") in (1, 4, 7, 10)
            status, detail = ("cancelled", "moon_in_kendra") if cancelled else ("present", "")
        out.append(
            Yoga(
                id=rule["id"],
                name_key=rule["name_key"],
                source=rule["source"],
                status=status,
                planets=planets,
                houses=sorted({c.house(p) for p in planets}),
                detail=detail,
            )  # fmt: skip
        )
    return out


def all_yogas(planets: dict[str, Planet], base_sign: int, settings: PartBSettings | None = None) -> list[Yoga]:
    cfg = (settings or load_settings()).yogas
    return evaluate_yogas(planets, base_sign) + _extra(Context(planets, base_sign), cfg)


def _planet_factors(chart: Chart, yoga: Yoga, planet: str, dashas: list, cfg: YogaSettings) -> list[Factor]:
    p, out = chart.planets[planet], []
    timed = not unknown_time(chart)

    def add(name: str) -> None:
        out.append(Factor(planet=planet, factor=name, points=cfg.points[name]))

    if p.combust and planet != "sun":
        add("combust")
    if p.dignity == "debilitated" and yoga.id != "neecha_bhanga":
        add("debilitated")
    elif p.dignity in ("exalted", "own", "moolatrikona"):
        add("exalted_or_own")
    d9 = dignity(planet, chart.vargas["D9"][planet])
    if d9 in ("debilitated", "enemy"):
        add(f"d9_{d9}")
    if timed:  # shadbala and houses need the birth time
        if planet in SEVEN:
            ratio = chart.shadbala[planet].ratio
            if ratio >= cfg.shadbala_strong_ratio:
                add("shadbala_strong")
            elif ratio < 1:
                add("shadbala_weak")
        if p.house in (1, 4, 5, 7, 9, 10):
            add("kendra_trikona")
        elif p.house in (6, 8, 12) and yoga.id != "vipareeta_raja":
            add("dusthana")
    aspecting = {
        q for q, other in chart.planets.items()
        if q not in yoga.planets and q not in ("rahu", "ketu") and p.sign in aspected_signs(q, other.sign)
    }  # fmt: skip
    if aspecting & NATURAL_BENEFICS:
        add("benefic_aspect")
    if aspecting & NATURAL_MALEFICS:
        add("malefic_aspect")
    if timed:
        add("dasha_in_life" if any(d.planet == planet for d in dashas) else "no_dasha_in_life")
    return out


def _dashas(chart: Chart, planets: list[str], cfg: YogaSettings) -> list[PlanetDasha]:
    if unknown_time(chart):
        return []
    born, year = chart.birth.birth_date, chart.settings.dasha_year_days
    first = born + timedelta(days=round(cfg.dasha_age_from * year))
    last = born + timedelta(days=round(cfg.dasha_age_to * year))
    return [
        PlanetDasha(planet=d.lord, start=d.start, end=d.end)
        for d in chart.timeline
        if d.lord in planets and d.end > first and d.start < last
    ]


def rate(chart: Chart, yoga: Yoga, settings: PartBSettings | None = None) -> RatedYoga:
    cfg = (settings or load_settings()).yogas
    nature = "adverse" if yoga.id in ADVERSE or yoga.detail == "dainya" else "good"
    out = RatedYoga(**yoga.model_dump(), nature=nature)
    if yoga.status != "present" or not yoga.planets:
        return out
    out.dashas = _dashas(chart, yoga.planets, cfg)
    out.factors = [f for p in yoga.planets for f in _planet_factors(chart, yoga, p, out.dashas, cfg)]
    out.score = round(sum(f.points for f in out.factors) / len(yoga.planets), 2)
    out.strength = "strong" if out.score >= cfg.strong_from else "weak" if out.score < cfg.weak_below else "moderate"
    return out


def _moved(chart: Chart, positions: dict) -> Chart:
    """The chart with its planets at another instant of the day (signs, dignities and combustion only)."""
    sun = positions["sun"].longitude
    planets = {}
    for name, p in chart.planets.items():
        data = point(positions[name].longitude)
        retro = positions[name].speed < 0
        planets[name] = p.model_copy(
            update={
                **data,
                "dignity": dignity(name, data["sign"], data["degree"]),
                "combust": is_combust(name, data["longitude"], sun, retro),
                "house": (data["sign"] - int(positions["moon"].longitude // 30)) % 12 + 1,
            }
        )
    vargas = {**chart.vargas, "D9": {n: varga_sign(p.longitude, 9) for n, p in planets.items()}}
    return chart.model_copy(update={"planets": planets, "vargas": vargas})


def rated_yogas(chart: Chart, settings: PartBSettings | None = None) -> list[RatedYoga]:
    """Every rule of both files, present or not. Without a birth time houses count from the Moon (as in the chart),
    a yoga is left out unless it has the same status and planets all day, and is given its lowest strength."""
    settings = settings or load_settings()
    if not unknown_time(chart):
        return [rate(chart, y, settings) for y in all_yogas(chart.planets, chart.lagna.sign, settings)]
    runs = []
    for positions in positions_over(chart):
        moved = _moved(chart, positions)
        base = int(positions["moon"].longitude // 30)
        rated = [rate(moved, y, settings) for y in all_yogas(moved.planets, base, settings)]
        runs.append({(y.id, y.status, tuple(sorted(y.planets))): y for y in rated})
    out = []
    for key, first in runs[0].items():
        if all(key in r for r in runs[1:]):
            lowest = min((r[key] for r in runs), key=lambda y: y.score if y.score is not None else 0)
            detail = "moon" if first.detail in ("lagna+moon", "lagna") else first.detail
            out.append(lowest.model_copy(update={"houses": [], "detail": detail}))
    return out


def rule_ids() -> list[str]:
    return [r["id"] for r in load_rules()] + [r["id"] for r in extra_rules()]


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = tuple(
    ["c.yoga.kemadruma", "c.yoga.shakata", "c.yoga.parivartana.dainya"]
    + [f"c.yoga.factor.{n}" for n in ("combust", "debilitated", "d9_debilitated", "d9_enemy", "shadbala_weak",
                                      "dusthana", "malefic_aspect", "no_dasha_in_life")]
)  # fmt: skip
