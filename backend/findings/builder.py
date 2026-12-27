"""Turn engine output into findings: small sourced facts. Nothing here writes prose."""

from datetime import date
from typing import Literal

from pydantic import BaseModel

from backend.findings.models import Timing
from backend.findings.scoring import (
    config,
    connected,
    house_score,
    lord_of,
    planet_strength,
    reference_houses,
)  # fmt: skip
from backend.findings.transits import TransitAnalysis, analyse_transits
from backend.findings.windows import AREA_SUBJECT, coming_phases, monthly_plan, subject_windows, tone_timeline
from engine.models import Chart, Transits


class Basis(BaseModel):
    planets: list[str] = []
    houses: list[int] = []
    yoga: str | None = None
    rule_source: str


class Finding(BaseModel):
    id: str
    area: str
    strength: float
    polarity: Literal["strength", "attention"]
    plain_key: str
    basis: Basis
    timing: list[Timing] = []
    remedies: list[str] = []
    supporting: bool = False  # single-factor observation: supporting detail only


class AreaSummary(BaseModel):
    area: str
    strength: float
    polarity: Literal["strength", "attention"]
    finding_ids: list[str]


class Report(BaseModel):
    as_of: date
    house_scores: list[float]
    areas: dict[str, AreaSummary]
    findings: list[Finding]
    months: list[Timing]  # one per month for the next 12 months
    phases: list[Timing]  # 4-6 phases up to 10 years ahead
    transit: TransitAnalysis | None = None  # today's planets and the focus planets; absent in old stored reports
    saturn: list[Timing] = []  # every stay of Saturn still ahead that belongs to a Sade Sati or Ashtama Shani
    tones: list[Timing] = []  # the one tone timeline every dated window is read from (findings.windows)

    def by_id(self) -> dict[str, Finding]:
        return {f.id: f for f in self.findings}


AREA_REMEDIES = {
    "personality": ["journaling", "meditation"],
    "career": ["weekly_plan", "study_plan"],
    "money": ["money_log", "weekly_plan"],
    "learning": ["study_plan", "meditation"],
    "family": ["open_talk", "service"],
    "relationships": ["open_talk", "journaling"],
    "health_mind": ["pranayama", "routine", "yoga"],
}


def _area(
    chart: Chart, transits: Transits, name: str, spec: dict, today: date, tones: list[Timing]
) -> list[Finding]:
    cfg = config()
    weights, limits = cfg["finding"], cfg["thresholds"]
    houses, karaka = spec["houses"], spec["karaka"]
    sign_of, house, sav = reference_houses(chart)
    lords = [lord_of(chart, n) for n in houses]

    natal = (sum(house_score(chart, n) for n in houses) / len(houses) / 10 * 2 + planet_strength(chart, karaka)) / 3

    # without a birth time the running dasha is unknown (it can be off by years): nothing is taken from it
    running = [] if chart.time_dependent else [p.lord for p in chart.running_dasha(today)][:2]
    active = [p for p in running if connected(chart, p, houses)]
    dasha = sum(planet_strength(chart, p) for p in active) / len(active) if active else 0.5

    values = []
    for t in transits.planets:
        if t.id in ("saturn", "jupiter") and any(sign_of(n) == t.sign for n in houses) and t.bav_bindus is not None:
            values.append(t.bav_bindus / 8)  # BPHS ch. 66-72: bindus of the transiting planet
    double = [d for d in transits.double_transits if d.house in houses and d.start <= today < d.end]
    transit = 0.75 if double else sum(values) / len(values) if values else 0.5

    strength = round(weights["natal"] * natal + weights["dasha"] * dasha + weights["transit"] * transit, 2)

    def vote(x: float) -> int:
        return 1 if x >= limits["support"] else -1 if x < limits["challenge"] else 0

    votes = [vote(natal), vote(dasha) if active else 0, vote(transit) if values or double else 0]
    # Dasha first, transit second: a transit cannot overturn natal and dasha.
    agree = max(votes.count(1), votes.count(-1)) >= 2
    if not agree:
        # natal promise with the house-lord strength counts as the second independent factor
        lord_value = sum(planet_strength(chart, p) for p in lords) / len(lords)
        agree = vote(natal) != 0 and vote(natal) == vote(lord_value)
    polarity = "attention" if strength < limits["attention"] else "strength"
    remedies = AREA_REMEDIES[name]
    timing = [] if chart.time_dependent else subject_windows(chart, tones, today, AREA_SUBJECT[name])
    main = Finding(
        id=f"{name}_overall",
        area=name,
        strength=strength if agree else min(strength, limits["single_factor_cap"]),
        polarity=polarity,
        plain_key=f"{name}.{polarity}",
        basis=Basis(planets=list(dict.fromkeys(lords + active + [karaka])), houses=houses,
                    rule_source="BPHS ch. 24, 27, 46, 72"),
        timing=timing,
        remedies=remedies,
        supporting=not agree,
    )  # fmt: skip
    out = [main]
    # The strongest single observation for each house, as supporting detail.
    for n in houses:
        score = house_score(chart, n)
        side = "strength" if score >= 5 else "attention"
        out.append(
            Finding(
                id=f"{name}_house_{n}",
                area=name,
                strength=min(round(score / 10, 2), limits["single_factor_cap"]),
                polarity=side,
                plain_key=f"house.{side}",
                basis=Basis(planets=[lord_of(chart, n)], houses=[n], rule_source="BPHS ch. 72 (SAV)"),
                remedies=remedies[:1],
                supporting=True,
            )
        )
    return out


YOGA_AREAS = {
    "raja_kendra_trikona": "career", "dhana": "money", "ruchaka": "personality", "bhadra": "learning",
    "hamsa": "personality", "malavya": "relationships", "shasha": "career", "gajakesari": "personality",
    "budha_aditya": "learning", "chandra_mangala": "money", "neecha_bhanga": "career",
    "vipareeta_raja": "career", "parivartana": "personality", "kemadruma": "health_mind",
}  # fmt: skip


def _yogas(chart: Chart, today: date) -> list[Finding]:
    """A yoga is used as a finding only when its planets are also strong enough (natal + strength)."""
    _, house, _ = reference_houses(chart)
    out = []
    for i, y in enumerate(chart.yogas):
        if y.status != "present":
            continue
        area = YOGA_AREAS[y.id]
        value = sum(planet_strength(chart, p) for p in y.planets) / len(y.planets)
        dainya = y.id == "parivartana" and y.detail == "dainya"
        polarity = "attention" if y.id == "kemadruma" or dainya else "strength"
        confirmed = value >= 0.5 if polarity == "strength" else True
        out.append(
            Finding(
                id=f"{area}_yoga_{y.id}_{i}",
                area=area,
                strength=round(value if confirmed else min(value, config()["thresholds"]["single_factor_cap"]), 2),
                polarity=polarity,
                plain_key=f"yoga.{'dainya' if dainya else y.id}",
                basis=Basis(planets=y.planets, houses=sorted({house(p) for p in y.planets}), yoga=y.id,
                            rule_source=y.source),
                remedies=AREA_REMEDIES[area][:1] if polarity == "attention" else [],
                supporting=not confirmed,
            )
        )  # fmt: skip
    return out


def build(chart: Chart, transits: Transits, today: date | None = None) -> Report:
    today = today or transits.as_of
    # A Saturn period is "prepare": one timeline carries that into every dated window. All returns count, however
    # far ahead, and the passes already behind of a period that still runs.
    stays = [s for e in transits.saturn_episodes for s in e.stays]
    tones = tone_timeline(chart, today, sorted({(s.start, s.end) for s in [*stays, *transits.saturn_periods]}))
    findings: list[Finding] = []
    for name, spec in config()["areas"].items():
        findings += _area(chart, transits, name, spec, today, tones)
    findings += _yogas(chart, today)
    for e in transits.saturn_episodes:
        # told when it runs now or starts within a year, always with its whole span
        if (e.start - today).days < 365:
            spans: list[Timing] = []
            for stay in e.stays:  # neighbouring phases are one stretch; what is left apart is a break
                if spans and stay.start <= spans[-1].end:
                    spans[-1].end = stay.end
                else:
                    spans.append(Timing(start=stay.start, end=stay.end, dasha=[], tone="prepare"))
            findings.append(
                Finding(
                    id=f"saturn_{e.kind}_{e.start:%Y%m}",
                    area="health_mind",
                    strength=0.4,
                    polarity="attention",
                    plain_key=f"saturn.{e.kind}",
                    basis=Basis(planets=["saturn", "moon"], houses=[], rule_source="Phaladeepika ch. 26"),
                    timing=spans,
                    remedies=["routine", "pranayama"],
                )
            )
    saturn = [Timing(start=s.start, end=s.end, dasha=[], tone="prepare") for s in transits.saturn_periods]
    areas = {}
    for name in config()["areas"]:
        mine = [f for f in findings if f.area == name]
        main = next(f for f in mine if f.id == f"{name}_overall")
        areas[name] = AreaSummary(area=name, strength=main.strength, polarity=main.polarity,
                                  finding_ids=[f.id for f in mine])  # fmt: skip
    months = monthly_plan(chart, today, tones)
    return Report(
        as_of=today,
        house_scores=[house_score(chart, n) for n in range(1, 13)],
        areas=areas,
        findings=findings,
        months=months,
        phases=[] if chart.time_dependent else coming_phases(tones, today, months[-1].end),
        saturn=saturn,
        tones=tones,
        transit=analyse_transits(chart, transits),
    )


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = tuple(
    [f"{a}.attention" for a in AREA_REMEDIES]
    + ["house.attention", "yoga.kemadruma", "yoga.dainya", "saturn.sade_sati", "saturn.ashtama_shani"]
)  # fmt: skip
