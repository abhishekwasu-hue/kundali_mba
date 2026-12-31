"""What every chapter needs, worked out once: the PROMPT 13 career result (to the 15-year horizon), the shared
strengths and house scores, and the factors a forward window has to meet (C4.2)."""

from datetime import UTC, date, datetime, timedelta
from functools import cached_property

from engine.audience import reader_of
from engine.career import compute_career
from engine.career import settings as career_settings
from engine.career.verdict import base_score, name_of
from engine.complete.config import load
from engine.complete.dasha_phala import dasha_phala
from engine.complete.inputs import CompleteInputs
from engine.complete.sensitivity import varga_sensitivity
from engine.constants import SIGN_LORDS
from engine.depth import houses
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.depth.ingress import stays
from engine.karma.factors import Facts
from engine.models import Chart

LEVELS = {"strong": "strong", "moderate_good": "good", "moderate": "moderate", "weak": "weak"}
RANK = {"strong": 0, "good": 1, "moderate": 2, "weak": 3}  # a ranked list follows the words it prints


class ChapterContext:
    def __init__(self, chart: Chart, as_of: date | None = None, inputs: CompleteInputs | None = None,
                 gender: str | None = None, cfg: dict | None = None, activity: str = "other",
                 settle=None) -> None:  # fmt: skip
        self.chart, self.gender, self.settle = chart, gender, settle
        self.as_of = as_of or (datetime.now(UTC) + timedelta(minutes=chart.time.utc_offset_minutes)).date()
        self.inputs = inputs or CompleteInputs()
        self.cfg = cfg or load()
        self.reader = reader_of(chart.birth.birth_date, self.as_of, self.inputs, activity)
        self.timed = not chart.time_dependent
        # C4.3 first: a division whose lagna is near a boundary counts for less in every verdict
        self.sensitivity = varga_sensitivity(self)
        low = {"low_vargas": self.sensitivity["low"] if self.timed else [],
               "low_weight": self.cfg["sensitivity"]["low_weight"]}  # fmt: skip
        self.depth = Context(chart, self.as_of, load_settings({"strength": low}))
        self.facts = Facts(chart, self.as_of)
        self.horizon = self.depth.add_years(self.as_of, self.cfg["horizon_years"])
        self.career = compute_career(chart, self.as_of, self.inputs.experience_years or None,
                                     horizon_years=self.cfg["horizon_years"],
                                     depth_settings={"strength": low}, settle=settle)  # fmt: skip
        self.house_scores = {h["house"]: h["score"] for h in houses.analyse(self.depth)} if self.timed else {}
        # C4.2 narrows or widens this after the past events are read
        self.factors: tuple[str, ...] = tuple(self.cfg["windows"]["factors"])
        self._stays: dict = {}

    @cached_property
    def phala(self) -> dict:
        """The antardasha rows of the phala section: the one reading of a dasha period as such."""
        return dasha_phala(self)

    @cached_property
    def care_spans(self) -> list[tuple[date, date]]:
        """Antardashas that some table of the report reads with care: for work, or as a period."""
        rows = [*self.career["dasha"], *self.phala["rows"]]
        return [(p["start"], p["end"]) for p in rows if p["verdict"] == "care"]

    @property
    def age(self) -> int:
        born = self.chart.birth.birth_date
        return self.as_of.year - born.year - ((self.as_of.month, self.as_of.day) < (born.month, born.day))

    def stays(self, planet: str, start: date, end: date):
        key = (planet, start, end)
        if key not in self._stays:
            chart = self.chart
            self._stays[key] = stays(planet, start, end, chart.settings.ayanamsa, chart.time.utc_offset_minutes)
        return self._stays[key]

    def lord(self, house: int) -> str:
        return SIGN_LORDS[self.chart.houses[house - 1].sign]

    def placed(self, planet: str) -> int:
        return self.chart.planets[planet].house

    def signifies(self, planet: str) -> set[int]:
        """Houses a planet stands in or rules; a node, which rules none, also gives those of its sign's lord."""
        if not self.timed:
            return set()
        p = self.chart.planets[planet]
        out = {p.house, *p.lord_of}
        if planet in ("rahu", "ketu"):
            out |= set(self.chart.planets[SIGN_LORDS[p.sign]].lord_of)
        return out

    def verdict(self, house_numbers: list[int], karakas: list[str], lean: float = 0.0) -> dict:
        """The shared strength (engine.career.verdict) as {level, score}; `lean` adds the reading's own factors."""
        score = round(base_score(self.depth, self.house_scores, house_numbers, karakas) + lean, 3)
        return {"level": LEVELS[name_of(score, career_settings())], "score": score}

    def domain(self, name: str) -> dict:
        d = self.career["domains"][name]
        return {"level": LEVELS[d["verdict"]], "score": d["score"]}


def reason(rid: str, polarity: str, condition_ids=(), rule_ids=(), **params) -> dict:
    return {"id": rid, "polarity": polarity, "condition_ids": list(condition_ids) or [f"c.complete.{rid}"],
            "rule_ids": list(rule_ids), "params": params}  # fmt: skip


def action(aid: str, **params) -> dict:
    return {"id": aid, "params": params}


def chapter(cx: ChapterContext, cid: str, *, verdicts=None, reasons=(), windows=None, actions=(), factors=(),
            data=None, notes=()) -> dict:  # fmt: skip
    """The shape every chapter generator returns (docs in engine/complete/__init__.py)."""
    unique = list({f["condition_id"]: f for f in factors}.values())
    return {"id": cid, "provisional": not cx.timed, "verdicts": verdicts or {}, "reasons": list(reasons),
            "windows": windows or {}, "actions": list(actions), "factors": unique, "data": data or {},
            "notes": list(notes)}  # fmt: skip


def career_reasons(cx: ChapterContext, domains: list[str]) -> list[dict]:
    """The PROMPT 13 rule hits of some domains as chapter reasons (same ids, so the same phrases and cards)."""
    out = []
    for name in domains:
        for side in ("supporting", "weakening"):
            for h in cx.career["domains"][name][f"top_{side}"]:
                rid = h["rule_id"] or h["condition_ids"][0]
                out.append(reason(rid, side, h["condition_ids"], h["rule_ids"], domain=name))
    return list({r["id"]: r for r in out}.values())


def planet_reason(cx: ChapterContext, role: str, planet: str) -> dict:
    """One planet as evidence: polarity from its strength verdict."""
    v = cx.facts.verdict(planet)
    polarity = {"strong": "supporting", "mild": "weakening"}.get(v, "neutral")
    p = cx.chart.planets[planet]
    return reason(f"{role}.{planet}", polarity, [f"c.{planet}.strength.{v}"], planet=planet, house=p.house,
                  sign=p.sign, dignity=p.dignity, strength=v, role=role)  # fmt: skip
