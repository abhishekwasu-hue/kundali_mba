"""The template text of "Planets today and in the coming months", built from the transit data only."""

from datetime import timedelta
from functools import lru_cache
from pathlib import Path

import yaml

from backend import i18n
from backend.findings import Report
from backend.findings.scoring import lord_of, reference_houses
from backend.findings.transits import Reason, Window
from backend.narrator import qa
from backend.narrator.schema import Paragraph, Person, Section
from backend.narrator.trace import Trace, sentences
from engine.constants import PLANETS
from engine.models import Chart, TransitEvent, TransitPlanet
from engine.positions import aspected_signs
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
    def __init__(self, chart: Chart, report: Report, person: Person, lang: str, trace: Trace) -> None:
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
    def focus(self, planet: str) -> list[Paragraph]:
        lang, chart = self.lang, self.chart
        name = i18n.planet(planet, lang)
        now = next(x for x in self.transit.planets if x.id == planet)
        _, natal_house, _ = reference_houses(chart)
        ruled = [n for n in range(1, 13) if lord_of(chart, n) == planet]
        placed = natal_house(planet)
        # a house the planet both sits in and rules is named once, as its place
        others = [self.theme(n) for n in ruled if n != placed]
        rules = self.say("focus", "rules").format(themes=_series(others, lang)) if others else ""
        reason = self.say("focus", "placed").format(house=i18n.house(placed, lang))
        if ruled:
            houses = _join([i18n.house(n, lang) for n in ruled], lang)
            reason += "; " + self.say("focus", "ruler").format(houses=houses)
        reason = f"{name}: {reason}"
        self.facts.append(reason.replace("; ", ", "))
        natal = self.say("focus", "natal").format(
            name=self.person.first_name, planet=name, gift=self.say("planets", planet, "gift"),
            theme=self.theme(placed), rules=rules,
        )  # fmt: skip

        score = next(s for s in self.transit.scores if s.planet == planet)
        why = " ".join(self.why(score.reasons, now))  # plain words: the points stay internal (A5)
        current = self.say("focus", "now").format(
            theme=self.theme(self.house(now.sign)), sign=i18n.sign(now.sign, lang),
            degree=degree_text(now.degree, lang), now=self.say("planets", planet, "now"), why=why,
        )  # fmt: skip
        if now.retrograde and planet not in ("rahu", "ketu"):
            current += " " + self.say("focus", "retrograde")

        hits = [h for h in now.hits if h.point in self.transit.natal_points] or now.hits
        if hits:
            touched = self.say("focus", "hits").format(
                points=_series([self.say("points", h.point) for h in hits[:3]], lang),
            )
        else:
            touched = self.say("focus", "no_hits").format(theme=self.theme(self.house(now.sign)))
        seen = [self.house(s) for s in aspected_signs(planet, now.sign)]
        touched += " " + self.say("focus", "aspects").format(themes=_series([self.theme(n) for n in seen], lang))

        out = [
            self.paragraph(natal, planet, self.say("focus_heading").format(planet=name)),
            self.paragraph(current, planet),
            self.paragraph(touched, planet),
            self.paragraph(self.dates(planet), planet),
            self.paragraph(self.say("focus", "steps").format(action=self.say("planets", planet, "action")), planet),
        ]
        return out

    def why(self, reasons: list[Reason], now: TransitPlanet) -> list[str]:
        return plain_why(reasons, now, self.lang)

    def event_list(self, events: list[TransitEvent]) -> str:
        return "; ".join(event_text(e, self.lang, self.chart) for e in events)

    def dates(self, planet: str) -> str:
        lang = self.lang
        events = [e for e in self.transit.events if e.planet == planet]
        if planet in CROSSING_PLANETS:
            # stations and exact hits first, then the sign changes
            events = sorted(events, key=lambda e: (e.kind == "ingress", e.date))[:8]
        events = sorted(events, key=lambda e: e.date)[: 8 if planet in CROSSING_PLANETS else 4]
        if self.chart.time_dependent:  # no dasha without a birth time: the dates alone
            if events:
                text = self.say("focus", "dates_only").format(events=self.event_list(events))
            else:
                text = self.say("focus", "no_dates_only")
            return text + " " + self.comparable(planet)
        dasha = self.chart.running_dasha(self.today)[:2]
        label = i18n.dasha_label([d.lord for d in dasha], lang)
        values = {"dasha": label, "until": i18n.month_year(dasha[-1].end, lang)}
        if events:
            text = self.say("focus", "dates").format(events=self.event_list(events), **values)
        else:
            text = self.say("focus", "no_dates").format(**values)
        if events:
            running = [d.lord for d in self.chart.running_dasha(self.today)]
            touched = next((e.point for e in events if e.point in running), None)
            if planet in running:
                text += " " + self.say("focus", "dasha_own")
            elif touched:
                text += " " + self.say("focus", "dasha_point").format(lord=i18n.planet(touched, lang))
            else:
                text += " " + self.say("focus", "dasha_other")
        # name every later period the listed dates fall in
        last = max((e.date for e in events), default=self.today)
        end = dasha[-1].end
        while end < last:
            following = self.chart.running_dasha(end)[:2]
            text += " " + self.say("focus", "next_dasha").format(
                dasha=i18n.dasha_label([d.lord for d in following], lang),
                start=i18n.month_year(end, lang), until=i18n.month_year(following[-1].end, lang),
            )  # fmt: skip
            end = following[-1].end
        return text + " " + self.comparable(planet)

    def comparable(self, planet: str) -> str:
        if found := self.transit.comparables.get(planet):
            return self.past(found.past, found.ahead)
        return ""

    def past(self, past: Window, ahead: Window | None) -> str:
        lang = self.lang
        meaning = self.say("points", past.point) if past.point else self.theme(self.house(past.sign))
        text = self.say("focus", "past").format(
            start=i18n.fmt_date(past.start, lang), end=i18n.fmt_date(past.end, lang), meaning=meaning
        )
        if ahead:
            key = "again_now" if ahead.start <= self.today else "again"
            text += " " + self.say("focus", key).format(
                start=i18n.fmt_date(ahead.start, lang), end=i18n.fmt_date(ahead.end, lang)
            )
        return text

    # -- the rest ----------------------------------------------------------------------------------------------
    def other(self, planet: str) -> Paragraph:
        lang = self.lang
        now = next(x for x in self.transit.planets if x.id == planet)
        house = self.house(now.sign)
        text = self.say("moon" if planet == "moon" else "other").format(
            planet=i18n.planet(planet, lang), sign=i18n.sign(now.sign, lang), degree=degree_text(now.degree, lang),
            theme=self.theme(house),
            now="" if planet == "moon" else self.say("planets", planet, "now"),
        )  # fmt: skip
        self.facts.append(f"{i18n.planet(planet, lang)}: {i18n.house(house, lang)}")
        return self.paragraph(text, planet, i18n.planet(planet, lang))

    def key_dates(self) -> list[Paragraph]:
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
            events = sorted(events[:MAX_KEY_DATES], key=lambda e: e.date)
        return [
            self.paragraph(
                _capital(event_text(e, self.lang, self.chart)) + _STOP[self.lang],
                KEY_DATES,
                self.say("key_dates_heading") if i == 0 else "",
            )
            for i, e in enumerate(events)
        ]


def transit_section(
    chart: Chart, report: Report, person: Person, lang: str, trace: Trace | None = None
) -> Section:
    writer = _Writer(chart, report, person, lang, Trace() if trace is None else trace)
    paragraphs: list[Paragraph] = []
    for planet in report.transit.focus:
        paragraphs += writer.focus(planet)
    for planet in (p for p in PLANETS if p not in report.transit.focus):
        paragraphs.append(writer.other(planet))
    paragraphs += writer.key_dates()
    label = qa.phrases()["basis"]["label"][lang]
    paragraphs.append(Paragraph(text=f"{label}: {'; '.join(writer.facts)}{_STOP[lang]}", kind="basis"))
    return Section(id="planets_now", title=writer.say("title"), paragraphs=paragraphs)
