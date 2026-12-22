"""The template text of "Planets today and in the coming months", built from the transit data only."""

from datetime import timedelta
from functools import lru_cache
from pathlib import Path

import yaml

from backend import i18n
from backend.findings import Report
from backend.findings.scoring import lord_of, reference_houses
from backend.findings.transits import Window
from backend.narrator.schema import Paragraph, Person, Section
from engine.constants import PLANETS
from engine.models import Chart, TransitEvent
from engine.positions import aspected_signs
from engine.transits import CROSSING_PLANETS, DAYS_BACK

KEY_DATES = "key_dates"
MAX_KEY_DATES = 15
_STOP = {"mr": ".", "hi": "।", "en": "."}


@lru_cache(maxsize=1)
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "transit_phrases.yaml").read_text(encoding="utf-8"))


def _join(items: list[str], lang: str) -> str:
    word = {"mr": "आणि", "hi": "और", "en": "and"}[lang]
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} {word} {items[-1]}"


def point_name(point: str, lang: str) -> str:
    natal = phrases()["natal"]
    if point == "lagna":
        return natal["lagna"][lang]
    return natal["planet"][lang].format(planet=i18n.planet(point, lang))


def degree_text(value: float, lang: str) -> str:
    return i18n.num(f"{value:.2f}", lang)


def event_text(event: TransitEvent, lang: str) -> str:
    return phrases()["events"][event.kind][lang].format(
        date=i18n.fmt_date(event.date, lang),
        planet=i18n.planet(event.planet, lang),
        sign=i18n.sign(event.sign, lang),
        degree=degree_text(event.degree, lang),
        point=point_name(event.point, lang) if event.point else "",
    )


def _capital(text: str) -> str:
    return text[:1].upper() + text[1:]


class _Writer:
    def __init__(self, chart: Chart, report: Report, person: Person, lang: str) -> None:
        self.chart, self.report, self.person, self.lang = chart, report, person, lang
        self.transit = report.transit
        self.today = report.as_of
        self.p = phrases()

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
        return Paragraph(text=" ".join(text.split()), planet=planet, heading=heading)

    # -- focus planet ------------------------------------------------------------------------------------------
    def focus(self, planet: str) -> list[Paragraph]:
        lang, chart = self.lang, self.chart
        name = i18n.planet(planet, lang)
        now = next(x for x in self.transit.planets if x.id == planet)
        _, natal_house, _ = reference_houses(chart)
        ruled = [n for n in range(1, 13) if lord_of(chart, n) == planet]
        # themes already contain "and", so a list of themes is separated by semicolons
        themes = "; ".join(self.theme(n) for n in ruled)
        rules = self.say("focus", "rules").format(themes=themes) if ruled else ""
        reason = f"{name}: {_join([i18n.house(n, lang) for n in [natal_house(planet), *ruled]], lang)}"
        natal = self.say("focus", "natal").format(
            name=self.person.first_name, planet=name, gift=self.say("planets", planet, "gift"),
            theme=self.theme(natal_house(planet)), rules=rules, reason=reason,
        )  # fmt: skip

        score = next(s for s in self.transit.scores if s.planet == planet)
        codes = list(dict.fromkeys(r.code for r in sorted(score.reasons, key=lambda r: -r.points)))
        why = " ".join(self.say("why", code) for code in codes[:3])
        current = self.say("focus", "now").format(
            theme=self.theme(self.house(now.sign)), sign=i18n.sign(now.sign, lang),
            degree=degree_text(now.degree, lang), now=self.say("planets", planet, "now"), why=why,
        )  # fmt: skip
        if now.retrograde and planet not in ("rahu", "ketu"):
            current += " " + self.say("focus", "retrograde")

        hits = [h for h in now.hits if h.point in self.transit.natal_points] or now.hits
        if hits:
            touched = self.say("focus", "hits").format(
                points="; ".join(self.say("points", h.point) for h in hits[:3]),
                targets=", ".join(point_name(h.point, lang) for h in hits[:3]),
            )
        else:
            touched = self.say("focus", "no_hits").format(theme=self.theme(self.house(now.sign)))
        seen = [self.house(s) for s in aspected_signs(planet, now.sign)]
        touched += " " + self.say("focus", "aspects").format(themes="; ".join(self.theme(n) for n in seen))

        out = [
            self.paragraph(natal, planet, self.say("focus_heading").format(planet=name)),
            self.paragraph(current, planet),
            self.paragraph(touched, planet),
            self.paragraph(self.dates(planet), planet),
            self.paragraph(self.say("focus", "steps").format(action=self.say("planets", planet, "action")), planet),
        ]
        return out

    def dates(self, planet: str) -> str:
        lang = self.lang
        events = [e for e in self.transit.events if e.planet == planet]
        if planet in CROSSING_PLANETS:
            # stations and exact hits first, then the sign changes
            events = sorted(events, key=lambda e: (e.kind == "ingress", e.date))[:5]
        events = sorted(events, key=lambda e: e.date)[: 5 if planet in CROSSING_PLANETS else 3]
        dasha = self.chart.running_dasha(self.today)[:2]
        label = i18n.dasha_label([d.lord for d in dasha], lang)
        values = {"dasha": label, "until": i18n.month_year(dasha[-1].end, lang)}
        if events:
            text = self.say("focus", "dates").format(events="; ".join(event_text(e, lang) for e in events), **values)
        else:
            text = self.say("focus", "no_dates").format(**values)
        # if the running period ends inside the dates just listed, say what follows it
        if events and dasha[-1].end < max(e.date for e in events):
            following = self.chart.running_dasha(dasha[-1].end)[:2]
            text += " " + self.say("focus", "next_dasha").format(
                dasha=i18n.dasha_label([d.lord for d in following], lang),
                start=i18n.month_year(dasha[-1].end, lang), until=i18n.month_year(following[-1].end, lang),
            )  # fmt: skip
        if comparable := self.transit.comparables.get(planet):
            text += " " + self.past(comparable.past, comparable.ahead)
        return text

    def past(self, past: Window, ahead: Window | None) -> str:
        lang = self.lang
        meaning = self.say("points", past.point) if past.point else self.theme(self.house(past.sign))
        clipped = past.start <= self.today - timedelta(days=DAYS_BACK)  # began before the year looked at
        text = self.say("focus", "past_until" if clipped else "past").format(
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
            theme=self.theme(house), house=i18n.house(house, lang),
            now="" if planet == "moon" else self.say("planets", planet, "now"),
        )  # fmt: skip
        return self.paragraph(text, planet, i18n.planet(planet, lang))

    def key_dates(self) -> list[Paragraph]:
        year = self.today + timedelta(days=365)
        events = [
            e for e in self.transit.events
            if e.date < year and (e.planet in CROSSING_PLANETS or e.planet in self.transit.focus)
        ]  # fmt: skip
        if len(events) > MAX_KEY_DATES:
            # keep the ones that matter most: focus planets, then stations and exact hits
            events = sorted(events, key=lambda e: (e.planet not in self.transit.focus, e.kind == "ingress", e.date))
            events = sorted(events[:MAX_KEY_DATES], key=lambda e: e.date)
        return [
            self.paragraph(
                _capital(event_text(e, self.lang)) + _STOP[self.lang],
                KEY_DATES,
                self.say("key_dates_heading") if i == 0 else "",
            )
            for i, e in enumerate(events)
        ]


def transit_section(chart: Chart, report: Report, person: Person, lang: str) -> Section:
    writer = _Writer(chart, report, person, lang)
    paragraphs: list[Paragraph] = []
    for planet in report.transit.focus:
        paragraphs += writer.focus(planet)
    for planet in (p for p in PLANETS if p not in report.transit.focus):
        paragraphs.append(writer.other(planet))
    paragraphs += writer.key_dates()
    return Section(id="planets_now", title=writer.say("title"), paragraphs=paragraphs)
