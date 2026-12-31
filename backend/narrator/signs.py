"""The explanation of a kundli known only by its signs: the lagna sign and the sign of each of the nine planets, as
the person reads them from their own chart. It says what signs alone support (lagna, houses, dignity, house lords,
conjunctions and the yogas that need no degrees) and nothing about time: no dasha, no transit periods, no
nakshatra-pada, no divisional chart. Written from the same interpretation library as the full report."""

import hashlib
import json
from functools import cache
from pathlib import Path

import yaml

from backend import audience, i18n
from backend.findings.builder import YOGA_AREAS
from backend.findings.scoring import config
from backend.i18n.inflect import fill
from backend.narrator.composer import AREAS, Item, _Composer, body_limit, connectives, phrases
from backend.narrator.library import library
from backend.narrator.schema import Analysis, Paragraph, Section
from backend.narrator.trace import Trace
from engine.constants import PLANETS, SIGN_LORDS, SIGNS
from engine.models import Planet
from engine.positions import dignity
from engine.yogas.evaluate import evaluate_yogas

# how far (in signs) the inner planets can stand from the Sun
FROM_SUN = {"mercury": 1, "venus": 2}
_BANDS = {"exalted": "strong", "own": "strong", "debilitated": "weak", "enemy": "weak"}


@cache
def texts() -> dict:
    return yaml.safe_load((Path(__file__).parent / "signs_phrases.yaml").read_text(encoding="utf-8"))


@cache
def gifts() -> dict:
    raw = yaml.safe_load((Path(__file__).parent / "transit_phrases.yaml").read_text(encoding="utf-8"))
    return {p: texts()["moon_gift"] if p == "moon" else raw["planets"][p]["gift"] for p in PLANETS}


def apart(a: int, b: int) -> int:
    return min((a - b) % 12, (b - a) % 12)


def impossible(planets: dict[str, int]) -> str | None:
    """The message code of a set of positions no sky can show."""
    if (planets["rahu"] - planets["ketu"]) % 12 != 6:
        return "uploadNodes"
    for planet, limit in FROM_SUN.items():
        if apart(planets[planet], planets["sun"]) > limit:
            return f"upload{planet.title()}"
    return None


def dignity_of(planet: str, sign: int) -> str:
    """Moolatrikona is a stretch of degrees; by the sign alone it is the planet's own sign."""
    value = dignity(planet, sign)
    return ("own" if SIGN_LORDS[sign] == planet else "exalted") if value == "moolatrikona" else value


class _Signs(_Composer):
    anchored = False  # a reading of signs alone has no chart to lead a sentence with

    def yoga_record(self, item) -> None:  # without degrees no yoga is rated, so its own words are kept
        return None

    def __init__(self, lagna: int, planets: dict[str, int], lang: str) -> None:  # no chart and no report
        self.lagna, self.signs, self.lang = lagna, planets, lang
        self.seed = hashlib.sha256(json.dumps([lagna, *(planets[p] for p in PLANETS)]).encode()).hexdigest()
        self.library, self.words = library(lang), connectives(lang)
        self.fit = audience.Filter(audience.Audience(age=30), lang)  # an adult of whom nothing is known
        self.used: set[str] = set()
        self.links = 0
        self.factors: dict[str, str] = {}
        self.tips: set[str] = set()
        self.labels: set[str] = set()
        self.trace = Trace()
        self.dignities = {p: dignity_of(p, planets[p]) for p in PLANETS}
        points = {
            p: Planet(
                id=p, longitude=30 * s + 15, sign=s, degree=15, nakshatra=0, pada=1, speed=1, retrograde=False,
                combust=False, house=self.house(p), lord_of=[], dignity=self.dignities[p], baladi="yuva",
            )
            for p, s in planets.items()
        }  # fmt: skip
        self.yogas = [y for y in evaluate_yogas(points, lagna) if y.status == "present"]

    def house(self, planet: str) -> int:
        return (self.signs[planet] - self.lagna) % 12 + 1

    def lord(self, house: int) -> str:
        return SIGN_LORDS[(self.lagna + house - 1) % 12]

    def band(self, planet: str) -> str:
        return _BANDS.get(self.dignities[planet], "medium")

    def lord_item(self, n: int, rank: int = 0) -> Item:
        lord = self.lord(n)
        placed = self.house(lord)
        reason = self.why("lord", house=self.house_name(n), placed=self.house_name(placed))
        return Item(f"lord_{n}_in_{placed}", self.band(lord), reason, (lord,), rank,
                    factors=(f"lord:{n}", f"house:{lord}"))

    def placed_item(self, planet: str, rank: int = 2) -> Item:
        n = self.house(planet)
        reason = self.why("house", planet=self.planet(planet), house=self.house_name(n))
        return Item(f"{planet}_house_{n}", self.band(planet), reason, (planet,), rank, factors=(f"house:{planet}",))

    def sign_item(self, planet: str, rank: int = 7) -> Item:
        sign = self.signs[planet]
        reason = self.why("sign", planet=self.planet(planet), sign=i18n.sign(sign, self.lang))
        return Item(f"{planet}_sign_{SIGNS[sign]}", self.band(planet), reason, (planet,), rank,
                    factors=(f"sign:{planet}",))

    def dignity_items(self, planet: str, rank: int = 6) -> list[Item]:
        value = self.dignities[planet]
        if value == "neutral":
            return []
        if any(y.id == "neecha_bhanga" and y.planets[0] == planet for y in self.yogas):
            value = "neecha_bhanga"
        name = (
            i18n.name("yogas", value, self.lang) if value == "neecha_bhanga"
            else i18n.name("terms", _TERMS[value], self.lang)
        )  # fmt: skip
        reason = self.why("dignity", planet=self.planet(planet), value=name)
        return [Item(f"dignity_{value}", self.band(planet), reason, (planet,), rank, factors=(f"dignity:{planet}",))]

    def yoga_items(self, area: str) -> list[Item]:
        out = []
        for y in self.yogas:
            if YOGA_AREAS[y.id] != area:
                continue
            dainya = y.id == "parivartana" and y.detail == "dainya"
            key = "yoga_parivartana_dainya" if dainya else f"yoga_{y.id}"
            why = self.why("yoga", yoga=i18n.name("yogas", y.id, self.lang),
                           planets="-".join(map(self.planet, y.planets)))  # fmt: skip
            out.append(Item(key, "medium", why, tuple(y.planets), 1,
                            factors=(f"yoga:{y.id}:{'-'.join(y.planets)}",)))
        return out

    def text(self, *path) -> str:
        node = texts()
        for key in path:
            node = node[key]
        return node[self.lang]

    def stop(self) -> str:
        return "।" if self.lang == "hi" else "."

    def area(self, sid: str, name: str) -> list[Paragraph]:
        """One area from the signs alone, held to the same limits as a full report's section."""
        area = AREAS[sid]
        spec = config()["areas"][area]
        houses, karaka = spec["houses"], spec["karaka"]
        items = [self.lord_item(n, 0) for n in houses] + self.yoga_items(area)
        items += [self.placed_item(p, 2) for n in houses for p in PLANETS if self.house(p) == n]
        if area == "personality":
            items += [self.sign_item("moon", 1), self.sign_item("sun", 3), self.placed_item("moon", 4),
                      self.placed_item("sun", 4)]  # fmt: skip
        items += [self.placed_item(karaka, 4), self.sign_item(karaka, 5)]
        for n in houses:
            lord = self.lord(n)
            items += self.dignity_items(lord, 3) + [self.sign_item(lord, 6), self.placed_item(lord, 6)]
        items = sorted({(i.key, i.factors): i for i in items}.values(), key=lambda i: i.rank)
        sentences = self.take(items, sid, body_limit())
        lord = self.lord(houses[0])
        polarity = "attention" if self.band(lord) == "weak" else "strength"
        summary = fill(self.phrase("areas", area, polarity), self.lang, name=name)
        step = fill(self.phrase("areas", area, "action"), self.lang, context="")
        labels = [item.reason for _, item in sentences if item.reason]
        return self.assemble(summary, self.join_body(sentences), step, labels)

    def together(self) -> list[Paragraph]:
        out = []
        for sign in range(12):
            here = [p for p in PLANETS if self.signs[p] == sign]
            if len(here) < 2:
                continue
            house = (sign - self.lagna) % 12 + 1
            names = ", ".join(map(self.planet, here))
            out.append(Paragraph(text=fill(self.text("together"), self.lang,
                gifts="; ".join(gifts()[p][self.lang] for p in here), planets=names,
                sign=i18n.sign(sign, self.lang), house=self.house_name(house),
            )))  # fmt: skip
        if not out:
            out.append(Paragraph(text=self.text("apart")))
        out.append(Paragraph(text=self.text("together_action")))
        return out

    def intro(self) -> list[Paragraph]:
        rows = [fill(self.text("lagna_row"), self.lang, sign=i18n.sign(self.lagna, self.lang))]
        rows += [
            fill(self.text("planet_row"), self.lang,
                planet=self.planet(p), sign=i18n.sign(self.signs[p], self.lang), house=self.house_name(self.house(p))
            )
            for p in PLANETS
        ]  # fmt: skip
        return [Paragraph(text=self.text("intro")), Paragraph(text=" ".join(rows)), Paragraph(text=self.text("limits"))]


_TERMS = {
    "exalted": "exalted", "own": "own_sign", "friend": "friend_sign", "enemy": "enemy_sign",
    "debilitated": "debilitated",
}  # fmt: skip


def reading(lagna: int, planets: dict[str, int], name: str, lang: str) -> Analysis:
    writer = _Signs(lagna, planets, lang)
    first = (name.split() or [""])[0]
    sections = [Section(id="given", title=writer.text("titles", "given"), paragraphs=writer.intro())]
    sections += [
        Section(id=sid, title=phrases()["titles"][sid][lang], paragraphs=writer.area(sid, first)) for sid in AREAS
    ]
    sections.append(Section(id="together", title=writer.text("titles", "together"), paragraphs=writer.together()))
    closing = fill(phrases()["text"]["closing"][lang], lang, name=first)
    sections.append(Section(id="closing", title=phrases()["titles"]["closing"][lang],
                            paragraphs=[Paragraph(text=closing)]))  # fmt: skip
    return Analysis(sections=sections)


NAME_SLOT = "{first}"  # stands for the first name while the text is checked


def named(analysis: Analysis, first: str) -> Analysis:
    for section in analysis.sections:
        for paragraph in section.paragraphs:
            paragraph.text = paragraph.text.replace(NAME_SLOT, first)
    return analysis


def compare(chart, lagna: int, planets: dict[str, int]) -> dict:
    """Where the chart we compute differs from the one the person typed in, and what commonly causes it. Neither is
    called wrong."""
    ours = {"lagna": chart.lagna.sign, **{p: chart.planets[p].sign for p in PLANETS}}
    theirs = {"lagna": lagna, **planets}
    points = ["lagna", *PLANETS]
    if chart.time_dependent:  # no birth time: our lagna is not a fact to set beside theirs
        points = list(PLANETS)
    differences = [{"point": p, "yours": theirs[p], "ours": ours[p]} for p in points if theirs[p] != ours[p]]
    reasons = []
    wrong = {d["point"] for d in differences}
    if wrong & {"lagna"}:
        reasons += ["time", "place"]
    if "moon" in wrong:
        reasons += ["time", "date"]
    # near the edge of a sign a small difference of ayanamsa moves a planet across it
    if any(
        min(chart.planets[p].degree, 30 - chart.planets[p].degree) < 1.5 for p in wrong - {"lagna"}
    ) or len(wrong - {"lagna", "moon"}) >= 3:  # fmt: skip
        reasons.append("ayanamsa")
    if wrong - {"lagna", "moon"} and "ayanamsa" not in reasons:
        reasons += ["date", "ayanamsa"]
    return {"differences": differences, "reasons": list(dict.fromkeys(reasons))}
