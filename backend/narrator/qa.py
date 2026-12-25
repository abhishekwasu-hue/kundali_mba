"""The factor sets of the question types, as docs/narrator/QUESTION_MAP.md writes them: which houses and karakas
speak, which conditions support the matter (S) and which ask for care (C), the verdict, and the planets whose periods
time it. Nothing here writes prose; the sentences are in qa_phrases.yaml."""

from dataclasses import dataclass
from functools import cache
from pathlib import Path

import yaml

from backend.findings.scoring import house_score, lord_of, planet_strength, reference_houses
from engine.constants import NATURAL_BENEFICS, PLANETS, SIGN_LORDS
from engine.models import Chart
from engine.positions import aspected_signs, dignity

# type -> primary houses, karakas, divisional chart of the answer
TYPES = {
    "career_direction": ((10, 2, 11), ("sun", "mercury", "saturn"), "D10"),
    "job_change": ((10, 6, 11), ("saturn", "sun"), "D10"),
    "business": ((7, 10, 11, 2, 3), ("mercury",), "D10"),
    "money": ((2, 11, 5, 9), ("jupiter",), "D9"),
    "marriage": ((7, 2, 11), ("venus",), "D9"),
    "education": ((5, 4, 2), ("mercury", "jupiter"), "D24"),
    "health_habits": ((1, 6), ("sun", "moon"), None),
    "property": ((4, 2, 11), ("mars", "moon"), "D4"),
    "foreign_travel": ((7, 3, 10, 9, 12), ("rahu", "moon"), None),
    "children": ((5, 9, 2), ("jupiter",), "D7"),
}  # fmt: skip
PROMISE_HOUSES = {"business": (7, 10, 11), "foreign_travel": (7, 12, 9)}
GOOD, BAD = (1, 4, 5, 7, 9, 10, 2, 11), (6, 8, 12)
UP = ("exalted", "moolatrikona", "own", "friend")
DOWN = ("enemy", "debilitated")


@cache
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "qa_phrases.yaml").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Condition:
    kind: str
    planet: str = ""
    house: int = 0
    other: str = ""
    varga: str = ""
    yoga: str = ""

    @property
    def care(self) -> bool:
        return self.kind.startswith("c_")


def question_type(topic: str, text: str, category: str, lang: str, found) -> str | None:
    """The A8 type of a question whose topic is known; None for home, spiritual and timing questions, which keep
    their simple answer. `found(word, text, lang)` is the keyword matcher."""
    words, text = phrases()["words"], text.lower()

    def said(name: str) -> bool:
        return any(found(w, text, lang) for w in words[name])

    if topic == "career":
        if said("job_change"):
            return "job_change"
        return "business" if category == "business" or said("business") else "career_direction"
    if topic == "home":
        return "property" if said("property") else None
    return {"money": "money", "trading": "money", "marriage": "marriage", "education": "education",
            "children": "children", "health": "health_habits", "travel": "foreign_travel"}.get(topic)  # fmt: skip


class Facts:
    """The definitions of section 0 of the question map for one chart."""

    def __init__(self, chart: Chart) -> None:
        self.chart = chart
        self.sign_of, self.house, self.sav = reference_houses(chart)
        self.known_time = not chart.time_dependent

    def lord(self, n: int) -> str:
        return lord_of(self.chart, n)

    def strength(self, p: str) -> float:
        return planet_strength(self.chart, p)

    def hs(self, n: int) -> float:
        return house_score(self.chart, n) / 10

    def cancelled(self, p: str) -> bool:
        return any(y.id == "neecha_bhanga" and y.status == "present" and y.planets[0] == p for y in self.chart.yogas)

    def afflicted(self, p: str) -> bool:
        planet = self.chart.planets[p]
        return (planet.dignity == "debilitated" and not self.cancelled(p)) or planet.combust or self.strength(p) < 0.45

    def well(self, p: str) -> bool:
        return self.strength(p) >= 0.55 and self.house(p) not in BAD

    def occupants(self, n: int) -> list[str]:
        return [p for p in PLANETS if self.house(p) == n]

    def aspecting(self, n: int) -> list[str]:
        sign = self.sign_of(n)
        return [p for p in PLANETS if sign in aspected_signs(p, self.chart.planets[p].sign)]

    def with_or_seen_by(self, p: str, others) -> bool:
        sign = self.chart.planets[p].sign
        return any(
            q != p and (self.chart.planets[q].sign == sign or sign in aspected_signs(q, self.chart.planets[q].sign))
            for q in others
        )  # fmt: skip

    def linked(self, a: str, b: str) -> bool:
        if a == b:
            return True
        pa, pb = self.chart.planets[a], self.chart.planets[b]
        seen = pb.sign in aspected_signs(a, pa.sign) and pa.sign in aspected_signs(b, pb.sign)
        exchange = SIGN_LORDS[pa.sign] == b and SIGN_LORDS[pb.sign] == a
        return pa.sign == pb.sign or seen or exchange

    def dv(self, p: str, varga: str) -> str:
        value = dignity(p, self.chart.vargas[varga][p])
        return "up" if value in UP else "down" if value in DOWN else "flat"

    def varga_house(self, p: str, varga: str) -> int:
        return (self.chart.vargas[varga][p] - self.chart.vargas[varga]["lagna"]) % 12 + 1

    def vargottama(self, p: str) -> bool:
        return self.known_time and self.chart.planets[p].sign == self.chart.vargas["D9"][p]

    def dignified(self, p: str) -> bool:
        return self.chart.planets[p].dignity in ("exalted", "moolatrikona", "own")

    def benefic_on(self, n: int) -> bool:
        return any(p in NATURAL_BENEFICS for p in [*self.occupants(n), *self.aspecting(n)])


def conditions(chart: Chart, kind: str, saturn_running: bool, saturn_house: int) -> list[Condition]:
    """The true S and C conditions of a type, in the order the map lists them. `saturn_house` is the house from the
    Moon that Saturn is transiting today."""
    f = Facts(chart)
    out: list[Condition] = []
    primary, karakas, varga = TYPES[kind]

    def add(true: bool, name: str, **values) -> None:
        if true:
            out.append(Condition(name, **values))

    def well(n: int) -> None:
        add(f.well(f.lord(n)), "well", planet=f.lord(n), house=n)

    def afflicted(n: int) -> None:
        add(f.afflicted(f.lord(n)), "c_afflicted", planet=f.lord(n), house=n)

    def bad(n: int) -> None:
        add(f.house(f.lord(n)) in BAD, "c_bad", planet=f.lord(n), house=n)

    def hs(n: int) -> None:
        add(f.hs(n) >= 0.55, "hs", house=n)

    def karaka_well(p: str) -> None:
        add(f.well(p), "well", planet=p, house=f.house(p))

    def karaka_care(p: str) -> None:
        add(f.afflicted(p), "c_afflicted", planet=p)

    def varga_up(n: int, v: str) -> None:
        add(f.known_time and f.dv(f.lord(n), v) == "up", "dv_up", planet=f.lord(n), house=n, varga=v)

    def varga_down(n: int, v: str) -> None:
        add(f.known_time and f.dv(f.lord(n), v) == "down", "c_dv", planet=f.lord(n), house=n, varga=v)

    def varga_lagna(v: str) -> None:
        if not f.known_time:
            return
        lord = SIGN_LORDS[chart.vargas[v]["lagna"]]
        add(f.dv(lord, v) == "up" or f.varga_house(lord, v) in (1, 4, 7, 10), "varga_lagna", planet=lord, varga=v)

    def link(a: int, b: int) -> None:
        add(f.lord(a) != f.lord(b) and f.linked(f.lord(a), f.lord(b)), "linked", planet=f.lord(a), other=f.lord(b))

    def benefic_house(n: int) -> None:
        add(f.benefic_on(n), "benefic_house", house=n)

    def placed(n: int, houses) -> None:
        add(f.house(f.lord(n)) in houses, "in_house", planet=f.lord(n), house=f.house(f.lord(n)))

    if kind == "career_direction":
        l10 = f.lord(10)
        well(10)
        add(f.house(l10) in GOOD, "good", planet=l10, house=10)
        add(f.with_or_seen_by(l10, ["jupiter", "venus"]), "benefic", planet=l10, house=10)
        varga_up(10, "D10")
        varga_lagna("D10")
        add(f.dignified(l10), "dignified", planet=l10)
        add(f.vargottama(l10), "vargottama", planet=l10)
        afflicted(10), bad(10), varga_down(10, "D10")
    elif kind == "job_change":
        l10, l11 = f.lord(10), f.lord(11)
        well(10)
        well(11)
        if not f.well(l11):
            hs(11)
        add(l10 != l11 and chart.planets[l10].sign == chart.planets[l11].sign and f.house(l10) in (1, 4, 7, 10),
            "joined_kendra", planet=l10, other=l11)
        add(f.house(f.lord(1)) == 10, "in_house", planet=f.lord(1), house=10)
        add(f.house(l11) == 10, "in_house", planet=l11, house=10)
        varga_up(10, "D10")
        benefic_house(10)
        afflicted(10), bad(10)
        add(saturn_house in (8, 12), "c_saturn")
        varga_down(10, "D10")
    elif kind == "business":
        l7, l10 = f.lord(7), f.lord(10)
        well(7)
        add(f.well(l10) and (f.house(l10) in GOOD or f.with_or_seen_by(l10, ["jupiter", "venus"])), "good",
            planet=l10, house=10)
        hs(11)
        karaka_well("mercury")
        hs(3)
        for a in (2, 11):
            for b in (7, 10):
                if not any(c.kind == "linked" for c in out):
                    link(a, b)
        varga_up(7, "D10")
        varga_up(10, "D10")
        bad(7)
        if f.house(l7) not in BAD:
            afflicted(7)
        bad(10)
        add(f.house(l10) == 8 and chart.planets["rahu"].sign == chart.planets[l10].sign, "c_lord_in", planet=l10,
            house=8)
        karaka_care("mercury")
        add(f.house(f.lord(11)) == 12, "c_lord_in", planet=f.lord(11), house=12)
        add(f.hs(2) < 0.45, "c_weak_house", house=2)
    elif kind == "money":
        well(2), well(11), link(2, 11)
        for a in (5, 9):
            for b in (2, 11):
                if not any(c.kind == "linked" for c in out[2:]):
                    link(a, b)
        hs(11)
        benefic_house(2)
        add(any(y.id == "dhana" and y.status == "present" for y in chart.yogas), "yoga", yoga="dhana")
        bad(2), bad(11), afflicted(2), karaka_care("jupiter")
        add(f.house(f.lord(12)) in (2, 11), "c_lord_in", planet=f.lord(12), house=f.house(f.lord(12)))
    elif kind == "marriage":
        l7 = f.lord(7)
        add(f.dignified(l7), "dignified", planet=l7)
        add(f.well(l7) and f.with_or_seen_by(l7, NATURAL_BENEFICS), "benefic", planet=l7, house=7)
        benefic_house(7)
        karaka_well("venus")
        varga_up(7, "D9")
        add(f.known_time and f.dv("venus", "D9") == "up", "dv_up", planet="venus", varga="D9")
        varga_lagna("D9")
        add(f.vargottama(l7), "vargottama", planet=l7)
        add(f.vargottama("venus") and l7 != "venus", "vargottama", planet="venus")
        add(f.afflicted(l7) or chart.planets[l7].dignity == "enemy" or f.house(l7) in BAD,
            "c_bad" if f.house(l7) in BAD else "c_afflicted", planet=l7, house=7)
        add(not f.benefic_on(7) and any(p not in NATURAL_BENEFICS for p in [*f.occupants(7), *f.aspecting(7)]),
            "c_malefic", house=7)
        if l7 != "venus":
            karaka_care("venus")
        varga_down(7, "D9")
    elif kind == "education":
        well(5), karaka_well("mercury"), karaka_well("jupiter"), hs(4), varga_up(5, "D24")
        add(f.known_time and f.dv("mercury", "D24") == "up", "dv_up", planet="mercury", varga="D24")
        varga_lagna("D24")
        add(any(y.id == "budha_aditya" and y.status == "present" for y in chart.yogas), "yoga", yoga="budha_aditya")
        bad(5), karaka_care("mercury"), varga_down(5, "D24")
        add((saturn_house_from_lagna(chart, saturn_house)) in (4, 5), "c_saturn")
    elif kind == "health_habits":
        well(1), hs(1), karaka_well("moon")
        add("jupiter" in [*f.occupants(1), *f.aspecting(1)], "benefic_house", house=1)
        bad(1), karaka_care("moon")
        add(saturn_running, "c_saturn")
        add(f.house(f.lord(6)) == 1, "c_lord_in", planet=f.lord(6), house=1)
    elif kind == "property":
        l4 = f.lord(4)
        add(f.house(l4) == 4 and f.benefic_on(4), "in_house", planet=l4, house=4)
        add(f.dignified(f.lord(5)), "dignified", planet=f.lord(5))
        l10 = f.lord(10)
        add(l10 != l4 and chart.planets[l10].sign == chart.planets[l4].sign and f.house(l4) in (1, 4, 5, 7, 9, 10),
            "joined_kendra", planet=l4, other=l10)
        well(4), karaka_well("mars"), varga_up(4, "D4")
        bad(4), afflicted(4), karaka_care("mars"), varga_down(4, "D4")
    elif kind == "foreign_travel":
        for a in (7, 3):
            for b in (9, 12):
                if not any(c.kind == "linked" for c in out):
                    link(a, b)
        placed(1, (7, 9, 12)), placed(10, (7, 9, 12))
        add(f.house("rahu") in (3, 7, 9, 12), "in_house", planet="rahu", house=f.house("rahu"))
        add(chart.planets["moon"].sign % 3 == 0, "movable", planet="moon")
        hs(12)
        afflicted(9), afflicted(12)
        add(f.hs(4) >= 0.7, "c_home_ties", house=4)
    elif kind == "children":
        l1, l5 = f.lord(1), f.lord(5)
        add(all(f.house(p) in (1, 4, 5, 7, 9, 10) or f.dignified(p) for p in (l1, l5)), "trine", planet=l1,
            other=l5)
        karaka_well("jupiter"), hs(5), benefic_house(5), varga_up(5, "D7")
        bad(5)
        add(chart.planets[l5].combust or (f.strength(l5) < 0.45 and f.house(l5) not in BAD), "c_afflicted",
            planet=l5, house=5)
        if l5 != "jupiter":
            karaka_care("jupiter")
        varga_down(5, "D7")
    return out


def saturn_house_from_lagna(chart: Chart, from_moon: int) -> int:
    return chart.house_of_sign((chart.moon_sign + from_moon - 1) % 12)


def verdict(chart: Chart, kind: str, found: list[Condition]) -> str:
    """0.1 of the question map."""
    f = Facts(chart)
    primary, karakas, _ = TYPES[kind]
    primary = PROMISE_HOUSES.get(kind, primary)
    promise = (
        0.5 * sum(f.hs(n) for n in primary) / len(primary)
        + 0.3 * f.strength(f.lord(primary[0]))
        + 0.2 * sum(f.strength(p) for p in karakas) / len(karakas)
    )
    support, care = sum(not c.care for c in found), sum(c.care for c in found)
    if promise >= 0.55 and support >= care:
        return "supported"
    return "conditions" if promise >= 0.45 or support > care else "prepare"


def career_planets(chart: Chart) -> list[str]:
    """p1 and p2 of the field-of-work answer (Phaladeepika ch. 5); p2 alone without a birth time."""
    f = Facts(chart)
    if not f.known_time:
        return [f.lord(10)]
    signs = {"lagna": chart.lagna.sign, "moon": chart.moon_sign, "sun": chart.planets["sun"].sign}
    ref = max(signs, key=lambda r: f.strength(SIGN_LORDS[signs[r]] if r == "lagna" else r))
    l10 = SIGN_LORDS[(signs[ref] + 9) % 12]
    p2 = SIGN_LORDS[chart.vargas["D9"][l10]]
    out = [p2]
    refs = sorted(("lagna", "moon"), key=lambda r: -f.strength(SIGN_LORDS[signs[r]]))
    for r in refs:
        tenth = (signs[r] + 9) % 12
        here = [p for p in PLANETS if p not in ("rahu", "ketu") and chart.planets[p].sign == tenth]
        if here:
            if here[0] != p2:
                out.append(here[0])
            break
    return out


def core_planets(chart: Chart, kind: str) -> set[str]:
    """0.2 step 1: lords, occupants and aspecting planets of the primary houses, the karakas and the type's extras."""
    f = Facts(chart)
    primary, karakas, _ = TYPES[kind]
    out = {f.lord(n) for n in primary} | set(karakas)
    main = primary[0]
    for n in primary if kind != "marriage" else (main,):
        out |= set(f.occupants(n)) | set(f.aspecting(n))
    if kind == "career_direction":
        out |= set(career_planets(chart))
    elif kind == "job_change":
        out.add(SIGN_LORDS[(chart.moon_sign + 9) % 12])
    elif kind == "marriage":
        l7 = f.lord(7)
        out |= {SIGN_LORDS[chart.planets[l7].sign], "moon"}
        if f.known_time:
            out.add(SIGN_LORDS[chart.vargas["D9"][l7]])
    elif kind == "foreign_travel":
        out |= {f.lord(12), f.lord(9), "rahu"}
    elif kind == "children":
        out |= {f.lord(1), f.lord(5), f.lord(7)}
    return out


def care_lords(chart: Chart, kind: str) -> set[str]:
    f = Facts(chart)
    return {f.lord(n) for n in (6, 8, 12)} - core_planets(chart, kind)


def target_signs(chart: Chart, kind: str) -> set[int]:
    f = Facts(chart)
    primary = TYPES[kind][0]
    return {f.sign_of(n) for n in primary[:1]} | {chart.planets[f.lord(n)].sign for n in primary[:1]}


def lean(chart: Chart) -> str:
    f = Facts(chart)
    own, employed = f.hs(7) + f.strength(f.lord(7)), f.hs(6) + f.strength(f.lord(6))
    return "either" if abs(own - employed) < 0.2 else "business" if own > employed else "job"
