"""The rules narrator, the product's main path (change order 4): each section is composed from the interpretation
library entries that match the native's findings. No network, no model, and the same chart always gives the same text.

Sources for the combinations: BPHS ch. 24 (house lords), ch. 34 and 46 (dasha lords), ch. 72 (Sarvashtakavarga)."""

import hashlib
import json
import os
import re
from dataclasses import dataclass
from datetime import date
from functools import cache, cached_property
from pathlib import Path

import yaml

from backend import audience, i18n
from backend.findings import Report
from backend.findings.models import Timing
from backend.findings.scoring import config, connected, lord_of, planet_strength, reference_houses
from backend.findings.windows import (
    COMING_YEARS,
    add_years,
    coming_phases,
    house_from_moon,
    shown_windows,
    subject_windows,
    tone_timeline,
    type_windows,
    window_horizon,
    year_tones,
)
from backend.i18n.inflect import fill
from backend.narrator import career_section, depth_section, guidance, karma_cards, qa, sensitive
from backend.narrator import questions as topics_of
from backend.narrator.library import BANDS, ROOT, library, sentence_tags
from backend.narrator.rules import tips_in
from backend.narrator.schema import SITUATION, Analysis, Paragraph, Person, Question, Section, Table, section_ids
from backend.narrator.trace import Trace
from backend.narrator.trace import sentences as split_sentences
from backend.narrator.transit_section import phrases as transit_phrases
from backend.narrator.transit_section import transit_section
from backend.narrator.wording import because, rank, variant
from engine.audience import MATTER_AGES, cut_to_life, reader_of
from engine.career import settings as career_settings
from engine.constants import SIGNS
from engine.depth import houses as depth_houses
from engine.depth import load_settings
from engine.depth import natal as depth_natal
from engine.depth import periods as depth_periods
from engine.depth import rules as classical
from engine.depth.context import Context
from engine.models import Chart
from engine.partb.sensitivity import sensitivity
from engine.partb.yogas import rated_yogas

# Below these a section is too thin to be a reading. A10 caps every section at a summary, five sentences and one step.
MIN_WORDS = {
    "personality": 40, "career": 40, "money": 40, "learning": 40, "family": 30, "partnership": 30,
    "health_mind": 40, "question": 40, "plan_12m": 150, "coming_years": 60, "closing": 15,
}  # fmt: skip
MIN_FOCUS_WORDS = 20  # of a focus planet in the planets section
# the natural significator of a question's topic is in narrator/qa.py; here only the report's own sections
AREAS = {
    "personality": "personality", "career": "career", "money": "money", "learning": "learning",
    "family": "family", "partnership": "relationships", "health_mind": "health_mind",
}  # fmt: skip
# the subjects (sentence tags) each section may speak of; None is every subject but health (A9)
SECTION_TAGS = {
    "personality": set(), "career": {"career"}, "money": {"money"}, "learning": {"education"},
    "family": {"home", "children"}, "partnership": {"marriage"}, "health_mind": {"health", "spiritual"},
}  # fmt: skip
# the question type whose windows each section prints: one function, one set of dates per matter (A3)
SECTION_WINDOWS = {
    "career": "career_direction", "money": "money", "learning": "education", "partnership": "marriage",
    "health_mind": "health_habits",
}  # fmt: skip
SECTION_SUBJECT = {"personality": "personality", "family": "home"}
SUBJECT_TAGS = ("career", "money", "education", "marriage", "children", "home", "health", "travel")


def body_limit() -> int:
    """Body sentences of a section between its summary and its step: the report's length setting (A10)."""
    return min(5, max(2, int(os.environ.get("REPORT_BODY_SENTENCES", "5"))))


HARD_HOUSES, GOOD_HOUSES = (6, 8, 12), (1, 4, 5, 7, 9, 10)
SENTENCE_END = re.compile(r"(?<=[.।!?])\s+")


@cache
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "phrases.yaml").read_text(encoding="utf-8"))


@cache
def connectives(lang: str) -> dict:
    return yaml.safe_load((ROOT / lang / "connectives.yaml").read_text(encoding="utf-8"))


def fingerprint(chart: Chart) -> str:
    """The seed of the wording: the same chart always reads the same."""
    values = [chart.lagna.longitude, *(p.longitude for p in chart.planets.values())]
    return hashlib.sha256(json.dumps([round(v, 4) for v in values]).encode()).hexdigest()


def window_text(windows: list[Timing], lang: str, horizon: date, today: date, mark: bool = True) -> str:
    """Windows as printed everywhere: the real start and end of each, "running" when it has begun, and "continues"
    when the end lies past what the section looks at (A1)."""
    out = []
    for t in windows:
        text = f"{i18n.month_year(t.start, lang)} - {i18n.month_year(t.end, lang)}"
        if t.end > horizon:
            text = f"{text} [{phrases()['text']['continues'][lang]}]"
        out.append(f"{text}, {qa.phrases()['time']['running'][lang]}" if mark and t.start <= today else text)
    return "; ".join(out)


# library entries that read a condition of a planet without saying which or where
PLACELESS = frozenset(
    ["combust", "retrograde", *(f"dignity_{d}" for d in ("exalted", "moolatrikona", "own", "friend", "enemy",
                                                          "debilitated", "neecha_bhanga"))]
)


def matter_windows(chart: Chart, report: Report, lang: str, questions=(), person: Person | None = None) -> list[dict]:
    """The dated windows of the matters asked about (and of career and marriage), for the ten-year timeline. A child's
    are those of study; marriage is not raised unasked for someone it does not suit."""
    writer = _Composer(chart, report, person or Person(first_name="-"), lang)
    reader = writer.reader
    always = ("education",) if reader.minor else ("career_direction", *(["marriage"] if reader.may_marry else []))
    asked = [qa.question_type(topics_of.classify(q.text, lang) or "", q.text, q.category, lang, topics_of._found)
             for q in questions]  # fmt: skip
    return [
        {"subject": kind, "start": t.start, "end": t.end}
        for kind in dict.fromkeys([*filter(None, asked), *always])
        for t in writer.type_windows(kind)[0]
    ]


def capital(text: str) -> str:
    return text[:1].upper() + text[1:]


def stop_of(lang: str) -> str:
    return "।" if lang == "hi" else "."


def band_of(value: float) -> str:
    return "strong" if value >= 0.6 else "medium" if value >= 0.45 else "weak"


@dataclass
class Item:
    key: str
    band: str
    reason: str
    planets: tuple[str, ...] = ()
    rank: int = 5  # smaller is told first
    ref: str = ""
    factors: tuple[str, ...] = ()  # the chart facts it speaks of: each is interpreted once in a report
    dasha: str = ""  # the running period's name, told at the head of its sentence


class _Composer:
    anchored = True  # sentences that name no planet or house are led by the placement they rest on

    def __init__(self, chart: Chart, report: Report, person: Person, lang: str) -> None:
        self.chart, self.report, self.person, self.lang = chart, report, person, lang
        self.seed = fingerprint(chart)
        self.library, self.words = library(lang), connectives(lang)
        self.sign_of, self.house, self.sav = reference_houses(chart)
        self.today: date = report.as_of
        # whom the text is for: what does not suit them is not picked, not dated, and at the end not left (suit)
        self.reader = reader_of(chart.birth.birth_date, self.today, person.life, person.activity)
        self.fit = audience.Filter(self.reader, lang)
        # the steps the summary block prints are not given a second time
        self.used: set[str] = guidance.summary_steps(chart, report, lang, self.seed)
        # without a birth time the dasha can be off by years: nothing is composed from it
        self.dasha = [] if chart.time_dependent else chart.running_dasha(self.today)
        self.focus = report.transit.focus if report.transit else []
        self.findings = report.by_id()
        # one tone timeline for every dated window (A3); a report stored without it is given the same one again
        self.tones = report.tones or tone_timeline(chart, self.today, [(t.start, t.end) for t in report.saturn])
        self.links = 0
        self.factors: dict[str, str] = {}  # chart fact -> the title of the section that interpreted it
        self.tips: set[str] = set()
        self.steps_told = 0
        self.asked: dict[tuple, str] = {}  # printed windows -> the matter that printed them first
        self.labels: set[str] = set()  # chart facts already named in a basis line
        self.printed_types: set[str] = set()  # matters whose windows stand above already
        self._windows: dict[str, tuple] = {}
        self.trace = Trace()

    # -- chart-specific depth (change order 11) ------------------------------------------------------------------
    @cached_property
    def depth(self) -> tuple[Context, list[dict]]:
        ctx = Context(self.chart, self.today, load_settings())
        return ctx, depth_houses.analyse(ctx)

    @cached_property
    def career(self) -> career_section.Reader:
        return career_section.Reader(self.chart, self.today, self.lang, self.seed, self.person.experience_years,
                                     self.tones)  # fmt: skip

    def lines(self, *path, **values) -> str:
        """A template of the depth phrases."""
        node = depth_section.phrases()
        for key in path:
            node = node[key]
        return fill(node[self.lang], self.lang, **values)

    def placed_of(self, n: int) -> tuple[str, int]:
        lord = lord_of(self.chart, n)
        return lord, self.house(lord)

    def house_values(self, n: int) -> dict:
        x = self.depth[1][n - 1]
        lord = x["lord"]["planet"]
        return {"h": self.house_name(n), "p": self.planet(lord), "placed": self.house_name(x["lord"]["house"]),
                "sav": i18n.num(x["sav"], self.lang), "v": self.lines("value", x["verdict"])}  # fmt: skip

    def led(self, planet: str, text: str) -> str:
        """`text`, then where the planet it rests on stands, in brackets."""
        return because(text, self.placed_reason(planet), self.lang)

    def placed_reason(self, planet: str) -> str:
        return self.lines("line", "placed_reason", p=self.planet(planet), placed=self.house_name(self.house(planet)))

    def theme(self, house: int) -> str:
        """What a house stands for, in daily words."""
        return self.fit.terms(transit_phrases()["houses"][house][self.lang])

    def themes_of(self, planet: str) -> str:
        """What the houses a period lord brings forward stand for."""
        ruled = [n for n in range(1, 13) if lord_of(self.chart, n) == planet]
        names = [self.theme(n) for n in dict.fromkeys([self.house(planet), *ruled])]
        also = {"mr": "; तसेच ", "hi": "; साथ ही ", "en": "; also "}[self.lang]
        return names[0] if len(names) == 1 else f"{'; '.join(names[:-1])}{also}{names[-1]}"

    # -- small tools ---------------------------------------------------------------------------------------------
    def order(self, *parts) -> int:
        return rank(self.seed, *parts)

    def action(self, rule_ids, *salt) -> tuple[str, list[str]]:
        """(step, rule ids) of the first of these rules whose step is not used yet: the guidance library's words,
        else the rule's own."""
        for rule in filter(None, map(classical.get, rule_ids)):
            found = guidance.record(rule["id"])
            choices = (found or {}).get("actions", {}).get(self.lang) or []
            order = sorted(range(len(choices)), key=lambda i: self.order(rule["id"], i, *salt))
            choices = [*choices, (rule.get("action") or {}).get(self.lang, "")]  # the rule's own words come last
            for i in [*order, len(choices) - 1]:
                fits = depth_section.usable(choices[i], self.lang) and not tips_in(choices[i], self.lang)
                if choices[i] and choices[i] not in self.used and fits and self.fit.fits(choices[i]):
                    self.used.add(choices[i])
                    return choices[i], [rule["id"]]
        return "", []

    def accepts(self, key: str, band: str, i: int, section: str) -> bool:
        """Whether a library sentence may stand in a section: its tags (A9) and no lifestyle tip outside health,
        or a second time (A10)."""
        tags = set(sentence_tags()[key][band][i])
        if "removed" in tags:
            return False
        text = self.library[key][band][i]
        if not self.fit.fits(text):
            return False
        tips = set(tips_in(text, self.lang))
        if tips and (section != "health_mind" or self.tips & tips):
            return False
        allowed = SECTION_TAGS.get(section)
        if allowed is None:
            return section == "health_mind" or "health" not in tags
        if "health" in tags and "health" not in allowed:
            return False
        spoken = {t for t in SUBJECT_TAGS if topics_of.on_subject(text, t, self.lang)}
        return (tags == {"general"} or bool(tags & allowed)) and (not spoken or bool(spoken & (allowed | tags)))

    def pick(self, key: str, band: str, section: str = "", own: bool = False) -> str:
        """An unused sentence of the entry; the band asked for first. `own` asks for one tagged with the section's
        own subject."""
        entry = self.library[key]
        subjects = SECTION_TAGS.get(section) or set()
        for name in (band, *(b for b in BANDS if b != band)):
            variants = entry[name]
            for i in sorted(range(len(variants)), key=lambda i: self.order(key, name, i)):
                if own and subjects and not subjects & set(sentence_tags()[key][name][i]):
                    continue
                if variants[i] not in self.used and self.accepts(key, name, i, section):
                    self.used.add(variants[i])
                    self.tips.update(tips_in(variants[i], self.lang))
                    return variants[i]
        return ""

    def phrase(self, *path) -> str:
        node = phrases()
        for key in path:
            node = node[key]
        return node[self.lang]

    def why(self, kind: str, **values) -> str:
        return fill(self.words["reason"][kind], self.lang, **values)

    def lower(self, sentence: str) -> str:
        first = sentence.split(" ", 1)[0]
        return sentence[0].lower() + sentence[1:] if self.lang == "en" and first != "I" else sentence

    def planet(self, p: str) -> str:
        return i18n.planet(p, self.lang)

    def period(self, lord: str, level: str) -> str:
        """A dasha period with its level (A2)."""
        level = {"maha": "mahadasha", "antar": "antardasha"}.get(level, level)
        return i18n.period_name(lord, level, self.lang)

    def house_name(self, n: int) -> str:
        return i18n.house(n, self.lang)

    def strength(self, planet: str) -> float:
        return planet_strength(self.chart, planet)

    def sav_band(self, n: int) -> str:
        return "strong" if self.sav(n) >= 30 else "medium" if self.sav(n) >= 25 else "weak"

    # -- items ---------------------------------------------------------------------------------------------------
    def lord_item(self, n: int, rank: int = 0) -> Item:
        lord = lord_of(self.chart, n)
        placed = self.house(lord)
        reason = self.why("lord", house=self.house_name(n), placed=self.house_name(placed))
        return Item(f"lord_{n}_in_{placed}", band_of(self.strength(lord)), reason, (lord,), rank,
                    factors=(f"lord:{n}", f"house:{lord}"))

    def placed_item(self, planet: str, rank: int = 2) -> Item:
        n = self.house(planet)
        reason = self.why("house", planet=self.planet(planet), house=self.house_name(n))
        return Item(f"{planet}_house_{n}", band_of(self.strength(planet)), reason, (planet,), rank,
                    factors=(f"house:{planet}",))

    def sign_item(self, planet: str, rank: int = 7) -> Item:
        sign = self.chart.planets[planet].sign
        reason = self.why("sign", planet=self.planet(planet), sign=i18n.sign(sign, self.lang))
        return Item(f"{planet}_sign_{SIGNS[sign]}", band_of(self.strength(planet)), reason, (planet,), rank,
                    factors=(f"sign:{planet}",))

    def condition_items(self, planet: str, rank: int = 6) -> list[Item]:
        p, out = self.chart.planets[planet], []
        cancelled = any(
            y.id == "neecha_bhanga" and y.status == "present" and y.planets[0] == planet for y in self.chart.yogas
        )
        if p.dignity != "neutral":
            if p.dignity == "debilitated" and cancelled:
                key, value = "dignity_neecha_bhanga", i18n.name("yogas", "neecha_bhanga", self.lang)
            else:
                key, value = f"dignity_{p.dignity}", i18n.dignity_name(p.dignity, self.lang)
            reason = self.why("dignity", planet=self.planet(planet), value=value)
            out.append(Item(key, band_of(self.strength(planet)), reason, (planet,), rank,
                            factors=(f"dignity:{planet}",)))
        for flag, on in (("combust", p.combust), ("retrograde", p.retrograde and planet not in ("rahu", "ketu"))):
            if on:
                reason = self.why(flag, planet=self.planet(planet))
                out.append(Item(flag, band_of(self.strength(planet)), reason, (planet,), rank,
                                factors=(f"{flag}:{planet}",)))
        return out

    def sav_item(self, n: int, rank: int = 5) -> Item:
        return Item(f"sav_house_{n}", self.sav_band(n), self.why("sav", house=self.house_name(n)), (), rank,
                    factors=(f"sav:{n}",))

    @cached_property
    def weak_yogas(self) -> set[tuple[str, frozenset]]:
        return {(y.id, frozenset(y.planets)) for y in rated_yogas(self.chart) if y.strength == "weak"}

    def yoga_items(self, area: str) -> list[Item]:
        out = []
        for f in sorted(self.report.findings, key=lambda f: -f.strength):
            if f.area != area or not f.basis.yoga or f.supporting:
                continue
            key = "yoga_parivartana_dainya" if f.plain_key == "yoga.dainya" else f"yoga_{f.basis.yoga}"
            why = self.why("yoga", yoga=i18n.name("yogas", f.basis.yoga, self.lang),
                           planets="-".join(map(self.planet, f.basis.planets)))  # fmt: skip
            # a yoga rated weak (B6) is never worded as a major promise, nor told ahead of the rest
            weak = (f.basis.yoga, frozenset(f.basis.planets)) in self.weak_yogas
            band, rank = ("weak", 5) if weak else (band_of(f.strength), 1)
            out.append(Item(key, band, why, tuple(f.basis.planets), rank, f.id,
                            (f"yoga:{f.basis.yoga}:{'-'.join(f.basis.planets)}",)))
        return out

    def dasha_items(self, houses: tuple[int, ...], rank: int = 3) -> list[Item]:
        out = []
        for level, period in zip(("maha", "antar"), self.dasha, strict=False):
            lord = period.lord
            if houses and not connected(self.chart, lord, list(houses)):
                continue
            name = self.period(lord, level)
            ruled = [n for n in range(1, 13) if lord_of(self.chart, n) == lord]
            chosen = next((n for n in ruled if n in houses), ruled[0] if ruled else None)
            band = band_of(self.strength(lord))
            factors = (f"{level}:{lord}",)
            if chosen:
                out.append(Item(f"{level}_rules_{chosen}", band, name, (lord,), rank, factors=factors, dasha=name))
            out.append(Item(f"{level}_in_{self.house(lord)}", band, name, (lord,), rank, factors=factors, dasha=name))
        return out

    def gochara(self, planet: str, reference: str, n: int, bindus: int | None = None, rank: int = 4) -> Item:
        band = "medium" if bindus is None else "strong" if bindus >= 5 else "weak" if bindus <= 2 else "medium"
        kind = f"transit_{reference}"
        reason = self.why(kind, planet=self.planet(planet), house=self.house_name(n))
        return Item(f"{planet}_from_{reference}_{n}", band, reason, (planet,), rank)

    def transit_item(self, planet: str, reference: str, rank: int = 4) -> Item:
        now = next(x for x in self.report.transit.planets if x.id == planet)
        reference = "moon" if self.chart.time_dependent else reference
        base = self.chart.moon_sign if reference == "moon" else self.sign_of(1)
        return self.gochara(planet, reference, (now.sign - base) % 12 + 1, now.bav_bindus, rank)

    def work_items(self, area: str) -> list[Item]:
        if area == "career":
            hours = "hours_long" if self.person.hours_per_day >= 10 else "hours_normal"
            activity = f"work_{self.person.activity}"
            return [Item(activity, "medium", self.why("work"), rank=2, factors=("activity",)),
                    Item(hours, "medium", self.why("work"), rank=4, factors=("hours",))]  # fmt: skip
        if area == "health_mind":
            return [Item(f"exercise_{self.person.exercise}", "medium", self.why("habits"), rank=2,
                         factors=("exercise",)),
                    Item(f"meditation_{self.person.meditation}", "medium", self.why("habits"), rank=2,
                         factors=("meditation",))]  # fmt: skip
        return []

    def area_items(self, area: str) -> list[Item]:
        """What may be said in a section, in order of importance."""
        spec = config()["areas"][area]
        houses, karaka = tuple(spec["houses"]), spec["karaka"]
        running = {d.lord for d in self.dasha[:2]}
        if area == "personality":
            lord = lord_of(self.chart, 1)
            items = [self.lord_item(1), self.sign_item("moon", 1), *self.yoga_items(area),
                     *(self.placed_item(p) for p in self.chart.planets if self.house(p) == 1),
                     self.sign_item(lord, 2), self.sign_item("sun", 3), *self.dasha_items((1,), 2),
                     *self.condition_items(lord, 3), self.placed_item("moon", 4), self.placed_item("sun", 5),
                     self.sav_item(1, 6), self.placed_item(lord, 7), self.sign_item("jupiter", 9)]  # fmt: skip
        else:
            items = [self.lord_item(n, 0 if i == 0 else 2) for i, n in enumerate(houses)]
            items += self.yoga_items(area) + self.work_items(area)
            for n in houses:
                items += [self.placed_item(p) for p in self.chart.planets if self.house(p) == n]
            items += self.dasha_items(houses, 2)
            items += [self.placed_item(karaka, 4), self.sign_item(karaka)]
            items += [self.sav_item(n, 5 + i) for i, n in enumerate(houses)]
            for n in houses:
                lord = lord_of(self.chart, n)
                items += self.condition_items(lord) + [self.sign_item(lord, 8), self.placed_item(lord, 8)]
            if self.report.transit:
                for p in ("jupiter", "saturn"):
                    item = self.transit_item(p, "lagna")
                    if int(item.key.rsplit("_", 1)[1]) in houses:
                        items.append(Item(item.key, item.band, item.reason, item.planets, 6,
                                          factors=(f"transit:{p}",)))  # fmt: skip
        unique = {(i.key, i.factors): i for i in items}.values()
        return sorted(unique, key=lambda i: (i.rank, not set(i.planets) & set(self.focus),
                                             not set(i.planets) & running))  # fmt: skip

    @cached_property
    def strong_yogas(self) -> set[tuple[str, frozenset]]:
        return {(y.id, frozenset(y.planets)) for y in rated_yogas(self.chart) if y.strength == "strong"}

    def yoga_record(self, item: Item) -> dict | None:
        """The library's record of a yoga item: yg.<id>.strong for a strong yoga, .mild for a moderate or weak one;
        Parivartana dainya shares the Parivartana record."""
        if not item.key.startswith("yoga_"):
            return None
        key = item.key.removeprefix("yoga_").removesuffix("_dainya")
        strong = (key, frozenset(item.planets)) in self.strong_yogas
        return guidance.record(f"yg.{key}.{'strong' if strong else 'mild'}")

    def take(self, items: list[Item], section: str, limit: int) -> list[tuple[str, Item]]:
        """Sentences in order of importance, one dasha sentence at most, each chart fact once in the report. Those
        that name the section's own subject are taken before general ones."""
        out: list[tuple[int, str, Item]] = []
        for own in (True, False):
            for n, item in enumerate(items):
                if len(out) >= limit:
                    break
                if any(f in self.factors for f in item.factors) or (item.dasha and any(x.dasha for *_, x in out)):
                    continue
                found = self.yoga_record(item)
                if found and (text := guidance.choose(found, "alt", self.lang, self.seed, turn=1)) in self.used:
                    continue
                if found and self.fit.fits(text):
                    self.used.add(text)
                else:
                    text = self.pick(item.key, item.band, section, own)
                if text:
                    self.factors.update(dict.fromkeys(item.factors, section))
                    # a sentence that names neither a planet nor a house is said with the placement it rests on
                    if not self.anchored:
                        pass
                    elif item.key.startswith("sav_house_"):
                        text = self.led(lord_of(self.chart, int(item.key.rsplit("_", 1)[1])), text)
                    elif (item.key in PLACELESS or item.key.startswith("yoga_")) and item.planets:
                        text = self.led(item.planets[0], text)
                    self.trace.add(text, [f"c.lib.{item.key}.{item.band}", *(f"c.{f}" for f in item.factors)])
                    out.append((n, text, item))
        return [(text, item) for _, text, item in sorted(out, key=lambda row: row[0])]

    def combination(self, n: int, section: str) -> tuple[str, str]:
        """Where the house's support and its lord's strength meet or pull apart, the net result and what to do."""
        lord = lord_of(self.chart, n)
        ability, support = self.strength(lord), self.sav_band(n)
        kind = (
            "house_strong_lord_weak" if support == "strong" and ability < 0.45
            else "house_weak_lord_strong" if support == "weak" and ability >= 0.6
            else "both_strong" if support == "strong" and ability >= 0.6
            else "both_weak" if support == "weak" and ability < 0.45
            else ""
        )  # fmt: skip
        if not kind or f"sav:{n}" in self.factors:
            return "", ""
        choices = self.words["combine"][kind]
        for i in sorted(range(len(choices)), key=lambda i: self.order(kind, n, i)):
            if choices[i] not in self.used:
                self.used.add(choices[i])
                self.factors[f"sav:{n}"] = section
                self.trace.add(choices[i], [f"c.house.{n}.combine.{kind}"])
                return choices[i], self.why("sav", house=self.house_name(n))
        return "", ""

    # -- sections ------------------------------------------------------------------------------------------------
    def say(self, *path) -> str:
        node = qa.phrases()
        for key in path:
            node = node[key]
        return node[self.lang]

    def basis_line(self, labels: list[str]) -> list[Paragraph]:
        """The chart facts of a section, once, at its end."""
        if not labels:
            return []
        labels = list(dict.fromkeys(labels))
        for i, label in enumerate(labels):
            if label in self.labels and not label.startswith(self.timing_heads()):
                labels[i] = fill(self.say("basis", "back"), self.lang, what=label)
        self.labels.update(labels)
        text = f"{self.say('basis', 'label')}: {'; '.join(labels)}{stop_of(self.lang)}"
        return [Paragraph(text=text, kind="basis")]

    def timing_heads(self) -> tuple[str, ...]:
        """How the lines about timing begin: those name no chart fact."""
        keys = ("dasha", "transit", "provisional")
        return tuple(self.say("basis", k).split("{")[0] for k in keys)

    def assemble(
        self, summary: str, body: list[str], step: str, labels: list[str], refs: list[str] | None = None,
        notes: list[str] | None = None,
    ) -> list[Paragraph]:
        """Summary and reasons, then timing, then the one practical step, then the facts they rest on."""
        notes = notes or []
        out = [Paragraph(text=" ".join([summary, *body[:3]]), basis_refs=refs or [])]
        if rest := [*body[3:], *notes]:
            out.append(Paragraph(text=" ".join(rest), basis_refs=refs or []))
        out.append(Paragraph(text=step, basis_refs=refs or []))
        return out + self.basis_line(labels)

    def join_body(self, sentences: list[tuple[str, Item]]) -> list[str]:
        """The running period a sentence rests on is named after it, in brackets."""
        return [because(text, item.dasha, self.lang) if item.dasha else text for text, item in sentences]

    def type_windows(self, kind: str) -> tuple[list[Timing], list[Timing], date | None]:
        """The dated windows of a question type, computed once per report (A3), within the person's life and the ages
        at which the matter is dated."""
        if kind not in self._windows:
            good, care, review = type_windows(
                self.chart, self.tones, self.today, qa.core_planets(self.chart, kind),
                qa.care_lords(self.chart, kind), qa.target_signs(self.chart, kind),
                [(t.start, t.end) for t in self.report.saturn],
            )  # fmt: skip
            good, care = self.of_age(good, kind), self.of_age(care, kind)
            self._windows[kind] = good, care, None if self.not_read(kind) else review
        return self._windows[kind]

    def not_read(self, kind: str) -> bool:
        """A matter that is not dated at this person's age."""
        return self.reader.too_young_for(kind) or self.reader.past_age_for(kind)

    def of_age(self, found: list[Timing], kind: str) -> list[Timing]:
        """Only a window that crosses an edge of the person's life or of the matter's ages is cut."""
        if self.not_read(kind):
            return []
        out = []
        for t in found:
            if cut := cut_to_life(t.start, t.end, self.chart.birth.birth_date, kind):
                out.append(t if cut == (t.start, t.end) else t.model_copy(update={"start": cut[0], "end": cut[1]}))
        return out

    def windows(self, subject: str) -> list[Timing]:
        """The windows of a matter that has no question type: home, spiritual practice, timing, the person."""
        return self.of_age(subject_windows(self.chart, self.tones, self.today, subject), "")

    def timing_line(self, key: str, matter: str, windows: list[Timing]) -> str:
        again = f"{key}:{matter}" in self.printed_types
        self.printed_types.add(f"{key}:{matter}")
        periods = window_text(windows, self.lang, window_horizon(self.today), self.today)
        name = f"{key}_again" if again else key
        choices = self.say_all("time", name)
        line = fill(choices[self.order(name, matter) % len(choices)][self.lang], self.lang,
            matter=self.say("matter", matter), periods=periods
        )
        line = capital(line)
        return self.trace.add(line, [f"c.window.{matter}.{key}"])

    def opener(self, area: str) -> str:
        """What the area means for this person, then the lord it rests on."""
        house = config()["areas"][area]["houses"][0]
        x = self.depth[1][house - 1]
        values = self.house_values(house)
        reason = self.lines("report", "opener_reason", **values)
        found = None if self.chart.time_dependent else guidance.record(f"bl.{house:02d}.{x['lord']['house']:02d}")
        rules = []
        text = guidance.choose(found, "alt", self.lang, self.seed, turn=1) if found else ""
        if text and text not in self.used and depth_section.usable(text, self.lang) and self.fit.fits(text):
            self.used.add(text)
            rules = found.get("rule_ids") or []
            line = f"{self.person.first_name}, {self.lower(text)}"
        else:
            line = variant(f"opener_{x['verdict']}", self.seed, self.lang, area, name=self.person.first_name,
                           theme=self.theme(house))  # fmt: skip
        line = because(line, reason, self.lang)
        return self.trace.add(line, x["condition_ids"], rules)

    def area_step(self, area: str) -> str:
        """The action of the rule for where the area's lord stands; without a birth time (no such rule) the area's
        own step, said with the placement."""
        houses = config()["areas"][area]["houses"]
        n = houses[-1] if area == "health_mind" else houses[0]  # health and personality both start at the lagna
        x = self.depth[1][n - 1]
        action, ids = self.action(x["rule_ids"], area)
        if action:
            line = because(action, self.lines("report", "step_reason", h=self.house_name(n)), self.lang)
            return self.trace.add(line, x["condition_ids"], ids)
        context = self.phrase("text", "long_hours") if area == "career" and self.person.hours_per_day >= 10 else ""
        line = self.led(x["lord"]["planet"], fill(self.phrase("areas", area, "action"), self.lang, context=context))
        return self.trace.add(line, x["condition_ids"])

    def area(self, sid: str) -> list[Paragraph]:
        area = AREAS[sid]
        head_house = config()["areas"][area]["houses"][0]
        notes: list[str] = []
        labels: list[str] = []
        limit = body_limit()
        if area == "personality":
            if self.chart.time_dependent:
                notes.append(self.trace.add(self.phrase("text", "unknown_time"), ["c.time_unknown"]))
            if self.chart.lagna.near_border:
                notes.append(self.trace.add(self.phrase("text", "near_border"), ["c.lagna.near_border"]))
        if sid == "health_mind" and (saturn := self.saturn()):
            notes.append(self.trace.add(saturn, ["c.saturn.period"]))
            labels.append(self.say("basis", "saturn"))
        kind = SECTION_WINDOWS.get(sid)
        if kind:
            listed = self.type_windows(kind)[0]
            matter = kind
        else:
            matter = SECTION_SUBJECT[sid]
            listed = shown_windows(self.windows(matter), "support", self.today, 3)
        if listed:
            spans = tuple((t.start, t.end) for t in listed)
            if spans in self.asked:  # the same dates stand above: say so, do not print them again
                pass  # no line only to say that there is nothing new to say
            else:
                self.asked[spans] = matter
                notes.append(self.timing_line("good", matter, listed))
        limit = max(1, limit - len(notes))
        primary = f"lord:{head_house}"
        back = self.factors.get(primary)
        extra: list[str] = []
        if back and limit > 1:  # the fact is told already: refer back, do not read it anew
            what = self.why("lord", house=self.house_name(head_house),
                            placed=self.house_name(self.house(lord_of(self.chart, head_house))))  # fmt: skip
            line = variant("back", self.seed, self.lang, sid, title=self.phrase("titles", back))
            line = because(line + stop_of(self.lang), what, self.lang)
            extra.append(self.trace.add(line, [f"c.house.{head_house}.lord.{lord_of(self.chart, head_house)}"]))
            labels.append(fill(self.say("basis", "back"), self.lang, what=what))
            limit -= 1
        sentences = self.take(self.area_items(area), sid, limit)
        labels += [item.reason for _, item in sentences if item.reason]
        body = extra + self.join_body(sentences)
        if len(sentences) + len(extra) < limit:
            text, label = self.combination(head_house, sid)
            if text:
                body.append(text)
                labels.append(label)
        if not labels:  # nothing further is read: the section still rests on its house
            labels.append(self.why("lord", house=self.house_name(head_house),
                                   placed=self.house_name(self.house(lord_of(self.chart, head_house)))))  # fmt: skip
        refs = [f"{area}_overall", *(item.ref for _, item in sentences if item.ref)]
        return self.assemble(self.opener(area), body, self.area_step(area), labels, refs, notes)

    def saturn(self) -> str:
        for f in self.report.findings:
            if f.id.startswith("saturn_"):
                kind, spans = f.plain_key.split(".")[1], f.timing
                today = self.report.as_of
                label = i18n.name("terms", kind, self.lang)

                def dates(start: date, end: date) -> str:
                    return f"{i18n.month_year(start, self.lang)} - {i18n.month_year(end, self.lang)}"

                running = any(t.start <= today < t.end for t in spans)
                # between two passes the period has begun, so it is not only "ahead"
                state = "" if running else "_break" if spans[0].start <= today else "_ahead"
                sentence = self.phrase("saturn", f"{kind}{state}")
                told = f"{label}: {dates(spans[0].start, spans[-1].end)}"
                breaks = [
                    dates(a.end, b.start)
                    for a, b in zip(spans, spans[1:], strict=False)
                    if b.start > today and (b.start - a.end).days > 31
                ]
                if breaks:
                    told += ", " + fill(self.phrase("saturn", "break"), self.lang, breaks=", ".join(breaks))
                return because(sentence, told, self.lang)
        return ""

    def reason_sentence(self, c: qa.Condition) -> tuple[str, str, str]:
        """(sentence, factor, basis label) of a true condition; no wording is used twice in a report."""
        house = self.house_name(c.house) if c.house else ""
        values = {
            "h": house, "p": self.planet(c.planet) if c.planet else "",
            "p2": self.planet(c.other) if c.other else "",
            "v": self.say("varga", c.varga) if c.varga else "",
            "y": i18n.name("yogas", c.yoga, self.lang) if c.yoga else "",
        }  # fmt: skip
        if c.varga:
            factor, key = f"varga:{c.varga}:{c.planet}", "varga"
        elif c.yoga:
            factor, key = f"yoga:{c.yoga}", "yoga"
        elif c.other:
            factor, key = f"pair:{c.planet}:{c.other}", "pair"
        elif c.kind in ("hs", "c_weak_house"):
            factor, key = f"sav:{c.house}", "sav"
        elif c.kind in ("benefic_house", "c_malefic", "c_home_ties"):
            factor, key = f"influence:{c.house}", "house"
        elif c.kind == "c_saturn":
            factor, key = "transit:saturn", "saturn"
        elif c.kind in ("in_house", "c_lord_in") or not c.house or c.house == self.house(c.planet or "sun"):
            factor, key = f"house:{c.planet}", "planet"
        else:
            factor, key = f"lord:{c.house}", "lord"
        choices = self.say_all("reason", c.kind)
        order = sorted(range(len(choices)), key=lambda i: self.order(c.kind, c.planet, c.house, i))
        texts = [capital(fill(choices[i][self.lang], self.lang, **values)) for i in order]
        texts = [x for x in texts if x not in self.used]
        if not texts:
            return "", factor, ""
        # new words before the same words with another reason
        text = next((x for x in texts if x.split(" (")[0] not in self.used), texts[0])
        self.used.add(text.split(" (")[0])
        self.trace.add(text, [f"c.qa.{c.kind}.{c.planet or ''}.{c.house or ''}"])
        return text, factor, fill(self.say("basis", key), self.lang, **values)

    def say_all(self, *path) -> list[dict]:
        node = qa.phrases()
        for key in path:
            node = node[key]
        return node

    def question(self, question: Question, number: int = 1) -> Section:
        lang = self.lang
        if withheld := sensitive.kind_of(question.text):  # before any topic, also one the user chose
            title = f"{self.phrase('titles', 'question')}: {question.text}"
            section = sensitive.section(withheld, number, title, lang)
            self.trace.add(section.paragraphs[0].text, [f"c.question.{sensitive.WITHHELD}"])
            return section
        chosen = question.topic or topics_of.classify(question.text, lang)
        choices: list[str] = []
        if chosen is None:
            choices = list(topics_of.closest(question.text, lang, question.category))
            chosen = choices[0]
        kind = qa.question_type(chosen, question.text, question.category, lang, topics_of._found)
        route = self.work_route(question.text, chosen)
        if (matter := next((m for m in (route, kind, chosen) if m in MATTER_AGES), "")) and self.not_read(matter):
            return self.aside(question, number, chosen, matter)
        if route:
            return self.work_answer(question, number, chosen, choices, route)
        intent, months = topics_of.intent(question.text, lang)
        year = topics_of.asked_year(question.text, lang)
        if year is not None and not self.today.year <= year <= self.today.year + 4:
            year = None
        if year and intent != "months":
            intent = "year"
        found: list[qa.Condition] = []
        review = None
        if kind:
            running = any(t.start <= self.today < t.end for t in self.report.saturn)
            found = qa.conditions(self.chart, kind, running, house_from_moon(self.chart, "saturn", self.today))
            good, care, review = self.type_windows(kind)
            matter = kind
        else:
            matter = chosen
            windows = self.windows(chosen)
            good = shown_windows(windows, "support", self.today, 3)
            care = shown_windows(windows, "prepare", self.today, 2)
        labels: list[str] = []
        # 1. the direct answer
        work = self.career if kind in career_section.KIND_DOMAINS and self.career.known_time else None
        if work and kind != "career_direction":  # one verdict for work and trade: the weighed rules' (C3)
            domain = "trade" if kind == "business" else "job"
            result = career_section.RESULT[work.r["domains"][domain]["verdict"]]
        if kind == "career_direction":
            planets = qa.career_planets(self.chart)
            fields = [self.say("fields", p) for p in planets[:2]]
            if work and (named := work.fields()):
                fields = [", ".join(named)]
            answer = fill(self.say("fields", "lead"), lang, fields="; ".join(fields))
            labels += [fill(self.say("basis", "planet"), lang, p=self.planet(p)) for p in planets[:2]]
        elif kind:
            result = result if work else qa.verdict(self.chart, kind, found)  # worded below, with the reasons
            answer = ""
        else:
            answer = self.say("open")
        asked = [f"c.question.{kind or chosen}", *(f"c.house.{n}.lord.{lord_of(self.chart, n)}"
                                                   for n in (qa.TYPES[kind][0][:1] if kind else ()))]  # fmt: skip
        self.trace.add(answer, asked)
        # 3. timing
        notes: list[str] = []
        printed = list(good)
        if good:
            notes.append(self.timing_line("good", matter, good))
        else:
            key, values = "none", {}
            if review:
                key, values = "none_review", {"date": i18n.month_year(review, lang)}
            notes.append(fill(self.say("time", key), lang, matter=self.say("matter", matter), **values))
        if good and intent in ("year", "months"):
            after = date(year + 1, 1, 1) if year else add_years(self.today, max(1, months // 12))
            first = date(year, 1, 1) if year else self.today
            inside = any(t.start < after and t.end > first for t in good)
            notes.append(self.say("time", "asked_yes" if inside else "asked_no"))
        if care and kind != "health_habits" and len(notes) < 3 and not work:
            notes.append(self.timing_line("care", matter, care))
            printed += care
        if printed:  # two matters with the same periods: say why
            spans = tuple(sorted((i18n.month_year(t.start, lang), i18n.month_year(t.end, lang)) for t in printed))
            if (first_matter := self.asked.setdefault(spans, matter)) != matter:
                if work:  # the dates stand above: they are not listed a second time (the Antardasha follows)
                    notes.clear()
                    printed = []
                notes.append(fill(self.say("time", "same"), lang, other=self.say("matter", first_matter)))
        if choices:
            names = self.words["topics"]
            notes.append(fill(self.say("choose"), lang, first=names[choices[0]], second=names[choices[1]]))
        # 2. reasons: supports first, then what asks for care
        limit = body_limit() - len(notes) - (1 if self.chart.time_dependent else 0)
        body: list[str] = []
        if kind == "business" and limit > 1 and not work:
            body.append(self.trace.add(self.say("lean", qa.lean(self.chart)), asked))
            limit -= 1
        picked = 0
        cares = [c for c in found if c.care]
        told: set[str] = set()  # conditions read out as reasons: the answer does not give their advice twice
        if check := self.varga_condition(kind, found):  # the divisional chart is read in every answer it serves
            text, factor, label = self.reason_sentence(check)
            if text and limit > 0:
                self.used.add(text)
                labels.append(label)
                self.factors.setdefault(factor, f"question_{number}")
                body.append(text)
                told.add(check.kind)
                picked += 1
            found = [c for c in found if not c.varga]
        if work:  # both sides of the weighed rules in place of the single-factor reasons, then the Antardasha
            lines, extra = self.both_sides(kind, work, number)
            body += lines
            labels += extra
            # the choice of topic, or a dated note beside the Antardasha, needs a sentence: both sides share one
            if (choices or len(notes) > 1) and len(body) > 1:
                body[-2:] = [self.one_sentence(body[-2], body[-1])]
            if ad := self.antardasha_line("ad", work, number):
                notes.append(ad)
            found = []
        # one planet is not called strong and, two lines on, under strain
        strained = {c.planet for c in found if c.kind == "c_afflicted"}
        found = [c for c in found if c.kind not in ("well", "dignified") or c.planet not in strained]
        for care_side, most in ((False, 2), (True, 1)):
            count = 0
            # facts not yet told in the report come first
            side = sorted((c for c in found if c.care is care_side),
                          key=lambda c: self.reason_factor(c) in self.factors)  # fmt: skip
            most = min(most, max(0, limit - picked - (0 if care_side else 1 * any(c.care for c in found))))
            for c in side:
                if count >= most:
                    break
                text, factor, label = self.reason_sentence(c)
                if not text:
                    continue
                self.used.add(text)
                labels.append(label)
                self.factors.setdefault(factor, f"question_{number}")
                body.append(text)
                told.add(c.kind)
                count += 1
                picked += 1
        if kind and kind != "career_direction":
            needs = list(dict.fromkeys(self.say("need", c.kind) for c in cares if c.kind not in told))[:2]
            needs = needs or [self.say("verdict", kind, "needs")]
            joint = {"mr": "; तसेच ", "hi": "; साथ ही ", "en": "; also "}[lang]
            choices_ = [self.say_all("verdict", kind, result), *self.say_all("verdict_any", result)]
            template = choices_[self.order("verdict", kind, result) % len(choices_)][lang]
            answer = capital(fill(template, lang, needs=joint.join(needs), matter=self.say("matter", kind)))
            answer = self.led(lord_of(self.chart, qa.TYPES[kind][0][0]), answer)
        periods = [t for t in [*good, *care] if t.dasha]
        if self.chart.time_dependent:
            labels.append(self.say("basis", "provisional"))
        elif periods:
            pairs = [t.dasha[i : i + 2] for t in periods[:3] for i in range(0, len(t.dasha), 2)]
            names = dict.fromkeys(i18n.dasha_label(x, lang) for x in pairs)
            if len(names) > 3:  # a long stretch of periods is named by its Mahadashas alone
                names = dict.fromkeys(i18n.dasha_label(x[:1], lang) for x in pairs)
            labels.append(fill(self.say("basis", "dasha"), lang, dashas=", ".join(names)))
        else:
            labels.append(self.say("basis", "transit"))
        # what was told of the dates and the choice of topic rests on the question and the chart's windows
        for note in notes:
            if not self.trace.find(note):
                self.trace.add(note, [f"c.window.{matter}.asked"])
        self.trace.add(answer, asked)
        # 4. one practical step
        primary = qa.TYPES[kind][0][0] if kind else depth_section.CATEGORY_HOUSE.get(question.category, 1)
        spoken_houses = qa.TYPES[kind][0] if kind else (primary,)
        house_rules = [r for n in spoken_houses for r in self.depth[1][n - 1]["rule_ids"]]
        step, ids = self.action(house_rules, "question", number)
        if not step or chosen == "trading":  # the trading caution is never replaced
            step, ids = self.say("step", "money_trading" if chosen == "trading" else kind or chosen), []
        # the reason is the house the step's rule (bl.<house>.<lord's house>) speaks of, not the question's first
        told_house = int(ids[0].split(".")[1]) if ids and ids[0].startswith("bl.") else primary
        if told_house == primary:
            step = self.led(lord_of(self.chart, primary), step)
        else:
            step = because(step, self.lines("report", "lord_reason", **self.house_values(told_house)), lang)
        self.trace.add(step, asked, ids)
        paragraphs = self.assemble(answer, body, step, labels, notes=notes)
        at = len(paragraphs) - 2 if labels else len(paragraphs) - 1  # before the step
        paragraphs[at:at] = self.situation(kind, question, primary, number)
        title = f"{self.phrase('titles', 'question')}: {question.text}"
        return Section(id=f"question_{number}", title=title, paragraphs=paragraphs, topic=chosen, choices=choices,
                       qtype=kind or "", tables=[Table(id=f"q{number}.{n}", **_table(t))
                                                 for n, t in enumerate(work.tables() if work else [])])  # fmt: skip

    def aside(self, question: Question, number: int, chosen: str, matter: str) -> Section:
        """The answer about a matter that is not read at this age: it says so kindly, gives the dates of study to a
        young person, and advice that suits the reader."""
        asked = ["c.reader.age"]
        answer = audience.aside(self.reader, matter, self.lang, number - 1, self.person.first_name)
        self.trace.add(answer, asked)
        body = [self.trace.add(self.fit.advice(), asked) for _ in range(2)]
        notes = []
        untold = self.reader.minor and "good:education" not in self.printed_types
        if untold and (good := self.type_windows("education")[0]):
            notes.append(self.timing_line("good", "education", good))
        step = (self.say("step", "money_trading") if matter == "trading" and not self.reader.minor else
                self.trace.add(self.fit.advice(), asked))  # fmt: skip
        labels = [self.say("basis", "planet").format(p=self.planet("jupiter"))] if notes else []
        return Section(id=f"question_{number}", title=f"{self.phrase('titles', 'question')}: {question.text}",
                       paragraphs=self.assemble(answer, body, step, labels, notes=notes), topic=chosen)  # fmt: skip

    # -- work and trade (change order 13) ------------------------------------------------------------------------
    def work_route(self, text: str, topic: str) -> str:
        """"compare" for job, business, farming or trade asked together; "trade" for a question about the market."""
        def said(name: str) -> bool:
            return any(topics_of._found(w, text.lower(), self.lang) for w in qa.phrases()["words"][name])

        named = [x for x in ("job", "business", "farming", "trade") if said(f"option_{x}")]
        if len(named) >= 2 and set(named) != {"business", "trade"}:
            return "compare"
        return "trade" if said("market") and topic in ("trading", "money", "career") else ""

    def weigh(self, key: str, number: int, **values) -> str:
        choices = self.say_all("weigh", key)
        return fill(choices[(self.order(key) + number) % len(choices)][self.lang], self.lang, **values)

    def both_sides(self, kind: str, work: career_section.Reader, number: int) -> tuple[list[str], list[str]]:
        """A sentence for and a sentence against, every weight-3 weakening rule among the latter (C3.4)."""
        out: list[str] = []
        used: set[str] = set()
        for polarity, key, limit in (("supporting", "for", 2), ("weakening", "against", 2)):
            texts, hits = work.side(career_section.KIND_DOMAINS[kind], polarity, limit, used)
            line = (self.weigh(key, number, text="; ".join(texts)) if texts
                    else self.weigh(f"none_{key}", number))  # fmt: skip
            out.append(self.trace.add(line, *work.conditions(hits)))
        matter = self.say("matter", "trade" if kind == "trade" else kind)
        return out, [fill(self.say("basis", "weigh"), self.lang, matter=matter, n=i18n.num(number, self.lang))]

    def one_sentence(self, first: str, second: str) -> str:
        """Two sides as one sentence, resting on what both rest on."""
        line = f"{first.rstrip('.।')}; {self.lower(second)}"
        both = [self.trace.find(x) or ([], []) for x in (first, second)]
        return self.trace.add(line, [*both[0][0], *both[1][0]], [*both[0][1], *both[1][1]])

    def antardasha_line(self, group: str, work: career_section.Reader, number: int = 0) -> str:
        """The running Antardasha's reading with its own dates; the size advice follows it for trade (C4.2)."""
        p = work.current_period()
        if not p:
            return ""
        key = f"{group}_{p['verdict']}"
        if key == "trade_favourable" and work.r["domains"]["trade"]["verdict"] == "weak":
            key = "trade_favourable_weak"  # a good period does not call for more size while trade reads weak
        line = self.weigh(key, number, dasha=i18n.dasha_label([p["md"], p["ad"]], self.lang),
                          start=work.date(p["start"]), end=work.date(p["end"]))  # fmt: skip
        return self.trace.add(line, p["condition_ids"], p["rule_ids"])

    def work_answer(self, question: Question, number: int, chosen: str, choices: list[str], route: str) -> Section:
        work, lang = self.career, self.lang
        asked = [f"c.question.{route}"]
        title = f"{self.phrase('titles', 'question')}: {question.text}"
        notes, body, labels, tables = [], [], [], []
        if not work.known_time:
            answer = self.say("verdict", route, "needs_time")
            labels.append(self.say("basis", "provisional"))
        elif route == "compare":
            ranked = work.r["comparison"]["ranked"]
            forms = self.say_all("verdict", "compare", "lead")
            answer = fill(forms[self.order("compare", number) % len(forms)][lang], lang,
                first=work.say("option", ranked[0]["option"]), second=work.say("option", ranked[1]["option"]))
            used: set[str] = set()
            # both sides of the first option, then what weakens the second (C3.3, C3.4)
            for key, x, side in (("for", ranked[0], "supporting"), ("against", ranked[0], "weakening"),
                                 ("against", ranked[1], "weakening")):  # fmt: skip
                hits_ = x[side]
                if side == "weakening":  # every weight-3 rule of the option, not only its three strongest
                    hits_ = [h for d in career_settings()["options"][x["option"]]["domains"]
                             for h in work.r["domains"][d][side]]  # fmt: skip
                    hits_ = list({h["rule_id"]: h for h in hits_}.values())
                texts, hits = work.texts(hits_, 1, used, side == "weakening")
                if texts:
                    lead = work.say("option", x["option"]) + (": " if lang == "en" else " - ")
                    line = self.weigh(key, number, text=lead + "; ".join(texts))
                    body.append(self.trace.add(line, *work.conditions(hits)))
            if ad := self.antardasha_line("ad", work, number):
                notes.append(ad)
            tables = [work.rank_table(), *work.tables()]
            labels.append(fill(self.say("basis", "weigh"), lang, matter=self.say("matter", "compare"),
                                                            n=i18n.num(number, lang)))  # fmt: skip
        else:
            verdict = work.r["domains"]["trade"]["verdict"]
            forms = self.say_all("verdict", "trade", career_section.RESULT[verdict])
            form = forms[self.order("trade", number) % len(forms)][lang]
            answer = fill(form, lang, reading=work.say("verdict", verdict))
            # C3.4: gains and keeping them are two readings, never one "favourable"
            gain, keep = (work.r["domains"][d] for d in ("wealth_gain", "wealth_retention"))
            money = self.weigh("money", number, gain=work.say("verdict", gain["verdict"]),
                               keep=work.say("verdict", keep["verdict"]))  # fmt: skip
            answer = f"{answer.rstrip('.।')}; {money}"
            asked = [*asked, *gain["condition_ids"], *keep["condition_ids"]]
            body, labels = self.both_sides("trade", work, number)
            if ad := self.antardasha_line("trade", work, number):
                notes.append(ad)
            if any(topics_of._found(w, question.text.lower(), lang) for w in qa.phrases()["words"]["hedge"]):
                body.append(self.trace.add(self.weigh("hedge", number), ["c.user.hedged"]))
            if work.r["advice"]["retention"]:
                d = work.r["domains"]["wealth_retention"]
                notes.append(self.trace.add(self.weigh("retain", number), d["condition_ids"], d["rule_ids"]))
            tables = work.tables()
        if len(body) > 2 or (choices and len(body) > 1):
            body[:2] = [self.one_sentence(body[0], body[1])]
        step = self.say("step", route)
        self.trace.add(answer, asked)
        self.trace.add(step, asked)
        paragraphs = self.assemble(answer, body, step, labels, notes=notes)
        at = len(paragraphs) - 2 if labels else len(paragraphs) - 1  # before the step
        paragraphs[at:at] = self.situation("business", question, 10, number)
        if choices:
            names = self.words["topics"]
            line = fill(self.say("choose"), lang, first=names[choices[0]], second=names[choices[1]])
            paragraphs[0].text = f"{paragraphs[0].text} {self.trace.add(line, asked)}"
        return Section(id=f"question_{number}", title=title, paragraphs=paragraphs, topic=chosen, choices=choices,
                       qtype=route, tables=[Table(id=f"q{number}.{n}", **_table(t)) for n, t in enumerate(tables)
                                            if t["rows"]])  # fmt: skip

    def situation(self, kind: str | None, question: Question, primary: int, number: int = 1) -> list[Paragraph]:
        """S9: what the person told of their work and goal, what in the chart supports that plan and what asks for
        care; with nothing told, what detail would help."""
        person = self.person
        told = [i18n.t(person.activity, self.lang)] if person.activity != "other" else []
        told += [person.job_title] if person.job_title else []
        known = i18n.strings()[self.lang]  # the form's codes; anything else a client sends is not printed
        goals = [known[g] for g in person.goals if g.startswith("goal_") and g in known][:2]
        goals += [person.goals_text.strip().rstrip(".।")] if person.goals_text.strip() else []
        if goals:
            told.append(self.lines("report", "goal", goal=", ".join(goals)))
        lord = lord_of(self.chart, primary)
        cond = [f"c.question.{kind or question.category}", f"c.house.{primary}.lord.{lord}",
                f"c.house.{primary}.lord_in.{self.house(lord)}"]  # fmt: skip
        if told:
            line = variant("situation", self.seed, self.lang, primary, turn=number, what="; ".join(told))
            line = because(line, self.lines("report", "lord_reason", **self.house_values(primary)), self.lang)
            out = [self.trace.add(line, [*cond, "c.user.work"])]
        else:
            out = [self.trace.add(self.lines("report", "need_detail"), ["c.user.no_work_or_goal"])]
        houses = self.depth[1]
        spoken = qa.TYPES[kind][0][:3] if kind else (primary,)
        ranked = sorted(spoken, key=lambda n: -houses[n - 1]["score"])
        for key, n, on in (("supports", ranked[0], houses[ranked[0] - 1]["verdict"] != "mild"),
                           ("challenges", ranked[-1], houses[ranked[-1] - 1]["verdict"] != "strong")):  # fmt: skip
            if on and (len(ranked) > 1 or key == "supports" or houses[n - 1]["verdict"] == "mild"):
                line = capital(variant(key, self.seed, self.lang, n, turn=number, theme=self.theme(n)))
                line = because(line, self.lines("report", "lord_reason", **self.house_values(n)), self.lang)
                out.append(self.trace.add(line, houses[n - 1]["condition_ids"]))
        if self.dasha:
            ctx = self.depth[0]
            major, sub = self.dasha[0], self.dasha[1]
            row = depth_section.agreed(self.chart, depth_periods.antardasha_row(ctx, major.lord, sub), self.tones)
            label = i18n.dasha_label([major.lord, sub.lord], self.lang)
            tone = row["verdict"] if row["verdict"] in ("favourable", "care") else "mixed"
            line = because(variant(f"running_{tone}", self.seed, self.lang, turn=number), label, self.lang)
            out.append(self.trace.add(line, row["condition_ids"], row["rule_ids"]))
        keys = {"career_direction": ("amatyakaraka",), "job_change": ("amatyakaraka",),
                "business": ("amatyakaraka",), "marriage": ("darakaraka", "upapada")}.get(kind or "", ())  # fmt: skip
        karakas: list[Paragraph] = []
        if keys:
            jaimini = depth_natal.jaimini_layer(self.depth[0])
            items = {k["karaka"]: k for k in jaimini["karakas"]} | jaimini["points"]
            for key in keys:
                if key not in items:
                    continue
                x = items[key]
                who = (self.planet(x["planet"]) if "planet" in x else i18n.sign(x["sign"], self.lang))
                who = f"{who}, {self.house_name(x['house'])}" if not self.chart.time_dependent else who
                for rule in filter(None, map(classical.get, x["rule_ids"])):
                    found = guidance.record(rule["id"])
                    text = guidance.choose(found, "alt", self.lang, self.seed, turn=1) if found else ""
                    text = text if text and text not in self.used else (rule.get("text") or {}).get(self.lang, "")
                    if text and text not in self.used and depth_section.usable(text, self.lang):
                        self.used.add(text)
                        line = because(text, f"{self.lines('value', key)} {who}", self.lang)
                        self.trace.add(line, x["condition_ids"], [rule["id"]])
                        karakas.append(Paragraph(text=line, kind=SITUATION))
                        break
        # two sentences of reading and one of the karakas: what was told, then what the chart says to it
        rest = [x.rstrip(".।") for x in out[1:]]
        if self.lang == "en":  # after a semicolon the sentence goes on
            rest = rest[:1] + [x[:1].lower() + x[1:] for x in rest[1:]]
        joined = [out[0]] + (["; ".join(rest) + stop_of(self.lang)] if rest else [])
        return [Paragraph(text=" ".join(joined), kind=SITUATION), *karakas]

    def varga_condition(self, kind: str | None, found: list[qa.Condition]) -> qa.Condition | None:
        """What the type's divisional chart says: a true condition of the map, else where the first primary lord
        stands in it. It reads the chart; the verdict uses the map's own conditions only."""
        if not kind or kind == "career_direction" or self.chart.time_dependent or not (varga := qa.TYPES[kind][2]):
            return None
        if own := next((c for c in found if c.varga), None):
            return own
        facts = qa.Facts(self.chart)
        house = qa.TYPES[kind][0][0]
        lord = facts.lord(house)
        name = {"up": "dv_up", "down": "c_dv", "flat": "dv_flat"}[facts.dv(lord, varga)]
        return qa.Condition(name, planet=lord, house=house, varga=varga)

    def reason_factor(self, c: qa.Condition) -> str:
        used, self.used = self.used, set()
        factor = self.reason_sentence(c)[1]
        self.used = used
        return factor

    def transit_plan(self) -> list[Paragraph]:
        """Twelve months from the report's tones (transits over the Moon sign), each with its own step."""
        out = []
        for month in self.report.months:
            text = self.lines("report", "month_moon", sign=i18n.sign(self.chart.moon_sign, self.lang),
                              span=i18n.month_year(month.start, self.lang),
                              tone=self.phrase("tone", month.tone))  # fmt: skip
            out.append(Paragraph(text=self.trace.add(
                text, [f"c.month.moon.{self.chart.moon_sign}", *tone_condition(month.tone)])))
        return out

    def transit_years(self) -> list[Paragraph]:
        """Four years after the month plan from Jupiter and Saturn over the Moon sign."""
        out = []
        saturn = [(t.start, t.end) for t in self.report.saturn]
        for year in year_tones(self.chart, self.today, saturn):
            span = f"{i18n.month_year(year.start, self.lang)} - {i18n.month_year(year.end, self.lang)}"
            text = self.lines("report", "month_moon", sign=i18n.sign(self.chart.moon_sign, self.lang), span=span,
                              tone=self.phrase("tone", year.tone))  # fmt: skip
            out.append(Paragraph(text=self.trace.add(
                text, [f"c.year.moon.{self.chart.moon_sign}", *tone_condition(year.tone)])))
        return out

    def plan(self) -> list[Paragraph]:
        """One paragraph for each month: the tone and what to attend to, then the period and its changes in
        brackets."""
        if self.chart.time_dependent:
            return self.transit_plan()
        out = []
        for turn, month in enumerate(self.report.months):
            lord = month.dasha[-1]
            span = i18n.month_year(month.start, self.lang)
            text = variant("month", self.seed, self.lang, turn=turn, span=span,
                           tone=self.phrase("tone", month.tone), themes=self.themes_of(lord))  # fmt: skip
            facts, changed = self.plan_dates(month, not out)
            text = because(text, facts, self.lang)
            self.trace.add(text, [f"c.month.pd.{lord}", f"c.{lord}.house.{self.house(lord)}",
                                  *tone_condition(month.tone)])
            self.trace.add(changed, [f"c.month.pd.{lord}"])
            out.append(Paragraph(text=text + changed))
        return out

    def plan_dates(self, month: Timing, first: bool) -> tuple[str, str]:
        """(the running period and every change of period with its date, the sentences for a change of tone) (A4)."""
        lang, facts, out = self.lang, [], []
        label = i18n.dasha_label(month.dasha, lang)
        if first:
            now = i18n.fmt_date(month.start, lang)
            facts.append(fill(self.phrase("text", "plan_now"), lang, date=now, dasha=label))
        else:
            facts.append(label)
        lords, tone = month.dasha, month.tone
        for change in month.changes:
            values = {"date": i18n.fmt_date(change.start, lang), "tone": self.phrase("tone", change.tone)}
            label = i18n.dasha_label(change.dasha, lang)
            if change.dasha != lords:
                facts.append(fill(self.phrase("text", "plan_change_same"), self.lang, dasha=label, **values))
            if change.tone != tone:
                line = capital(variant("tone_change", self.seed, lang, change.start.isoformat(), **values))
                out.append(because(line, label, lang))
            lords, tone = change.dasha, change.tone
        return "; ".join(x.rstrip(".।") for x in facts), "".join(f" {s}" for s in out)

    def coming_years(self) -> list[Paragraph]:
        if self.chart.time_dependent:
            return self.transit_years()
        out = []
        after = self.report.months[-1].end
        horizon = add_years(self.today, COMING_YEARS)
        for phase in coming_phases(self.tones, self.today, after):
            lord = phase.dasha[-1]
            end = i18n.month_year(phase.end, self.lang)
            if phase.end > horizon:
                end = f"{end} [{self.phrase('text', 'continues')}]"
            text = variant("phase", self.seed, self.lang, turn=len(out),
                           start=i18n.month_year(phase.start, self.lang), end=end,
                           tone=self.phrase("tone", phase.tone), themes=self.themes_of(lord))  # fmt: skip
            text = because(text, i18n.dasha_label(phase.dasha, self.lang), self.lang)
            self.trace.add(text, [f"c.dasha.{lord}", f"c.{lord}.house.{self.house(lord)}", *tone_condition(phase.tone)])
            out.append(Paragraph(text=text))
        return out

    def planets_now(self) -> Section:
        return transit_section(self.chart, self.report, self.person, self.lang, self.trace, self.seed)

    def closing(self) -> list[Paragraph]:
        return [Paragraph(text=fill(self.phrase("text", "closing"), self.lang, name=self.person.first_name))]

    def section(self, sid: str) -> Section:
        if sid == "planets_now":
            return self.planets_now()
        if sid.startswith("question_"):
            number = int(sid.split("_")[1])
            return self.question(self.person.questions[number - 1], number)
        if sid in AREAS:
            paragraphs = self.area(sid)
        else:
            paragraphs = {"plan_12m": self.plan, "coming_years": self.coming_years, "closing": self.closing}[sid]()
        return Section(id=sid, title=self.phrase("titles", sid), paragraphs=paragraphs)

    def confirm_time(self, sections: list[Section]) -> None:
        """B7: a section that rests on something a few minutes would change says so on its basis line."""
        from backend.narrator.partb_section import confidence_sections  # it imports this module

        doubtful = confidence_sections(sensitivity(self.chart))
        note, stop = self.say("basis", "confirm"), stop_of(self.lang)
        for s in sections:
            if s.id in doubtful and s.paragraphs and s.paragraphs[-1].kind == "basis":
                line = s.paragraphs[-1]
                line.text = f"{line.text.removesuffix(stop)}; {note}{stop}"

    def suit(self, sections: list[Section]) -> None:
        """The last look at whom the text is for: whatever sentence still does not suit the reader is left out, and a
        paragraph that would be empty gets the advice of their stage of life."""
        for section in sections:
            if section.qtype == sensitive.WITHHELD:  # the fixed answer is given word for word
                continue
            asked = audience.asked_about(self.reader, section.topic) if section.topic else frozenset()
            if not section.topic:
                section.title = self.fit.terms(section.title)
            for p in section.paragraphs:
                p.heading = self.fit.terms(p.heading)
                kept = self.fit.clean(p.text, asked, reading=bool(asked) or p.kind == "basis")
                if not kept and p.kind != "basis":
                    kept = self.trace.add(self.fit.advice(), ["c.reader.age"])
                elif kept != p.text:
                    self.follow(p.text, kept)
                p.text = kept
            section.paragraphs = [p for p in section.paragraphs if p.text]
            for table in section.tables:
                table.caption = self.fit.terms(table.caption)
                table.rows = [[self.fit.text(cell, asked) for cell in row] for row in table.rows]
            shown = section.paragraphs if section.id == "planets_now" else []
            for planet in dict.fromkeys(p.planet for p in shown if p.planet):
                own = [p for p in section.paragraphs if p.planet == planet]
                while planet in self.focus and sum(len(p.text.split()) for p in own) < MIN_FOCUS_WORDS:
                    own[-1].text += f" {self.trace.add(self.fit.advice(), ['c.reader.age'])}"
            count = sum(len(p.text.split()) for p in section.paragraphs if p.kind != "basis")
            while section.id in AREAS and count < MIN_WORDS[section.id]:
                more = self.trace.add(self.fit.advice(), ["c.reader.age"])
                section.paragraphs[0].text += f" {more}"
                count += len(more.split())

    def follow(self, before: str, after: str) -> None:
        """A sentence said in the reader's words rests on what it rested on before."""
        links = [self.trace.find(x) for x in split_sentences(before)]
        found = [x for x in links if x]
        for one in split_sentences(after):
            if not self.trace.find(one) and found:
                self.trace.add(one, found[0][0], found[0][1])

    def attach_links(self, sections: list[Section]) -> None:
        """Every reading sentence with what it rests on; one with nothing behind it keeps empty ids (S10)."""
        for section in sections:
            if section.id == "closing":  # the sign-off is not a reading
                continue
            for paragraph in (p for p in section.paragraphs if p.kind != "basis"):
                paragraph.links = [(x, *(self.trace.find(x) or ([], []))) for x in split_sentences(paragraph.text)]

    def karma(self, sections: list[Section]) -> None:
        """Change order 15: the cards beneath every paragraph that names a weakness (weaknesses come with their cards
        before the dates and the step), and beside an adverse period how much the person's capacity offsets it."""
        deck = karma_cards.Deck(self.chart, self.today, self.lang, self.person.track)
        words, label = karma_cards.care_words(self.lang), i18n.t("karmaConsolidate", self.lang)
        for section in sections:
            for paragraph in section.paragraphs:
                paragraph.cards = karma_cards.unique(
                    [self.fit.card(c) for text, conditions, rules in paragraph.links
                     for c in deck.sentence(conditions, rules, text)])
                if any(self.adverse(conditions) for _, conditions, _ in paragraph.links):
                    paragraph.notes = deck.temper_notes()
            # the tables of these answers hold periods that are running or coming; a relabelled one carries the note
            # itself, as the assistant shows the paragraphs without the tables
            for table in section.tables if deck.tempered["label"] else []:
                if karma_cards.relabel(table.__dict__, words, label):
                    table.note = " ".join(deck.temper_notes())
        karma_cards.compact([p.cards for s in sections for p in s.paragraphs], self.lang)

    def adverse(self, conditions: list[str]) -> bool:
        """Whether a sentence reads a period as one for care."""
        if any(c.startswith("c.window.") and c.endswith(".care") for c in conditions):
            return True
        current = self.career.current_period() if not self.chart.time_dependent else None
        if current and current["verdict"] == "care" and set(current["condition_ids"]) <= set(conditions):
            return True
        return "c.tone.prepare" in conditions

    def once_only(self, sections: list[Section]) -> None:
        """No sentence appears twice in one report."""
        seen: set[str] = set()
        for section in sections:
            if section.qtype == sensitive.WITHHELD:  # two such questions get the same fixed answer in full
                continue
            kept = []
            for paragraph in section.paragraphs:
                fresh = []
                for sentence in [paragraph.text] if paragraph.kind == "basis" else SENTENCE_END.split(paragraph.text):
                    if paragraph.kind == "basis" or sentence not in seen:
                        seen.add(sentence)
                        fresh.append(sentence)
                if fresh:
                    paragraph.text = " ".join(fresh)
                    kept.append(paragraph)
            section.paragraphs = kept


def tone_condition(tone: str) -> list[str]:
    """Marks a sentence that reads a period as one for preparation (change order 15: tempering)."""
    return ["c.tone.prepare"] if tone == "prepare" else []


def _table(table: dict) -> dict:
    return {key: table[key] for key in ("caption", "head", "rows", "marked")}


class RulesNarrator:
    name = "rules"

    def narrate(
        self, chart: Chart, report: Report, person: Person, lang: str, only: list[str] | None = None
    ) -> Analysis:
        composer = _Composer(chart, report, person, lang)
        # every section is composed, so that a single section reads the same as inside the whole report
        sections = [composer.section(sid) for sid in section_ids(person)]
        composer.suit(sections)
        composer.once_only(sections)
        composer.confirm_time(sections)
        if chart.time_dependent:  # said once, at the first dated section; the others carry it on their basis line
            told = False
            for s in sections:
                if s.qtype == sensitive.WITHHELD:  # it speaks of no date
                    continue
                if s.id in ("plan_12m", "coming_years", "planets_now") or s.id.startswith("question_"):
                    if not told:
                        note = composer.trace.add(composer.phrase("text", "unknown_dates"), ["c.time_unknown"])
                        s.paragraphs[0].text = f"{note} {s.paragraphs[0].text}"
                        told = True
                    elif s.id == "planets_now":  # its basis line is there already
                        line, stop = s.paragraphs[-1], stop_of(lang)
                        line.text = f'{line.text.removesuffix(stop)}; {composer.say("basis", "provisional")}{stop}'
                    elif not s.id.startswith("question_"):
                        s.paragraphs += composer.basis_line([composer.say("basis", "provisional")])
        composer.attach_links(sections)
        composer.karma(sections)
        return Analysis(sections=[s for s in sections if not only or s.id in only])


__all__ = ["MIN_WORDS", "RulesNarrator", "fingerprint"]
