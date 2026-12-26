"""S8: past periods to check against the person's memory, and the ranking of candidate birth times by the answers.

Nothing here changes a birth time: the answers only order the candidates.
"""

from datetime import datetime, timedelta

from engine.chart import compute_chart
from engine.depth import rules
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.depth.periods import fact_ids, sub_facts
from engine.depth.strength import weigh
from engine.models import BirthInput, Chart, EngineSettings

STRONG_HOUSES = (1, 4, 5, 7, 9, 10)
RANKED_VARGAS = ("D1", "D9", "D10", "D12")


def _atmakaraka(chart: Chart) -> str:
    return chart.jaimini.karakas["atmakaraka"]


def _markers(ctx: Context, planet: str) -> tuple[list[int], list[str]]:
    houses = sorted(set(ctx.chart.planets[planet].lord_of) & set(STRONG_HOUSES))
    marks = ["yogakaraka"] * (planet in ctx.yogakarakas) + ["atmakaraka"] * (planet == _atmakaraka(ctx.chart))
    return houses, marks


def past_periods(ctx: Context) -> list[dict]:
    """The strongest antardashas from birth to the report date, in date order."""
    cfg, born = ctx.cfg["past"], ctx.chart.birth.birth_date
    adult = ctx.add_years(born, cfg["min_age_years"])
    found = []
    for m, a in ctx.antardashas_between(adult, ctx.as_of):
        houses, marks = _markers(ctx, a.lord)
        if not houses and not marks:
            continue
        major_houses, major_marks = _markers(ctx, m.lord)
        rank = 2 * (len(houses) + len(marks)) + len(major_houses) + len(major_marks)
        found.append((rank, a.start, m, a, houses, marks))
    chosen = sorted(sorted(found, key=lambda x: (-x[0], x[1]))[: cfg["max_items"]], key=lambda x: x[1])
    out = []
    for _, _, m, a, houses, marks in chosen:
        facts = sub_facts(ctx, m.lord, a.lord, a.start, a.end)
        prefix = f"c.ad.{a.lord}"
        out.append(
            {
                "id": f"pp.{m.lord}.{a.lord}.{a.start.isoformat()}",
                "md": m.lord,
                "ad": a.lord,
                "start": a.start,
                "end": min(a.end, ctx.as_of),
                "age": (a.start - born).days // 365,
                "houses": houses,
                "markers": marks,
                "condition_ids": [f"c.md.{m.lord}", prefix, *fact_ids(prefix, facts)],
                "rule_ids": [r["id"] for r in rules.matching("antardasha", facts)],
            }
        )
    return out


def birth_time_flagged(chart: Chart) -> bool:
    return bool(chart.time_sensitive) or chart.lagna.near_border or chart.time_dependent


def candidate_charts(chart: Chart, settings: dict | None = None) -> list[tuple[int, Chart]]:
    """(minutes from the stated time, chart) for each candidate birth time, all on the stated date."""
    cfg = load_settings(settings)["past"]
    birth, engine_settings = chart.birth, EngineSettings.model_validate(chart.settings)
    stated = datetime.combine(birth.birth_date, birth.birth_time)
    if chart.time_dependent:
        midnight = datetime.combine(birth.birth_date, datetime.min.time())
        moments = [midnight + timedelta(minutes=m) for m in range(0, 1440, cfg["unknown_step"])]
    else:
        reach, step = cfg["candidate_minutes"], cfg["candidate_step"]
        moments = [stated + timedelta(minutes=m) for m in range(-reach, reach + 1, step)]
    out = []
    for moment in moments:
        if moment.date() != birth.birth_date:
            continue
        data = {**birth.model_dump(), "birth_time": moment.time(), "time_accuracy": "exact"}
        out.append((int((moment - stated).total_seconds() // 60),
                    compute_chart(BirthInput(**data), engine_settings)))  # fmt: skip
    return out


def support(chart: Chart, answer: dict) -> float:
    """Share of the asked window in which this chart's antardasha or Mahadasha lord carries what was asked: it
    rules or occupies one of the houses, or is the Atmakaraka where that was the marker. The antardasha counts
    two thirds."""
    start, end = answer["start"], answer["end"]
    houses, marks = set(answer.get("houses") or ()), set(answer.get("markers") or ())

    def carries(planet: str) -> bool:
        p = chart.planets[planet]
        if houses & {p.house, *p.lord_of}:
            return True
        return "atmakaraka" in marks and planet == _atmakaraka(chart)

    total = 0.0
    for m in chart.timeline:
        if m.end <= start or m.start >= end:
            continue
        for a in m.children:
            days = (min(a.end, end) - max(a.start, start)).days
            if days > 0:
                total += days * (2 * carries(a.lord) + carries(m.lord)) / 3
    return total / max(1, (end - start).days)


def rank_candidates(chart: Chart, answers: list[dict], settings: dict | None = None,
                    candidates: list[tuple[int, Chart]] | None = None) -> dict:  # fmt: skip
    """`answers`: past-period items with `happened` True or False. Candidates are ranked only where the birth time
    is flagged as sensitive; `available` names the divisional lagnas the best candidates agree on."""
    cfg = load_settings(settings)
    flagged = birth_time_flagged(chart)
    answered = [a for a in answers if a.get("happened") is not None]
    if not flagged or not answered:
        return {"flagged": flagged, "answered": len(answered), "ranking": [], "available": []}
    rows = []
    for minutes, other in candidates if candidates is not None else candidate_charts(chart, cfg):
        # supported "yes" and unsupported "no" both speak for the candidate
        score = sum(support(other, a) if a["happened"] else 1 - support(other, a) for a in answered) / len(answered)
        rows.append(
            {
                "offset_minutes": minutes,
                "birth_time": other.birth.birth_time,
                "score": round(score, 4),
                "lagna": other.lagna.sign,
                "d9_lagna": other.vargas["D9"]["lagna"],
                "d10_lagna": other.vargas["D10"]["lagna"],
                "d12_lagna": other.vargas["D12"]["lagna"],
                "nakshatra": other.planets["moon"].nakshatra,
                "atmakaraka": _atmakaraka(other),
                "strength_lagna_lord": weigh(other, other.houses[0].lord, cfg)["verdict"],
            }
        )
    rows.sort(key=lambda r: (-r["score"], abs(r["offset_minutes"]), r["offset_minutes"]))
    best = [r for r in rows if rows[0]["score"] - r["score"] <= cfg["past"]["tie_margin"]]
    keys = {"D1": "lagna", "D9": "d9_lagna", "D10": "d10_lagna", "D12": "d12_lagna"}
    enough = len(answered) >= cfg["past"]["min_answers"]
    available = [v for v in RANKED_VARGAS if enough and len({r[keys[v]] for r in best}) == 1]
    return {"flagged": True, "answered": len(answered), "ranking": rows, "available": available}
