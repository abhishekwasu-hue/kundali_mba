"""K3: what the person brings to a period. Thresholds: config/karma.yaml, docs/modules/karma.md."""

from datetime import date

from engine.depth.context import Context
from engine.karma.config import load_settings
from engine.karma.factors import Facts, factor
from engine.karma.personality import base_items
from engine.models import Chart


def _band(table: list, value: float) -> int:
    return next((points for floor, points in table if value >= floor), table[-1][1])


def age_on(birth: date, day: date) -> int:
    """Completed years."""
    return max(0, day.year - birth.year - ((day.month, day.day) < (birth.month, birth.day)))


def naisargika(age: int, cfg: dict | None = None) -> dict:
    """{lord, from_age, to_age} of the natural Dasha at a completed age; from_age <= age < to_age."""
    end = 0
    for lord, years in (cfg or load_settings())["naisargika"]:
        start, end = end, end + years
        found = {"lord": lord, "from_age": start, "to_age": end}
        if age < end:
            break
    return found  # past the whole cycle the last lord stays


def maturity(age: int, weak: set[str], cfg: dict | None = None) -> list[dict]:
    """Traditional maturity ages (no BPHS verse): [{planet, age, passed, weak}], youngest first."""
    ages = (cfg or load_settings())["maturity"]
    return [{"planet": p, "age": a, "passed": age >= a, "weak": p in weak} for p, a in ages.items()]


def years_of_practice(years: int | None, as_of: date, start: date) -> int | None:
    """Whole years the person will have in the field when a period starts (today's figure for a running one)."""
    return None if years is None else years + max(0, int((start - as_of).days / 365.25))


def _personality_factors(f: Facts) -> list[dict]:
    items = {i["trait_id"]: i for i in base_items(f)}
    keys = (("lagna", "lagna.sign"), ("lagna_nakshatra", "nakshatra.lagna"), ("moon_sign", "moon.sign"),
            ("moon_nakshatra", "moon.nakshatra"))  # fmt: skip
    return [{"point": point, **x} for point, key in keys if key in items for x in items[key]["factors"]]


def _resilience(f: Facts, cfg: dict) -> dict:
    cfg = cfg["resilience"]
    chart, strength = f.chart, cfg["strength_points"]
    indicators: list[dict] = []

    def add(name: str, value, points: int, ids: list[str]) -> None:
        indicators.append({"id": name, "value": value, "points": points, "condition_ids": ids})

    def planet(name: str, p: str) -> None:
        add(name, f.verdict(p), strength[f.verdict(p)], [f.strength(p)["condition_id"]])

    def house(name: str, n: int) -> None:
        bindus, lord = chart.sav[n - 1], f.lord(n)
        points = max(-1, min(1, _band(cfg["sav"], bindus) + strength[f.verdict(lord)]))
        add(name, bindus, points, [f"c.house.{n}.sav.{bindus}", f.strength(lord)["condition_id"]])

    if f.timed:
        add("lagna_sav", chart.sav[0], _band(cfg["sav"], chart.sav[0]), [f"c.house.1.sav.{chart.sav[0]}"])
        planet("lagna_lord", f.lord(1))
    planet("moon", "moon")
    if f.timed:
        house("third_house", 3)
        house("sixth_house", 6)
        found = [y for i in cfg["recovery_yogas"] for y in f.yogas.get(i, [])]
        ids = [factor(f"c.yoga.{y.id}.{p}")["condition_id"] for y in found for p in y.planets[:1]]
        add("recovery_yogas", len(found), min(len(found), cfg["recovery_cap"]), ids)
    planet("atmakaraka", chart.jaimini.karakas["atmakaraka"])
    score = sum(i["points"] for i in indicators)
    level = "high" if f.timed and score >= cfg["high_min"] else "low" if score <= cfg["low_max"] else "medium"
    return {"level": level, "score": score, "indicators": indicators}


def _track(track, cfg: dict) -> dict:
    cfg = cfg["track"]
    data = track.model_dump() if hasattr(track, "model_dump") else dict(track or {})
    facts = {k: v for k, v in data.items() if k != "hard_times_note" and v not in (None, "", [])}
    if data.get("hard_times_note"):
        facts["has_note"] = True  # the words themselves stay out: they are free text
    if not facts:
        return {"given": False, "level": "unknown", "facts": {}}
    years, results, hard = facts.get("years_in_field"), facts.get("past_results"), facts.get("hard_times")
    points = (
        (_band(cfg["years"], years) if years is not None else 0)
        + cfg["results"].get(results, 0)
        + _band(cfg["systems"], len(set(facts.get("systems", []))))
        + cfg["hard_times"].get(hard, 0)
    )
    blocked = results in cfg["blocks_strong"]["past_results"] or hard in cfg["blocks_strong"]["hard_times"]
    level = "strong" if points >= cfg["strong_min"] and not blocked else "some" if points >= cfg["some_min"] else "none"
    return {"given": True, "level": level, "facts": facts}


def capacity(chart: Chart, as_of: date, track=None) -> dict:
    """`track`: a mapping or model shaped like backend.app.schemas.TrackRecord, or None (not given).

    {personality_factors: [{point, condition_id, rule_ids}], resilience: {level, score, indicators},
     track: {given, level, facts}, experience: [{md, ad, start, end, years_of_practice}],
     naisargika: {lord, from_age, to_age}, maturity: [{planet, age, passed, weak}], provisional: bool}
    """
    cfg = load_settings()
    f = Facts(chart, as_of)
    record = _track(track, cfg)
    years = record["facts"].get("years_in_field")
    until = Context.add_years(f.ctx, as_of, cfg["experience"]["horizon_years"])
    experience = [] if not f.timed else [
        {"md": m.lord, "ad": a.lord, "start": a.start, "end": a.end,
         "years_of_practice": years_of_practice(years, as_of, a.start)}
        for m, a in f.ctx.antardashas_between(as_of, until)
    ]  # fmt: skip
    age = age_on(chart.birth.birth_date, as_of)
    # without a birth time the strength verdict (it holds house points) is not claimed
    weak = {
        p for p, x in chart.planets.items()
        if (f.verdict(p) == "mild" if f.timed else x.combust or f.debilitated(p))
    }  # fmt: skip
    return {
        "personality_factors": _personality_factors(f),
        "resilience": _resilience(f, cfg),
        "track": record,
        "experience": experience,
        "naisargika": naisargika(age, cfg),
        "maturity": maturity(age, weak, cfg),
        "provisional": not f.timed,
    }


def temper(verdict: str | dict, capacity: dict) -> dict:
    """K3.2: additive only, the verdict and its score are not touched. `verdict`: the string, or a dict holding it
    under "verdict". {label: "consolidate" | None, offsets: [indicator ids and "track.<field>"],
    conditions: [i18n keys]}."""
    cfg = load_settings()["temper"]
    value = verdict.get("verdict") if isinstance(verdict, dict) else verdict
    resilient = capacity["resilience"]["level"] in cfg["resilience"]
    proven = capacity["track"]["given"] and capacity["track"]["level"] in cfg["track"]
    if value not in cfg["verdicts"] or not (resilient or proven):
        return {"label": None, "offsets": [], "conditions": []}
    offsets = [i["id"] for i in capacity["resilience"]["indicators"] if i["points"] > 0] if resilient else []
    if proven:
        offsets += [f"track.{k}" for k in capacity["track"]["facts"] if k != "has_note"]
    return {"label": "consolidate", "offsets": offsets, "conditions": list(cfg["conditions"])}
