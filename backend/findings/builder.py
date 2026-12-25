"""Turn engine output into findings: small sourced facts. Nothing here writes prose."""

from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel

from backend.findings.scoring import (
    config,
    connected,
    house_score,
    lord_of,
    planet_strength,
    reference_houses,
)  # fmt: skip
from backend.findings.transits import TransitAnalysis, analyse_transits
from engine.models import Chart, DashaPeriod, EngineSettings, Transits
from engine.positions import body_positions, point

Tone = Literal["support", "prepare"]


class Basis(BaseModel):
    planets: list[str] = []
    houses: list[int] = []
    yoga: str | None = None
    rule_source: str


class Timing(BaseModel):
    start: date
    end: date
    dasha: list[str]
    tone: Tone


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


def period_tone(chart: Chart, lords: list[str]) -> Tone:
    """One tone per period, used by every section, so no period is called both favourable and difficult.
    Dasha lord strength and functional role: BPHS ch. 34 and 46."""
    _, house, _ = reference_houses(chart)
    value = sum(planet_strength(chart, p) for p in lords) / len(lords)
    functional = lords[-1]
    ruled = [n for n in range(1, 13) if lord_of(chart, n) == functional]
    value += 0.1 if any(n in (1, 5, 9) for n in ruled) else -0.05 if any(n in (6, 8, 12) for n in ruled) else 0
    value -= 0.05 if house(functional) in (8, 12) else 0
    return "support" if value >= 0.5 else "prepare"


def _without(timings: list[Timing], windows: list[tuple[date, date]]) -> list[Timing]:
    """Cut the Saturn windows out of support timings; prepare timings stay as they are."""
    out = []
    for t in timings:
        if t.tone != "support":
            out.append(t)
            continue
        parts = [(t.start, t.end)]
        for begin, finish in windows:
            parts = [
                piece
                for a, b in parts
                for piece in ((a, min(b, begin)), (max(a, finish), b))
                if piece[0] < piece[1]
            ]
        out += [t.model_copy(update={"start": a, "end": b}) for a, b in parts if (b - a).days >= 30]
    return out


def mostly_saturn(start: date, end: date, windows: list[tuple[date, date]]) -> bool:
    """More than half of the stretch lies in Saturn's periods: it is not called favourable."""
    covered = sum(max((min(end, finish) - max(start, begin)).days, 0) for begin, finish in windows)
    return 2 * covered > (end - start).days


def antardasha_tone(
    chart: Chart, maha: DashaPeriod, antar: DashaPeriod, today: date, windows: list[tuple[date, date]]
) -> Tone:
    """One tone for one antardasha, wherever the report speaks of it: judged over all of it that is still ahead, so
    that a section that shows only a part of it does not tell it differently."""
    tone = period_tone(chart, [maha.lord, antar.lord])
    if tone == "support" and mostly_saturn(max(antar.start, today), antar.end, windows):
        return "prepare"
    return tone


def _antardashas(chart: Chart, start: date, end: date) -> list[tuple[DashaPeriod, DashaPeriod]]:
    return [(m, a) for m in chart.timeline for a in m.children if a.end > start and a.start < end]


def _pratyantar_lords(chart: Chart, day: date) -> list[str]:
    return [p.lord for p in chart.running_dasha(day)]


# houses from the Moon in which the transit is favoured (Phaladeepika ch. 26)
SUN_GOOD, JUPITER_GOOD = (3, 6, 10, 11), (2, 5, 7, 9, 11)


def transit_sign(planet: str, day: date) -> int:
    jd = day.toordinal() + 1721424.5 + 6.5 / 24  # noon IST
    return point(body_positions(jd, EngineSettings())[planet].longitude)["sign"]


def house_from_moon(chart: Chart, planet: str, day: date) -> int:
    return (transit_sign(planet, day) - chart.moon_sign) % 12 + 1


def transit_months(chart: Chart, today: date, count: int, windows: list[tuple[date, date]] = ()) -> list[Timing]:
    """The month plan without a birth time: transits counted from the Moon sign, no dasha."""
    out = []
    year, month = today.year, today.month
    for _ in range(count):
        first = date(year, month, 1)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        last = date(year, month, 1)
        mid = first + timedelta(days=24)  # past the Sun's change of sign
        saturn = any(begin < last and finish > first for begin, finish in windows)
        good = house_from_moon(chart, "sun", mid) in SUN_GOOD or house_from_moon(chart, "jupiter", mid) in JUPITER_GOOD
        out.append(Timing(start=first, end=last, dasha=[], tone="support" if good and not saturn else "prepare"))
    return out


def monthly_plan(chart: Chart, today: date, windows: list[tuple[date, date]] = ()) -> list[Timing]:
    if chart.time_dependent:
        return transit_months(chart, today, 12, windows)
    out = []
    year, month = today.year, today.month
    for _ in range(12):
        first = date(year, month, 1)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        last = date(year, month, 1)
        lords = _pratyantar_lords(chart, first + timedelta(days=14))
        saturn = any(begin < last and finish > first for begin, finish in windows)
        tone = "prepare" if saturn else period_tone(chart, lords)
        out.append(Timing(start=first, end=last, dasha=lords, tone=tone))
    return out


def long_phases(chart: Chart, today: date, windows: list[tuple[date, date]] = ()) -> list[Timing]:
    """Antardashas of the next ten years, neighbours merged until at most six remain. None without a birth time."""
    if chart.time_dependent:
        return []
    end = today.replace(year=today.year + 10, day=min(today.day, 28))
    phases = [
        Timing(start=max(a.start, today), end=min(a.end, end), dasha=[m.lord, a.lord],
               tone=antardasha_tone(chart, m, a, today, windows))
        for m, a in _antardashas(chart, today, end)
    ]  # fmt: skip
    while len(phases) > 6:
        # merge the shortest phase into its shorter neighbour
        i = min(range(len(phases)), key=lambda k: phases[k].end - phases[k].start)
        neighbours = [k for k in (i - 1, i + 1) if 0 <= k < len(phases)]
        j = min(neighbours, key=lambda k: phases[k].end - phases[k].start)
        keep = phases[i] if phases[i].end - phases[i].start > phases[j].end - phases[j].start else phases[j]
        a, b = sorted((i, j))
        phases[a : b + 1] = [keep.model_copy(update={"start": phases[a].start, "end": phases[b].end})]
    return phases


def _area(chart: Chart, transits: Transits, name: str, spec: dict, today: date) -> list[Finding]:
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
    windows = [(s.start, s.end) for s in transits.saturn_periods]
    timing = [
        Timing(start=max(a.start, today), end=a.end, dasha=[m.lord, a.lord],
               tone=antardasha_tone(chart, m, a, today, windows))
        for m, a in _antardashas(chart, today, today.replace(year=today.year + 5, day=1))
        if connected(chart, a.lord, houses) and not chart.time_dependent
    ]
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
    findings: list[Finding] = []
    for name, spec in config()["areas"].items():
        findings += _area(chart, transits, name, spec, today)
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
    # A Saturn period is "prepare", so no month and no health period inside it is also called favourable; other
    # periods are not, when Saturn covers more than half of them. All returns count, however far ahead.
    saturn = [Timing(start=s.start, end=s.end, dasha=[], tone="prepare") for s in transits.saturn_periods]
    windows = [(s.start, s.end) for s in saturn]
    for f in findings:
        if f.id.startswith("saturn_"):
            continue
        if f.area == "health_mind":
            f.timing = _without(f.timing, windows)
    areas = {}
    for name in config()["areas"]:
        mine = [f for f in findings if f.area == name]
        main = next(f for f in mine if f.id == f"{name}_overall")
        areas[name] = AreaSummary(area=name, strength=main.strength, polarity=main.polarity,
                                  finding_ids=[f.id for f in mine])  # fmt: skip
    return Report(
        as_of=today,
        house_scores=[house_score(chart, n) for n in range(1, 13)],
        areas=areas,
        findings=findings,
        months=monthly_plan(chart, today, windows),
        phases=long_phases(chart, today, windows),
        saturn=saturn,
        transit=analyse_transits(chart, transits),
    )
