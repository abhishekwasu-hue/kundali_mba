"""Career, job, profession and trade (change order 13): computed facts, matched rules and verdicts, no prose.

Contract: docs/modules/career.md. `compute_career` is the one entry point; `calculator.project` is the separate
income-planning projection (C4.3).
"""

from datetime import UTC, date, datetime, timedelta
from functools import lru_cache
from pathlib import Path

import yaml

from engine.career import facts as F
from engine.career import periods as P
from engine.career import rules, verdict
from engine.career.calculator import project
from engine.career.validate import problems
from engine.career.yogas import career_yogas
from engine.constants import PLANETS
from engine.depth import houses
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.models import Chart

__all__ = ["MARKET_TRADING_DOMAINS", "compute_career", "problems", "project"]

SETTINGS = Path(__file__).resolve().parents[2] / "config" / "career.yaml"
# C3.6: a question about share or options trading is answered from these, never as speculation
MARKET_TRADING_DOMAINS = ("trade", "wealth_gain", "wealth_retention", "partnership")


@lru_cache
def settings() -> dict:
    return yaml.safe_load(SETTINGS.read_text(encoding="utf-8"))


def _fields(found: dict, key: str) -> tuple[list[str], list[str]]:
    hits = [r for r, _ in found["met"] if key in r["when"]]
    return list(dict.fromkeys(f for r in hits for f in r.get("fields") or [])), [r["id"] for r in hits]


def compute_career(chart: Chart, as_of: date | None = None, experience_years: float | None = None,
                   rules_root: Path | None = None, horizon_years: int | None = None,
                   depth_settings: dict | None = None, settle=None) -> dict:  # fmt: skip
    """`horizon_years`: how far the dated rows and windows look ahead (config `dasha_horizon_years` when None);
    `depth_settings`: overrides of config/depth.yaml for the strengths; `settle(md, ad, start, end, verdict)`: the
    verdict of an antardasha held against the report's one timeline, before anything is built on it."""
    as_of = as_of or (datetime.now(UTC) + timedelta(minutes=chart.time.utc_offset_minutes)).date()
    cfg = settings() if horizon_years is None else {**settings(), "dasha_horizon_years": horizon_years}
    ctx = Context(chart, as_of, load_settings(depth_settings))
    records = rules.load(rules_root or rules.ROOT)
    wars = F.war(chart)
    states = {p: F.planet_state(ctx, p, wars) for p in PLANETS}
    roles = F.functional(chart)
    livelihood = F.livelihood(ctx, states)
    tenth = F.tenth_sign(ctx)
    facts = rules.Facts(
        chart, ctx.benefics, roles, tenth["sign"], set(livelihood["planets"]),
        strengths={p: s["verdict"] for p, s in ctx.strengths.items()},
        ashta={p: (s["ishta"], s["kashta"]) for p, s in states.items() if s["ishta"] is not None},
    )  # fmt: skip
    found = verdict.match(rules.per_domain(records, cfg["domains"]), facts)
    livelihood["fields"], livelihood["rule_ids"] = _fields(found, "livelihood_planet")
    tenth["fields"], tenth["rule_ids"] = _fields(found, "tenth_sign")
    damage = F.damage(ctx, wars, cfg)
    conflicts = F.varga_conflicts(ctx)
    house_scores = {} if chart.time_dependent else {h["house"]: h["score"] for h in houses.analyse(ctx)}
    # the BPHS ch. 11 records state the same damages: the engine's own findings count only without them
    stated = any(r["id"].startswith("cr.bphs.11.") for r in records)
    judged = verdict.domains(ctx, found, [] if stated else damage, house_scores, cfg)
    dasha = P.rows(ctx, facts, records, conflicts, cfg, settle)
    windows = P.windows(ctx, dasha, cfg)
    retain, gain = judged["wealth_retention"]["verdict"], judged["wealth_gain"]["verdict"]
    return {
        "as_of": as_of,
        "provisional": chart.time_dependent,
        "livelihood": livelihood,
        "tenth_sign": tenth,
        "trade": F.trade(ctx, states, cfg["domains"]["trade"]["karakas"]),
        "karakamsha": F.karakamsha(ctx, cfg["karakamsha_report"]),
        "arudha": F.arudha(ctx),
        "damage": damage,
        "functional": roles,
        "planets": states,
        "varga_conflicts": conflicts,
        "yogas": career_yogas(ctx),
        "domains": judged,
        "comparison": verdict.comparison(ctx, judged, house_scores, dasha, found, cfg),
        "dasha": dasha,
        "windows": windows,
        "phases": P.phases(ctx, dasha, windows, experience_years, cfg),
        "advice": {
            # C4.1: gains come but do not stay
            "retention": retain == "weak" and gain in ("strong", "moderate_good"),
            # C4.2: enlarge only in a good antardasha, and not while the trade reading itself is weak
            "scale": [{"md": p["md"], "ad": p["ad"], "start": max(p["start"], as_of), "end": p["end"],
                       "stance": "expand" if p["verdict"] == "favourable" and judged["trade"]["verdict"] != "weak"
                       else "hold"} for p in dasha],
        },
        # met records of the timing domain: they speak of when, not of a verdict
        "timing_notes": [h for r, h in found["met"] if r["domain"] == "timing"],
        "planet_state_notes": [h for _, h in found["notes"]],
        "unverified_rule_ids": list(dict.fromkeys(found["unverified"])),
    }  # fmt: skip
