"""Which of today's transits matter most for this native, and when a comparable one was last seen.

Sources: dasha lords BPHS ch. 46; transits over the natal points and their aspects BPHS ch. 26 and Phaladeepika
ch. 26; Ashtakavarga bindus BPHS ch. 66-72; own and exaltation signs BPHS ch. 3; kendra and trikona BPHS ch. 34.
The double transit of Jupiter and Saturn follows K. N. Rao's published method. The weights are in weights.yaml."""

from datetime import date, timedelta

from pydantic import BaseModel

from backend.findings.scoring import config, lord_of
from engine.constants import PLANETS
from engine.models import Chart, SignStay, TransitEvent, TransitPlanet, Transits
from engine.positions import aspected_signs, dignity
from engine.transits import DAYS_AHEAD, double_transits

RANKED = tuple(p for p in PLANETS if p != "moon")


class Reason(BaseModel):
    # dasha (detail: the level), natal_hit (the points), dignity (detail "sign:dignity"), double_transit,
    # bindus_high, bindus_low (the sign), natal_yoga, lagna_lord, slow_planet. Internal: never printed as they are.
    code: str
    detail: str = ""
    points: float


class PlanetScore(BaseModel):
    planet: str
    score: float
    reasons: list[Reason]


class Window(BaseModel):
    """A time during which a planet's sign joins or aspects a natal point, or a stay in one sign."""

    start: date
    end: date
    point: str = ""
    sign: int
    open_end: bool = False  # still running at the end of the 18 months looked at


class Comparable(BaseModel):
    past: Window
    ahead: Window | None = None


class TransitAnalysis(BaseModel):
    planets: list[TransitPlanet]
    stays: list[SignStay]
    events: list[TransitEvent]
    natal_points: list[str]  # the points looked at: lagna, Moon, Sun, lagna lord, dasha lords
    scores: list[PlanetScore]  # best first
    focus: list[str]
    comparables: dict[str, Comparable]


def watched_points(chart: Chart, today: date) -> list[str]:
    """The natal points a transit is measured against: lagna, Moon, Sun, lagna lord, and the lords of the running
    and of the coming (within 12 months) dasha periods."""
    points = [] if chart.time_dependent else ["lagna"]
    points += ["moon", "sun", lord_of(chart, 1)]
    if chart.time_dependent:  # the dasha lords are not known without a birth time
        return list(dict.fromkeys(points))
    points += [d.lord for d in chart.running_dasha(today)]
    year = today + timedelta(days=365)
    points += [a.lord for m in chart.timeline for a in m.children if today < a.start <= year]
    points += [m.lord for m in chart.timeline if today < m.start <= year]
    return list(dict.fromkeys(points))


def _natal_sign(chart: Chart, point: str) -> int:
    return chart.lagna.sign if point == "lagna" else chart.planets[point].sign


def touches(planet: str, stay_sign: int, natal_sign: int) -> bool:
    return natal_sign == stay_sign or natal_sign in aspected_signs(planet, stay_sign)


def touch_windows(chart: Chart, stays: list[SignStay], planet: str, point: str, horizon: date) -> list[Window]:
    """Stretches of time in which the planet, sign after sign, keeps touching one natal point."""
    target = _natal_sign(chart, point)
    out: list[Window] = []
    for s in (s for s in stays if s.planet == planet and touches(planet, s.sign, target)):
        if out and s.start <= out[-1].end:
            out[-1] = out[-1].model_copy(update={"end": s.end, "open_end": s.end >= horizon})
        else:
            out.append(Window(start=s.start, end=s.end, point=point, sign=s.sign, open_end=s.end >= horizon))
    return out


def _comparable(chart: Chart, transits: Transits, planet: str, points: list[str]) -> Comparable | None:
    """The most recent stretch of the last 12 months that is comparable with what comes: first the same sign as now
    (left and re-entered by retrogression), else the same natal point."""
    today = transits.as_of
    horizon = today + timedelta(days=DAYS_AHEAD)
    stays = [s for s in transits.stays if s.planet == planet]
    now_sign = next(p.sign for p in transits.planets if p.id == planet)
    same = [s for s in stays if s.sign == now_sign]
    earlier = [s for s in same if s.end <= today]
    if earlier:
        past = earlier[-1]
        ahead = next((s for s in same if s.end > today), None)
        return Comparable(
            past=Window(start=past.start, end=past.end, sign=past.sign),
            ahead=Window(start=ahead.start, end=ahead.end, sign=ahead.sign, open_end=ahead.end >= horizon)
            if ahead else None,
        )  # fmt: skip
    found = []
    for point in points:
        windows = touch_windows(chart, transits.stays, planet, point, horizon)
        done = [w for w in windows if w.end <= today]
        if done:
            ahead = next((w for w in windows if w.end > today), None)
            found.append(Comparable(past=done[-1], ahead=ahead))
    # prefer one that returns, then the most recent
    return max(found, key=lambda c: (c.ahead is not None, c.past.end), default=None)


def score_planets(chart: Chart, transits: Transits) -> list[PlanetScore]:
    cfg = config()["transit_focus"]
    today = transits.as_of
    year = today + timedelta(days=cfg["horizon_days"])
    base = chart.moon_sign if chart.analysis_reference == "moon" else chart.lagna.sign
    points = watched_points(chart, today)
    dasha = [] if chart.time_dependent else chart.running_dasha(today)
    timeline = [] if chart.time_dependent else chart.timeline
    antardashas = [a for m in timeline for a in m.children if today < a.start <= year]
    slow = cfg["slow_planets"]

    saturn = [s for s in transits.stays if s.planet == "saturn"]
    jupiter = [s for s in transits.stays if s.planet == "jupiter"]
    doubled = [
        d.house
        for d in double_transits(saturn, jupiter, base, tuple(cfg["double_transit_houses"]))
        if d.start < year and d.end > today
    ]

    out = []
    for planet in RANKED:
        reasons: list[Reason] = []

        def add(code: str, value: float, detail: str = "", reasons: list[Reason] = reasons) -> None:
            reasons.append(Reason(code=code, detail=detail, points=value))

        running = set()
        for level, period in zip(("mahadasha", "antardasha", "pratyantar"), dasha, strict=False):
            if period.lord == planet:
                running.add(level)
                add("dasha", cfg["dasha"][level], level)
        if "antardasha" not in running and any(a.lord == planet for a in antardashas):
            add("dasha", cfg["dasha"]["antardasha"], "antardasha_coming")

        now = next(p for p in transits.planets if p.id == planet)
        if planet in slow:
            # every sign occupied in the next 12 months
            occupied = [s.sign for s in transits.stays if s.planet == planet and s.end > today and s.start < year]
            hit = [p for p in points if any(touches(planet, sign, _natal_sign(chart, p)) for sign in occupied)]
            table = cfg["natal_hit"]["slow"]
        else:
            occupied = [now.sign]
            window = cfg["fast_window_days"][planet]
            near = {h.point for h in transits.degree_hits if h.planet == planet and h.days <= window}
            hit = [p for p in points if p in near]
            table = cfg["natal_hit"]["fast"]
        if hit:
            add("natal_hit", min(table["per_point"] * len(hit), table["max"]), ",".join(hit))

        for sign in occupied:
            # the degree is known for the sign it is in now; a coming sign is judged as a whole
            state = dignity(planet, sign, now.degree if sign == now.sign else None)
            houses = {(sign - chart.moon_sign) % 12 + 1}
            if not chart.time_dependent:
                houses.add((sign - chart.lagna.sign) % 12 + 1)
            if state in ("exalted", "moolatrikona", "own") and houses & set(cfg["good_houses"]):
                add("dignity", cfg["own_or_exalted_kendra_trikona"], f"{sign}:{state}")
                break

        if planet in ("jupiter", "saturn") and doubled:
            add("double_transit", cfg["double_transit"], ",".join(map(str, sorted(set(doubled)))))

        if planet in chart.bav:  # Rahu and Ketu have no Ashtakavarga
            for sign in occupied:
                bindus = chart.bav[planet][sign]
                if bindus >= cfg["bindus"]["high"] or bindus <= cfg["bindus"]["low"]:
                    code = "bindus_high" if bindus >= cfg["bindus"]["high"] else "bindus_low"
                    add(code, cfg["bindus"]["points"], str(sign))
                    break

        # an exchange involving the hard houses (dainya, khala) is no gift
        yogas = [
            y.id for y in chart.yogas
            if y.status == "present" and planet in y.planets and y.id != "kemadruma"
            and not (y.id == "parivartana" and y.detail in ("dainya", "khala"))
        ]  # fmt: skip
        if yogas:
            add("natal_yoga", cfg["natal_yoga"], ",".join(dict.fromkeys(yogas)))
        if not chart.time_dependent and planet == lord_of(chart, 1):
            add("lagna_lord", cfg["lagna_lord"])
        if planet in slow:
            add("slow_planet", cfg["slow_bonus"])

        out.append(PlanetScore(planet=planet, score=sum(r.points for r in reasons), reasons=reasons))

    lords = {d.lord for d in dasha}

    def order(s: PlanetScore):
        """Ties: a slow planet first, then a dasha lord, then the higher natal-hit points."""
        hits = sum(r.points for r in s.reasons if r.code == "natal_hit")
        return (-s.score, s.planet not in slow, s.planet not in lords, -hits, PLANETS.index(s.planet))

    return sorted(out, key=order)


def focus_planets(scores: list[PlanetScore]) -> list[str]:
    cfg = config()["transit_focus"]
    count, ratio = cfg["focus_count"], cfg["third_planet_ratio"]
    focus = [s.planet for s in scores[:count]]
    if len(scores) > count and scores[count].score >= ratio * scores[count - 1].score > 0:
        focus.append(scores[count].planet)
    return focus


def analyse_transits(chart: Chart, transits: Transits) -> TransitAnalysis:
    scores = score_planets(chart, transits)
    focus = focus_planets(scores)
    points = watched_points(chart, transits.as_of)
    comparables = {p: c for p in focus if (c := _comparable(chart, transits, p, points))}
    return TransitAnalysis(
        planets=transits.planets,
        stays=transits.stays,
        events=transits.events,
        natal_points=points,
        scores=scores,
        focus=focus,
        comparables=comparables,
    )
