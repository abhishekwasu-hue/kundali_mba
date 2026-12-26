"""The template text of "Planets today and in the coming months", built from the transit data only."""

from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import yaml

from backend import i18n
from backend.findings import Report
from backend.findings.scoring import lord_of, reference_houses
from backend.findings.transits import Reason
from backend.narrator import guidance, qa
from backend.narrator.schema import Paragraph, Person, Section, Table
from backend.narrator.trace import Trace
from backend.narrator.wording import because
from engine.constants import PLANETS
from engine.models import Chart, TransitEvent, TransitPlanet
from engine.transits import CROSSING_PLANETS

KEY_DATES = "key_dates"
MAX_KEY_DATES = 15
_STOP = {"mr": ".", "hi": "।", "en": "."}
# the names of the houses' matters contain "and" and commas, so a list of them needs a clearer separator
_ALSO = {"mr": "; तसेच ", "hi": "; साथ ही ", "en": "; also "}


@lru_cache(maxsize=1)
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "transit_phrases.yaml").read_text(encoding="utf-8"))


def _join(items: list[str], lang: str) -> str:
    word = {"mr": "आणि", "hi": "और", "en": "and"}[lang]
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} {word} {items[-1]}"


def _series(items: list[str], lang: str) -> str:
    """Semicolons between the matters of several houses, with "also" only before the last."""
    return items[0] if len(items) == 1 else f"{'; '.join(items[:-1])}{_ALSO[lang]}{items[-1]}"


def point_name(point: str, lang: str) -> str:
    natal = phrases()["natal"]
    if point == "lagna":
        return natal["lagna"][lang]
    return natal["planet"][lang].format(planet=i18n.planet(point, lang))


def degree_text(value: float, lang: str) -> str:
    return i18n.num(f"{value:.2f}", lang)


def event_text(event: TransitEvent, lang: str, chart: Chart | None = None) -> str:
    text = phrases()["events"][event.kind][lang].format(
        date=i18n.fmt_date(event.date, lang),
        planet=i18n.planet(event.planet, lang),
        sign=i18n.sign(event.sign, lang),
        degree=degree_text(event.degree, lang),
        point=point_name(event.point, lang) if event.point else "",
    )
    if chart is not None:  # the house of this chart it happens in
        house = i18n.house(chart.house_of_sign(event.sign), lang)
        text = phrases()['in_house'][lang].format(text=text, house=house)
    return text


def plain_why(reasons: list[Reason], now: TransitPlanet, lang: str) -> list[str]:
    """Why a planet matters, in plain words: up to three reasons, no codes or points. What holds only in a later sign
    of the year is said as coming, not as present. The natal points are left to the paragraph that names them."""
    out: list[str] = []
    for r in sorted(reasons, key=lambda r: -r.points):
        if r.code == "natal_hit":
            continue
        key, values, sign = r.code, {}, None
        if r.code == "dasha" and r.detail == "antardasha_coming":
            key = "dasha_coming"
        elif r.code == "dignity":
            number, state = r.detail.split(":")
            key, sign = f"dignity_{state}", int(number)
        elif r.code in ("bindus_high", "bindus_low"):
            sign = int(r.detail)
        if sign is not None and sign != now.sign:
            key, values = f"{key}_later", {"sign": i18n.sign(sign, lang)}
        sentence = phrases()["why"][key][lang].format(**values)
        if sentence not in out:
            out.append(sentence)
    own, coming = (phrases()["why"][k][lang] for k in ("dasha", "dasha_coming"))
    if own in out and coming in out:  # one reason about its dasha, not two that read against each other
        out.remove(coming)
    return out[:3]


def _capital(text: str) -> str:
    return text[:1].upper() + text[1:]


class _Writer:
    def __init__(self, chart: Chart, report: Report, person: Person, lang: str, trace: Trace, seed: str) -> None:
        self.seed = seed
        self.trace = trace
        self.chart, self.report, self.person, self.lang = chart, report, person, lang
        self.transit = report.transit
        self.today = report.as_of
        self.p = phrases()
        self.facts: list[str] = []  # the natal facts of the section, told once in its basis line

    def say(self, *path) -> str:
        node = self.p
        for key in path:
            node = node[key]
        return node[self.lang]

    def theme(self, house: int) -> str:
        return self.say("houses", house)

    def house(self, sign: int) -> int:
        return self.chart.house_of_sign(sign)

    def paragraph(self, text: str, planet: str, heading: str = "") -> Paragraph:
        """A paragraph of the planet: a sentence that does not itself name a house of this chart is said with the
        house the planet is passing through (change order 11, S10)."""
        out = []
        for sentence in sentences(" ".join(text.split())):
            if planet == KEY_DATES:
                conds = ["c.transit.dates"]
            else:
                now = next(x for x in self.transit.planets if x.id == planet)
                house = self.house(now.sign)
                conds = [f"c.transit.{planet}.house.{house}", f"c.{planet}.house.{self.chart.planets[planet].house}"]
                named = [i18n.house(n, self.lang) for n in range(1, 13)] + [self.theme(n) for n in range(1, 13)]
                if not any(x in sentence for x in named):
                    lead = self.say("lead").format(planet=i18n.planet(planet, self.lang),
                                                   house=i18n.house(house, self.lang))  # fmt: skip
                    sentence = f"{lead} {sentence}"
            out.append(self.trace.add(sentence, conds))
        return Paragraph(text=" ".join(out), planet=planet, heading=heading)

    # -- focus planet ------------------------------------------------------------------------------------------
    def reading(self, planet: str) -> tuple[str, str]:
        """(meaning, action) of the planet's passage: the guidance record of the house from the lagna, else the
        general words for the planet."""
        now = next(x for x in self.transit.planets if x.id == planet)
        found = guidance.record(f"tr.{planet}.h{self.house(now.sign)}")
        meaning = action = ""
        if found:
            meaning = guidance.choose(found, "alt", self.lang, self.seed)
            action = guidance.choose(found, "actions", self.lang, self.seed)
        if planet == "moon":
            return meaning or self.say("moon_short"), action
        general = self.p["planets"][planet]
        return meaning or general["now"][self.lang], action or general["action"][self.lang]

    def focus(self, planet: str) -> list[Paragraph]:
        """One short paragraph: what the passage means and one step, each with its reason in brackets."""
        lang, chart = self.lang, self.chart
        name = i18n.planet(planet, lang)
        now = next(x for x in self.transit.planets if x.id == planet)
        _, natal_house, _ = reference_houses(chart)
        ruled = [n for n in range(1, 13) if lord_of(chart, n) == planet]
        placed = natal_house(planet)
        house = self.house(now.sign)
        fact = self.say("focus", "placed").format(house=i18n.house(placed, lang))
        if ruled:
            houses = _join([i18n.house(n, lang) for n in ruled], lang)
            fact += "; " + self.say("focus", "ruler").format(houses=houses)
        self.facts.append(f"{name}: {fact}".replace("; ", ", "))
        reason = self.say("reason", "now").format(
            planet=name, house=i18n.house(house, lang), sign=i18n.sign(now.sign, lang),
            degree=degree_text(now.degree, lang),
        )  # fmt: skip
        if now.retrograde and planet not in ("rahu", "ketu"):
            reason += ", " + self.say("reason", "retrograde")
        score = next(s for s in self.transit.scores if s.planet == planet)
        if any(r.code == "dasha" for r in score.reasons):
            reason += ", " + self.say("reason", "dasha")
        meaning, action = self.reading(planet)
        text = [because(meaning, reason, lang), because(action, self.say("reason", "for").format(planet=name), lang)]
        conds = [f"c.transit.{planet}.house.{house}", f"c.{planet}.house.{chart.planets[planet].house}"]
        for one in text:
            self.trace.add(one, conds)
        heading = self.say("focus_heading").format(planet=name)
        return [Paragraph(text=" ".join(text), planet=planet, heading=heading)]

    # -- the rest ----------------------------------------------------------------------------------------------
    def others(self) -> Table | None:
        rows, planets = [], []
        for planet in (p for p in PLANETS if p not in self.transit.focus):
            now = next(x for x in self.transit.planets if x.id == planet)
            house = self.house(now.sign)
            name, place = i18n.planet(planet, self.lang), i18n.house(house, self.lang)
            meaning, _ = self.reading(planet)
            self.trace.add(meaning, [f"c.transit.{planet}.house.{house}"])
            where = f"{i18n.sign(now.sign, self.lang)} {degree_text(now.degree, self.lang)}, {place}"
            rows.append([name, where, meaning])
            planets.append(planet)
            self.facts.append(f"{name}: {place}")
        head = [self.say("table", k) for k in ("planet", "where", "meaning")]
        return Table(id="planets", caption=self.say("table", "others"), head=head, rows=rows, planets=planets)

    def why(self, reasons: list[Reason], now: TransitPlanet) -> list[str]:
        return plain_why(reasons, now, self.lang)

    def event(self, event: TransitEvent) -> list[str]:
        """The cells of an event after its date: planet, what happens, where."""
        lang = self.lang
        what = self.say("table_events", event.kind).format(
            degree=degree_text(event.degree, lang),
            point=point_name(event.point, lang) if event.point else "",
        )  # fmt: skip
        where = f"{i18n.sign(event.sign, lang)}, {i18n.house(self.house(event.sign), lang)}"
        return [i18n.planet(event.planet, lang), what, where]

    def similar(self, planet: str) -> list[tuple[date, list[str]]]:
        """(start, cells) of a comparable past stretch of the planet and of its return."""
        found = self.transit.comparables.get(planet)
        if not found:
            return []
        lang, name = self.lang, i18n.planet(planet, self.lang)
        out = []
        for window, key in ((found.past, "past"), (found.ahead, "again")):
            if window:
                meaning = self.say("points", window.point) if window.point else self.theme(self.house(window.sign))
                dates = f"{i18n.fmt_date(window.start, lang)} - {i18n.fmt_date(window.end, lang)}"
                out.append((window.start, [dates, name, self.say("table", key), meaning]))
        return out

    def key_dates(self) -> Table:
        year = self.today + timedelta(days=365)
        events = [
            e for e in self.transit.events
            if e.date < year and (e.planet in CROSSING_PLANETS or e.planet in self.transit.focus)
        ]  # fmt: skip
        if len(events) > MAX_KEY_DATES:
            # drop the quick planets' sign changes first, then those of planets that are not in focus
            events = sorted(
                events,
                key=lambda e: (e.planet not in CROSSING_PLANETS, e.planet not in self.transit.focus, e.date),
            )
            events = events[:MAX_KEY_DATES]
        rows = [(e.date, [i18n.fmt_date(e.date, self.lang), *self.event(e)]) for e in events]
        for planet in self.transit.focus:
            rows += self.similar(planet)
        head = [self.say("table", k) for k in ("date", "planet", "event", "where_to")]
        return Table(id="key_dates", caption=self.say("key_dates_heading"), head=head,
                     rows=[cells for _, cells in sorted(rows, key=lambda r: r[0])])  # fmt: skip


def transit_section(
    chart: Chart, report: Report, person: Person, lang: str, trace: Trace | None = None, seed: str = ""
) -> Section:
    writer = _Writer(chart, report, person, lang, Trace() if trace is None else trace, seed)
    paragraphs: list[Paragraph] = []
    for planet in report.transit.focus:
        paragraphs += writer.focus(planet)
    tables = [writer.others(), writer.key_dates()]
    label = qa.phrases()["basis"]["label"][lang]
    paragraphs.append(Paragraph(text=f"{label}: {'; '.join(writer.facts)}{_STOP[lang]}", kind="basis"))
    return Section(id="planets_now", title=writer.say("title"), paragraphs=paragraphs, tables=tables)
