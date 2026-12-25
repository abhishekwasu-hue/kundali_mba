"""The rules narrator, the product's main path (change order 4): each section is composed from the interpretation
library entries that match the native's findings. No network, no model, and the same chart always gives the same text.

Sources for the combinations: BPHS ch. 24 (house lords), ch. 34 and 46 (dasha lords), ch. 72 (Sarvashtakavarga)."""

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from functools import cache
from pathlib import Path

import yaml

from backend import i18n
from backend.findings import Finding, Report
from backend.findings.builder import (
    JUPITER_GOOD,
    Timing,
    _antardashas,
    _without,
    antardasha_tone,
    house_from_moon,
    transit_months,
    transit_sign,
)
from backend.findings.scoring import config, connected, lord_of, planet_strength, reference_houses
from backend.narrator import questions as topics_of
from backend.narrator.library import BANDS, ROOT, library
from backend.narrator.schema import Analysis, Paragraph, Person, Question, Section, section_ids
from backend.narrator.transit_section import transit_section
from engine.constants import SIGNS
from engine.models import Chart
from engine.positions import aspected_signs

# Below these a section is too thin to be a reading (change orders 3 and 4).
MIN_WORDS = {
    "personality": 150, "career": 150, "money": 150, "learning": 150, "family": 150, "health_mind": 150,
    "question": 150, "plan_12m": 150, "coming_years": 60, "closing": 15,
}  # fmt: skip
TARGET_WORDS, MAX_ITEMS = 170, 14
SENTENCES_PER_PARAGRAPH = 3
# houses that speak for a question's topic, and its natural significator (BPHS ch. 32)
TOPIC_HOUSES = {
    "career": (10, 6), "money": (2, 11), "trading": (5, 11, 2), "education": (5, 4), "marriage": (7,),
    "children": (5,), "home": (4,), "health": (1, 6), "travel": (9, 12, 3), "spiritual": (9, 12, 5),
    "timing": (1, 10),
}  # fmt: skip
TOPIC_KARAKA = {
    "career": "saturn", "money": "jupiter", "trading": "mercury", "education": "mercury", "marriage": "venus",
    "children": "jupiter", "home": "mars", "health": "sun", "travel": "rahu", "spiritual": "ketu", "timing": "saturn",
}  # fmt: skip
DIGNITY_TERM = {
    "exalted": "exalted", "moolatrikona": "moolatrikona", "own": "own_sign", "friend": "friend_sign",
    "neutral": "neutral_sign", "enemy": "enemy_sign", "debilitated": "debilitated",
}  # fmt: skip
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


def reason(finding: Finding, lang: str) -> str:
    planets = "-".join(i18n.planet(p, lang) for p in finding.basis.planets[:3])
    if finding.basis.yoga:
        return f"({i18n.name('yogas', finding.basis.yoga, lang)}: {planets})"
    houses = ", ".join(i18n.house(n, lang) for n in finding.basis.houses)
    return f"({planets}{' - ' if houses else ''}{houses})"


def periods(timings: list[Timing], tone: str, lang: str, limit: int = 3, min_days: int = 60) -> str:
    """Back-to-back periods are shown as one; stubs under two months are left out."""
    merged: list[list] = []
    for t in sorted((t for t in timings if t.tone == tone), key=lambda t: t.start):
        if merged and (t.start - merged[-1][1]).days <= 31:
            merged[-1][1] = max(merged[-1][1], t.end)
        else:
            merged.append([t.start, t.end])
    spans = [f"{i18n.month_year(a, lang)} - {i18n.month_year(b, lang)}" for a, b in merged if (b - a).days >= min_days]
    return ", ".join(spans[:limit])


def _middle(start: date) -> date:
    """About six months after the start of a year of the coming-years section."""
    return start.replace(month=(start.month + 5) % 12 + 1, year=start.year + (start.month > 6))


def band_of(value: float) -> str:
    return "strong" if value >= 0.6 else "medium" if value >= 0.45 else "weak"


def words(texts: list[str]) -> int:
    return sum(len(t.split()) for t in texts)


@dataclass
class Item:
    key: str
    band: str
    reason: str
    planets: tuple[str, ...] = ()
    rank: int = 5  # smaller is told first
    ref: str = ""


class _Composer:
    def __init__(self, chart: Chart, report: Report, person: Person, lang: str) -> None:
        self.chart, self.report, self.person, self.lang = chart, report, person, lang
        self.seed = fingerprint(chart)
        self.library, self.words = library(lang), connectives(lang)
        self.sign_of, self.house, self.sav = reference_houses(chart)
        self.today: date = report.as_of
        self.used: set[str] = set()
        # without a birth time the dasha can be off by years: nothing is composed from it
        self.dasha = [] if chart.time_dependent else chart.running_dasha(self.today)
        self.focus = report.transit.focus if report.transit else []
        self.findings = report.by_id()
        self.links = 0
        # lines that state a date or a period: each question keeps its own, even when two are the same
        self.facts: set[str] = set()

    # -- small tools ---------------------------------------------------------------------------------------------
    def order(self, *parts) -> int:
        return int(hashlib.sha256("|".join([self.seed, *map(str, parts)]).encode()).hexdigest()[:8], 16)

    def pick(self, key: str, band: str, accept: Callable[[str], bool] | None = None) -> str:
        """An unused sentence of the entry; the band asked for first."""
        entry = self.library[key]
        for name in (band, *(b for b in BANDS if b != band)):
            variants = entry[name]
            for i in sorted(range(len(variants)), key=lambda i: self.order(key, name, i)):
                if variants[i] not in self.used and (accept is None or accept(variants[i])):
                    self.used.add(variants[i])
                    return variants[i]
        return ""

    def phrase(self, *path) -> str:
        node = phrases()
        for key in path:
            node = node[key]
        return node[self.lang]

    def why(self, kind: str, **values) -> str:
        return self.words["reason"][kind].format(**values)

    def sentence(self, item: Item, accept: Callable[[str], bool] | None = None) -> str:
        text = self.pick(item.key, item.band, accept)
        if not text:
            return ""
        stop = "।" if text.endswith("।") else "."
        return f"{text[:-1].rstrip()} ({item.reason}){stop}"

    def link(self, sentence: str) -> str:
        link = self.words["links"][(self.order("link") + self.links) % len(self.words["links"])]
        self.links += 1
        if self.lang == "en":
            first = sentence.split(" ", 1)[0]
            if first != "I":
                sentence = sentence[0].lower() + sentence[1:]
        return link + sentence

    def planet(self, p: str) -> str:
        return i18n.planet(p, self.lang)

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
        return Item(f"lord_{n}_in_{placed}", band_of(self.strength(lord)), reason, (lord,), rank)

    def placed_item(self, planet: str, rank: int = 2) -> Item:
        n = self.house(planet)
        reason = self.why("house", planet=self.planet(planet), house=self.house_name(n))
        return Item(f"{planet}_house_{n}", band_of(self.strength(planet)), reason, (planet,), rank)

    def sign_item(self, planet: str, rank: int = 7) -> Item:
        sign = self.chart.planets[planet].sign
        reason = self.why("sign", planet=self.planet(planet), sign=i18n.sign(sign, self.lang))
        return Item(f"{planet}_sign_{SIGNS[sign]}", band_of(self.strength(planet)), reason, (planet,), rank)

    def condition_items(self, planet: str, rank: int = 6) -> list[Item]:
        p, out = self.chart.planets[planet], []
        cancelled = any(
            y.id == "neecha_bhanga" and y.status == "present" and y.planets[0] == planet for y in self.chart.yogas
        )
        if p.dignity != "neutral":
            if p.dignity == "debilitated" and cancelled:
                key, value = "dignity_neecha_bhanga", i18n.name("yogas", "neecha_bhanga", self.lang)
            else:
                key, value = f"dignity_{p.dignity}", i18n.name("terms", DIGNITY_TERM[p.dignity], self.lang)
            reason = self.why("dignity", planet=self.planet(planet), value=value)
            out.append(Item(key, band_of(self.strength(planet)), reason, (planet,), rank))
        for flag, on in (("combust", p.combust), ("retrograde", p.retrograde and planet not in ("rahu", "ketu"))):
            if on:
                reason = self.why(flag, planet=self.planet(planet))
                out.append(Item(flag, band_of(self.strength(planet)), reason, (planet,), rank))
        return out

    def sav_item(self, n: int, rank: int = 5) -> Item:
        return Item(f"sav_house_{n}", self.sav_band(n), self.why("sav", house=self.house_name(n)), (), rank)

    def yoga_items(self, area: str) -> list[Item]:
        out = []
        for f in sorted(self.report.findings, key=lambda f: -f.strength):
            if f.area != area or not f.basis.yoga or f.supporting:
                continue
            key = "yoga_parivartana_dainya" if f.plain_key == "yoga.dainya" else f"yoga_{f.basis.yoga}"
            why = self.why("yoga", yoga=i18n.name("yogas", f.basis.yoga, self.lang),
                           planets="-".join(map(self.planet, f.basis.planets)))  # fmt: skip
            out.append(Item(key, band_of(f.strength), why, tuple(f.basis.planets), 1, f.id))
        return out

    def dasha_items(self, houses: tuple[int, ...], rank: int = 3) -> list[Item]:
        out = []
        for level, period in zip(("maha", "antar"), self.dasha, strict=False):
            lord = period.lord
            if houses and not connected(self.chart, lord, list(houses)):
                continue
            reason = self.why("dasha", dasha=self.planet(lord))
            ruled = [n for n in range(1, 13) if lord_of(self.chart, n) == lord]
            chosen = next((n for n in ruled if n in houses), ruled[0] if ruled else None)
            band = band_of(self.strength(lord))
            if chosen:
                out.append(Item(f"{level}_rules_{chosen}", band, reason, (lord,), rank))
            out.append(Item(f"{level}_in_{self.house(lord)}", band, reason, (lord,), rank))
        return out

    def transit_item(self, planet: str, reference: str, rank: int = 4) -> Item:
        now = next(x for x in self.report.transit.planets if x.id == planet)
        reference = "moon" if self.chart.time_dependent else reference
        base = self.chart.moon_sign if reference == "moon" else self.sign_of(1)
        return self.gochara(planet, reference, (now.sign - base) % 12 + 1, now.bav_bindus, rank)

    def gochara(self, planet: str, reference: str, n: int, bindus: int | None = None, rank: int = 4) -> Item:
        band = "medium" if bindus is None else "strong" if bindus >= 5 else "weak" if bindus <= 2 else "medium"
        kind = f"transit_{reference}"
        reason = self.why(kind, planet=self.planet(planet), house=self.house_name(n))
        return Item(f"{planet}_from_{reference}_{n}", band, reason, (planet,), rank)

    def work_items(self, area: str) -> list[Item]:
        why = self.why("work")
        if area == "career":
            hours = "hours_long" if self.person.hours_per_day >= 10 else "hours_normal"
            return [Item(f"work_{self.person.activity}", "medium", why, rank=2), Item(hours, "medium", why, rank=4)]
        if area == "health_mind":
            return [Item(f"exercise_{self.person.exercise}", "medium", why, rank=2),
                    Item(f"meditation_{self.person.meditation}", "medium", why, rank=2)]  # fmt: skip
        return []

    def area_items(self, houses: tuple[int, ...], karaka: str, area: str) -> list[Item]:
        items = [self.lord_item(n, 0 if i == 0 else 2) for i, n in enumerate(houses)]
        if area:
            items += self.yoga_items(area) + self.work_items(area)
        for n in houses:
            items += [self.placed_item(p) for p in self.chart.planets if self.house(p) == n]
        items += self.dasha_items(houses)
        items += [self.placed_item(karaka, 4), self.sign_item(karaka)]
        items += [self.sav_item(n, 5 + i) for i, n in enumerate(houses)]
        for n in houses:
            lord = lord_of(self.chart, n)
            items += self.condition_items(lord) + [self.sign_item(lord, 8), self.placed_item(lord, 8)]
        if self.report.transit:
            for p in ("jupiter", "saturn"):
                item = self.transit_item(p, "lagna")
                if int(item.key.rsplit("_", 1)[1]) in houses:
                    items.append(item)
        unique = list({i.key: i for i in items}.values())
        # focus planets first, then the running dasha, then the kind of observation
        running = {d.lord for d in self.dasha[:2]}
        return sorted(unique, key=lambda i: (i.rank, not set(i.planets) & set(self.focus),
                                             not set(i.planets) & running))  # fmt: skip

    def combinations(self, n: int) -> list[str]:
        """Where two observations meet, say the net result and what to do."""
        out = []

        def say(kind: str, why: str) -> None:
            choices = self.words["combine"][kind]
            for i in sorted(range(len(choices)), key=lambda i: self.order(kind, n, i)):
                text = choices[i].format(reason=why)
                if choices[i] not in self.used:
                    self.used.add(choices[i])
                    out.append(text)
                    return

        lord = lord_of(self.chart, n)
        ability, support = self.strength(lord), self.sav_band(n)
        why = f"{self.house_name(n)}, {self.planet(lord)}"
        if support == "strong" and ability < 0.45:
            say("house_strong_lord_weak", why)
        elif support == "weak" and ability >= 0.6:
            say("house_weak_lord_strong", why)
        elif support == "strong" and ability >= 0.6:
            say("both_strong", why)
        elif support == "weak" and ability < 0.45:
            say("both_weak", why)
        for period in self.dasha[:2]:
            p = period.lord
            if not connected(self.chart, p, [n]):
                continue
            why = f"{self.why('dasha', dasha=self.planet(p))}, {self.house_name(self.house(p))}"
            if self.strength(p) >= 0.6 and self.house(p) in HARD_HOUSES:
                say("dasha_good_placed_hard", why)
            elif self.strength(p) < 0.45 and self.house(p) in GOOD_HOUSES:
                say("dasha_weak_placed_well", why)
        return out

    def take(
        self, items: list[Item], have: int, target: int = TARGET_WORDS, accept: Callable[[str], bool] | None = None
    ) -> list[tuple[str, str]]:
        """Sentences in order of importance until the section is full enough."""
        out: list[tuple[str, str]] = []
        for item in items:
            if (have >= target and len(out) >= 4) or len(out) >= MAX_ITEMS:
                break
            if text := self.sentence(item, accept):
                out.append((text, item.ref))
                have += len(text.split())
        return out

    def paragraphs(self, sentences: list[tuple[str, str]]) -> list[Paragraph]:
        out = []
        for start in range(0, len(sentences), SENTENCES_PER_PARAGRAPH):
            chunk = sentences[start : start + SENTENCES_PER_PARAGRAPH]
            texts = [chunk[0][0]] + [self.link(t) for t, _ in chunk[1:]]
            out.append(Paragraph(text=" ".join(texts), basis_refs=[r for _, r in chunk if r]))
        return out

    # -- sections ------------------------------------------------------------------------------------------------
    def opener(self, area: str) -> Paragraph:
        main = self.findings[f"{area}_overall"]
        text = self.phrase("areas", area, main.polarity).format(name=self.person.first_name)
        stop = "।" if text.endswith("।") else "."
        return Paragraph(text=f"{text.rstrip('.।')} {reason(main, self.lang)}{stop}", basis_refs=[main.id])

    def closers(self, area: str) -> list[Paragraph]:
        main = self.findings[f"{area}_overall"]
        out = []
        if best := periods(self.best(main.timing), "support", self.lang):
            out.append(Paragraph(text=self.phrase("text", "best_periods").format(periods=best), basis_refs=[main.id]))
        context = self.phrase("text", "long_hours") if area == "career" and self.person.hours_per_day >= 10 else ""
        action = self.phrase("areas", area, "action").format(context=context)
        out.append(Paragraph(text=action, basis_refs=[main.id]))
        return out

    def best(self, timings: list[Timing]) -> list[Timing]:
        """A month the plan calls a time to prepare is not also offered as a good period (KUNDLI_RULES 10)."""
        return _without(timings, [(m.start, m.end) for m in self.report.months if m.tone == "prepare"])

    def area(self, area: str, minimum: int) -> list[Paragraph]:
        spec = config()["areas"][area]
        houses = tuple(spec["houses"])
        head, tail = [self.opener(area)], self.closers(area)
        combined = self.combinations(houses[0])
        have = words([p.text for p in head + tail] + combined)
        sentences = self.take(self.area_items(houses, spec["karaka"], area), have, minimum + 20)
        body = self.paragraphs(sentences)
        body += [Paragraph(text=" ".join(combined))] if combined else []
        return head + body + tail

    def personality(self) -> list[Paragraph]:
        lord = lord_of(self.chart, 1)
        head = [self.opener("personality")]
        if self.chart.time_dependent:
            head.insert(0, Paragraph(text=self.phrase("text", "unknown_time")))
        tail = self.closers("personality")
        if self.chart.lagna.near_border:
            tail.append(Paragraph(text=self.phrase("text", "near_border")))
        items = [self.lord_item(1), self.sign_item("moon", 1), *self.yoga_items("personality"),
                 *(self.placed_item(p) for p in self.chart.planets if self.house(p) == 1), self.sign_item(lord, 2),
                 self.sign_item("sun", 3), *self.condition_items(lord, 3), *self.dasha_items((1,), 4),
                 self.placed_item("moon", 4), self.placed_item("sun", 5), self.sav_item(1, 6),
                 self.placed_item(lord, 7), self.placed_item("jupiter", 8), self.sign_item("jupiter", 9),
                 self.sav_item(5, 10)]  # fmt: skip
        items = sorted({i.key: i for i in items}.values(), key=lambda i: (i.rank, not set(i.planets) & set(self.focus)))
        combined = self.combinations(1)
        have = words([p.text for p in head + tail] + combined)
        body = self.paragraphs(self.take(items, have))
        body += [Paragraph(text=" ".join(combined))] if combined else []
        return head + body + tail

    def saturn(self) -> list[Paragraph]:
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
                sentence = self.phrase("saturn", f"{kind}{state}").rstrip(".।")
                told = f"{label}: {dates(spans[0].start, spans[-1].end)}"
                breaks = [
                    dates(a.end, b.start)
                    for a, b in zip(spans, spans[1:], strict=False)
                    if b.start > today and (b.start - a.end).days > 31
                ]
                if breaks:
                    told += "; " + self.phrase("saturn", "break").format(breaks=", ".join(breaks))
                stop = "।" if self.lang == "hi" else "."
                return [Paragraph(text=f"{sentence} ({told}){stop}", basis_refs=[f.id])]
        return []

    def saturn_windows(self) -> list[tuple[date, date]]:
        if self.report.saturn:
            return [(t.start, t.end) for t in self.report.saturn]
        # a report stored before all returns were kept
        return [(t.start, t.end) for f in self.report.findings if f.id.startswith("saturn_") for t in f.timing]

    def question(self, question: Question) -> Section:
        lang = self.lang
        chosen = question.topic or topics_of.classify(question.text, lang)
        choices: list[str] = []
        if chosen is None:
            choices = list(topics_of.closest(question.text, lang, question.category))
            chosen = choices[0]
        names = self.words["topics"]
        intro = self.words["question"]["intro"].format(topic=names[chosen])
        if choices:
            intro = self.words["question"]["choose"].format(first=names[choices[0]], second=names[choices[1]])
        houses = TOPIC_HOUSES[chosen]
        kind, months = topics_of.intent(question.text, lang)
        windows = self.agreed(self.windows(houses))
        year = topics_of.asked_year(question.text, lang)
        if year is not None and not self.today.year <= year <= self.today.year + 4:
            year = None
        if year and kind != "months":
            kind = "year"
        head = [Paragraph(text=intro)]
        if kind:
            head.append(self.fact(self.direct_answer(kind, months, names[chosen], chosen, windows, year)))
        tail: list[Paragraph] = []
        if self.dasha:
            label = i18n.dasha_label([d.lord for d in self.dasha[:2]], lang)
            until = i18n.month_year(self.dasha[1].end, lang)
            tail.append(self.fact(self.words["question"]["now"].format(dasha=label, until=until)))
        shown = {None: ("support", "prepare"), "when": ("prepare",)}.get(kind, ())
        for tone, key in (("support", "windows_good"), ("prepare", "windows_slow")):
            if tone in shown and (spans := periods(windows, tone, lang)):
                tail.append(self.fact(self.words["question"][key].format(periods=spans)))
        steps = self.topic_steps(chosen, 3)
        items = self.area_items(houses, TOPIC_KARAKA[chosen], "")
        if self.report.transit:
            items[2:2] = [self.transit_item("jupiter", "lagna"), self.transit_item("saturn", "lagna")]
        have = words([p.text for p in head + tail] + steps)
        # only sentences that speak of what was asked; the topic's own advice fills the rest
        body = self.paragraphs(self.take(
            list({i.key: i for i in items}.values()), have,
            accept=lambda text: topics_of.on_subject(text, chosen, lang),
        ))  # fmt: skip
        combined = self.combinations(houses[0])
        body += [Paragraph(text=" ".join(combined))] if combined else []
        have = words([p.text for p in head + body + tail] + steps)
        while have < MIN_WORDS["question"] + 10 and (more := self.topic_steps(chosen, 1)):
            steps += more
            have += words(more)
        tail.append(Paragraph(text=" ".join(steps)))
        title = f"{self.phrase('titles', 'question')}: {question.text}"
        return Section(id="", title=title, paragraphs=head + body + tail, topic=chosen, choices=choices)

    def topic_steps(self, topic: str, count: int) -> list[str]:
        item = Item(f"topic_{topic}", "medium", self.why("steps"))
        return [s for s in (self.sentence(item) for _ in range(count)) if s]

    def fact(self, text: str) -> Paragraph:
        self.facts.update(SENTENCE_END.split(text))
        return Paragraph(text=text)

    def direct_answer(
        self, kind: str, months: int, name: str, topic: str, windows: list[Timing], year: int | None = None
    ) -> str:
        """The computed periods that answer "when", "this year" or "which months", or that none stands out."""
        values, spans = {}, ""
        if kind == "when":
            spans = periods(windows, "support", self.lang)
        elif kind == "year" and year:
            first, after = max(self.today, date(year, 1, 1)), date(year + 1, 1, 1)
            inside = [t.model_copy(update={"start": max(t.start, first), "end": min(t.end, after)})
                      for t in windows if t.start < after and t.end > first]  # fmt: skip
            spans = periods(inside, "support", self.lang, min_days=30)
            key = f"in_year_{'found' if spans else 'none'}"
            return self.words["answer"][key].format(topic=name, periods=spans, year=i18n.num(year, self.lang))
        elif kind == "year":
            end = self.report.months[-1].end
            if months > 12:
                end = end.replace(year=end.year + months // 12 - 1)
            values = {"months": i18n.num(months, self.lang)}
            inside = [t for t in windows if t.start < end]
            if months == 12:
                inside = [t.model_copy(update={"end": min(t.end, end)}) for t in inside]
            spans = periods(inside, "support", self.lang, min_days=30)
        else:
            good = [
                m.start for m in self.report.months
                if m.tone == "support" and (topic == "timing" or any(
                    w.tone == "support" and w.start < m.end and w.end > m.start for w in windows))
            ]  # fmt: skip
            spans = self.month_list(good)
            if len(good) == len(self.report.months):
                return self.words["answer"]["months_all"].format(topic=name)
        key = f"{kind}_{'found' if spans else 'none'}"
        return self.words["answer"][key].format(topic=name, periods=spans, **values)

    def month_list(self, starts: list[date]) -> str:
        """Month names, a run of neighbouring months written as one range."""
        runs: list[list[date]] = []
        for day in starts:
            if runs and (day - runs[-1][-1]).days <= 31:
                runs[-1].append(day)
            else:
                runs.append([day])
        names = [[i18n.month_year(d, self.lang) for d in (r[0], r[-1])] for r in runs]
        return ", ".join(a if a == b else f"{a} - {b}" for a, b in names)

    def agreed(self, timings: list[Timing]) -> list[Timing]:
        """Periods in the tone of the month plan: inside its twelve months, no month is told both ways."""
        out = self.best(timings)
        favourable = [(m.start, m.end) for m in self.report.months if m.tone == "support"]
        swapped = [t.model_copy(update={"tone": "support"}) for t in out if t.tone == "prepare"]
        slow = [t.model_copy(update={"tone": "prepare"}) for t in _without(swapped, favourable)]
        return [t for t in out if t.tone == "support"] + slow

    def windows(self, houses: tuple[int, ...]) -> list[Timing]:
        """Antardashas of the next five years whose lord touches these houses. Without a birth time: the months of
        those years in which Jupiter's transit is in or aspects these houses, counted from the Moon."""
        if self.chart.time_dependent:
            return self.transit_windows(houses)
        end = self.today.replace(year=self.today.year + 5, day=1)
        found = [
            Timing(start=max(a.start, self.today), end=a.end, dasha=[m.lord, a.lord],
                   tone=antardasha_tone(self.chart, m, a, self.today, self.saturn_windows()))
            for m, a in _antardashas(self.chart, self.today, end)
            if connected(self.chart, a.lord, list(houses))
        ]  # fmt: skip
        return found

    def transit_windows(self, houses: tuple[int, ...]) -> list[Timing]:
        saturn = self.saturn_windows()
        years = self.year_tones()
        wanted = {(self.chart.moon_sign + n - 1) % 12 for n in houses}
        out = []
        for m in transit_months(self.chart, self.today, 60, saturn):
            sign = transit_sign("jupiter", m.start.replace(day=25))
            if wanted & {sign, *aspected_signs("jupiter", sign)}:
                slow = any(a < m.end and b > m.start for a, b in saturn)
                # a month of a year that "coming years" calls a time to prepare is not offered as favourable
                slow = slow or any(y.tone == "prepare" and y.start <= m.start < y.end for y in years)
                update = {"start": max(m.start, self.today), "tone": "prepare" if slow else "support"}
                out.append(m.model_copy(update=update))
        return out

    def year_tones(self) -> list[Timing]:
        """The four years after the month plan, each with its tone, from Jupiter and Saturn over the Moon sign."""
        out = []
        begin = self.report.months[-1].end
        saturn = self.saturn_windows()
        for k in range(4):
            start, end = (begin.replace(year=begin.year + k + i) for i in (0, 1))
            jupiter = house_from_moon(self.chart, "jupiter", _middle(start))
            slow = any(a < end and b > start for a, b in saturn)
            tone = "support" if jupiter in JUPITER_GOOD and not slow else "prepare"
            out.append(Timing(start=start, end=end, dasha=[], tone=tone))
        return out

    def transit_plan(self) -> list[Paragraph]:
        """Twelve months told from the transits over the Moon sign: the Sun's house changes every month."""
        out = []
        steps = iter(self.words["month_steps"])
        for month in self.report.months:
            item = self.gochara("sun", "moon", house_from_moon(self.chart, "sun", month.start.replace(day=25)))
            text = self.phrase("text", "month_transit").format(
                span=i18n.month_year(month.start, self.lang), tone=self.phrase("tone", month.tone))  # fmt: skip
            out.append(Paragraph(text=" ".join(filter(None, [text, self.sentence(item), next(steps, "")]))))
        return out

    def transit_years(self) -> list[Paragraph]:
        """Four years after the month plan from Jupiter and Saturn over the Moon sign."""
        out = []
        for year in self.year_tones():
            houses = {p: house_from_moon(self.chart, p, _middle(year.start)) for p in ("jupiter", "saturn")}
            text = self.phrase("text", "year_transit").format(
                start=i18n.month_year(year.start, self.lang), end=i18n.month_year(year.end, self.lang),
                tone=self.phrase("tone", year.tone))  # fmt: skip
            sentences = [self.sentence(self.gochara(p, "moon", n)) for p, n in houses.items()]
            out.append(Paragraph(text=" ".join(filter(None, [text, *sentences]))))
        return out

    def plan(self) -> list[Paragraph]:
        """One paragraph for each month: tone, focus, habit, and a sentence of its own about what helps then."""
        if self.chart.time_dependent:
            return self.transit_plan()
        extras = [self.sav_item(n) for n in (10, 2, 1, 5, 4, 9, 11, 7, 3, 6, 12, 8)]
        out, previous = [], None
        told: dict[str, int] = {}
        steps = iter(self.words["month_steps"])
        for month in self.report.months:
            lord = month.dasha[-1]
            told[lord] = told.get(lord, 0) + 1
            span, tone = i18n.month_year(month.start, self.lang), self.phrase("tone", month.tone)
            if told[lord] <= 2:
                text = self.words["month_line"].format(
                    span=span, tone=tone, focus=self.phrase("focus", lord), habit=self.phrase("habit", lord))
            else:  # the same advice is not repeated in a third month
                text = self.words["month_again"].format(span=span, tone=tone, step=next(steps))
            if lord == previous:
                item = extras.pop(0)
            else:  # a new period begins: say what its lord brings, from the houses it rules or sits in
                ruled = [n for n in range(1, 13) if lord_of(self.chart, n) == lord]
                key = f"antar_rules_{ruled[0]}" if ruled else f"antar_in_{self.house(lord)}"
                item = Item(key, band_of(self.strength(lord)), self.why("pratyantar", dasha=self.planet(lord)))
            previous = lord
            if extra := self.sentence(item):
                text += " " + extra
            out.append(Paragraph(text=text))
        return out

    def later_phases(self) -> list[Timing]:
        """Up to six periods after the month plan, to ten years ahead. The plan alone speaks of its own months, and
        only neighbours of one tone are joined, so no stretch is told in a different tone here."""
        begin = self.report.months[-1].end
        end = self.report.phases[-1].end
        phases = [
            Timing(start=max(a.start, begin), end=min(a.end, end), dasha=[m.lord, a.lord],
                   tone=antardasha_tone(self.chart, m, a, self.today, self.saturn_windows()))
            for m, a in _antardashas(self.chart, begin, end)
        ]  # fmt: skip
        phases = [p for p in phases if (p.end - p.start).days >= 30]
        while len(phases) > 6:
            pairs = [i for i in range(len(phases) - 1) if phases[i].tone == phases[i + 1].tone]
            if not pairs:
                return phases[:6]
            i = min(pairs, key=lambda k: phases[k + 1].end - phases[k].start)
            a, b = phases[i], phases[i + 1]
            longer = a if a.end - a.start >= b.end - b.start else b
            phases[i : i + 2] = [longer.model_copy(update={"start": a.start, "end": b.end})]
        return phases

    def coming_years(self) -> list[Paragraph]:
        if self.chart.time_dependent:
            return self.transit_years()
        out = []
        for phase in self.later_phases():
            lord = phase.dasha[-1]
            text = self.phrase("text", "phase_line").format(
                start=i18n.month_year(phase.start, self.lang), end=i18n.month_year(phase.end, self.lang),
                tone=self.phrase("tone", phase.tone), focus=self.phrase("focus", lord),
            )  # fmt: skip
            item = Item(f"antar_in_{self.house(lord)}", band_of(self.strength(lord)),
                        self.why("dasha", dasha=self.planet(lord)))  # fmt: skip
            if extra := self.sentence(item):
                text += " " + extra
            out.append(Paragraph(text=text))
        return out

    def planets_now(self) -> Section:
        section = transit_section(self.chart, self.report, self.person, self.lang)
        by_planet: dict[str, list[Paragraph]] = {}
        for p in section.paragraphs:
            by_planet.setdefault(p.planet, []).append(p)
        references = ["moon"] if self.chart.time_dependent else ["lagna", "moon"]
        for planet, paragraphs in by_planet.items():
            if planet in self.focus:
                extra = [self.sentence(self.transit_item(planet, r)) for r in references]
                target = paragraphs[min(1, len(paragraphs) - 1)]
                target.text = " ".join([target.text, *filter(None, extra)])
            elif (
                planet not in ("key_dates", "moon") and len(SENTENCE_END.split(paragraphs[0].text)) < 2
                and (text := self.sentence(self.transit_item(planet, references[0])))
            ):  # fmt: skip
                paragraphs[0].text += " " + text
        return section

    def closing(self) -> list[Paragraph]:
        return [Paragraph(text=self.phrase("text", "closing").format(name=self.person.first_name))]

    def section(self, sid: str) -> Section:
        if sid == "planets_now":
            return self.planets_now()
        if sid.startswith("question_"):
            section = self.question(self.person.questions[int(sid.split("_")[1]) - 1])
            section.id = sid
            return section
        builders = {
            "personality": self.personality,
            "career": lambda: self.area("career", MIN_WORDS["career"]),
            "money": lambda: self.area("money", MIN_WORDS["money"]),
            "learning": lambda: self.area("learning", MIN_WORDS["learning"]),
            "family": lambda: self.area("family", 90) + self.area("relationships", 80),
            "health_mind": lambda: self.health(),
            "plan_12m": self.plan,
            "coming_years": self.coming_years,
            "closing": self.closing,
        }
        return Section(id=sid, title=self.phrase("titles", sid), paragraphs=builders[sid]())

    def health(self) -> list[Paragraph]:
        paragraphs = self.area("health_mind", MIN_WORDS["health_mind"])
        paragraphs[-1:-1] = self.saturn()
        return paragraphs

    def once_only(self, sections: list[Section]) -> None:
        """No sentence appears twice in one report."""
        seen: set[str] = set()
        for section in sections:
            kept = []
            for paragraph in section.paragraphs:
                fresh = []
                for sentence in SENTENCE_END.split(paragraph.text):
                    if sentence not in seen or (section.id.startswith("question_") and sentence in self.facts):
                        seen.add(sentence)
                        fresh.append(sentence)
                if fresh:
                    paragraph.text = " ".join(fresh)
                    kept.append(paragraph)
            section.paragraphs = kept


class RulesNarrator:
    name = "rules"

    def narrate(
        self, chart: Chart, report: Report, person: Person, lang: str, only: list[str] | None = None
    ) -> Analysis:
        composer = _Composer(chart, report, person, lang)
        # every section is composed, so that a single section reads the same as inside the whole report
        sections = [composer.section(sid) for sid in section_ids(person)]
        composer.once_only(sections)
        if chart.time_dependent:  # every dated section says that no dasha is given and why
            for s in sections:
                if s.id in ("plan_12m", "coming_years", "planets_now") or s.id.startswith("question_"):
                    s.paragraphs[0].text = f'{composer.phrase("text", "unknown_dates")} {s.paragraphs[0].text}'
        return Analysis(sections=[s for s in sections if not only or s.id in only])


__all__ = ["MIN_WORDS", "RulesNarrator", "fingerprint"]
