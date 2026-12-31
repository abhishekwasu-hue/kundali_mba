"""The words of the Part B report sections (change order 10, B1-B10).

`build(chart, transits, report, lang)` turns `engine.partb.compute_part_b` into blocks of plain localised data that
the PDF, web and app print as they are: {id, title, place, lines, groups: [{heading, lines}],
tables: [{caption, head, rows, marked}], link}. Every value comes from the same computed results as the body
of the report; dates are the periods' own. Scores and factors of a yoga stay internal (A5).
"""

from functools import cache, cached_property
from pathlib import Path

import yaml

from backend import audience, i18n
from backend.findings import Report
from backend.findings.scoring import lord_of, planet_strength
from backend.findings.windows import window_horizon
from backend.i18n.inflect import fill
from backend.narrator import depth_section, guidance
from backend.narrator.composer import _Composer, capital, fingerprint, window_text
from backend.narrator.qa import Facts
from backend.narrator.schema import Person
from backend.narrator.trace import Trace
from backend.narrator.wording import because, variant
from engine.audience import reader_of
from engine.constants import SEVEN
from engine.models import Chart
from engine.partb import PartB, compute_part_b
from engine.partb.sensitivity import Sensitivity

# where a reader of the app and the PDF meets each block
PLACES = {
    "summary": "top", "birth_time": "top", "panchang": "top", "houses": "charts", "vargas": "charts",
    "doshas": "strength", "dasha_life": "dasha", "remedies": "end", "vastu": "end", "glossary": "end",
}  # fmt: skip
# the areas of the summary's actions, weakest house first
SUMMARY_MATTERS = ("career_direction", "money", "education", "marriage", "health_habits")
# report parts that are read with less confidence -> the composed sections they colour
CONFIDENCE_SECTIONS = {
    "personality": ("personality",), "career": ("career",), "d10": ("career",), "marriage": ("partnership",),
    "d9": ("partnership",), "houses": ("career", "money", "learning", "family", "partnership", "health_mind"),
    "moon_traits": ("personality",), "timing": ("plan_12m", "coming_years"),
}  # fmt: skip


@cache
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "partb_phrases.yaml").read_text(encoding="utf-8"))


class _Writer:
    def __init__(self, chart: Chart, report: Report, lang: str, partb: PartB) -> None:
        self.chart, self.report, self.lang, self.b = chart, report, lang, partb
        self.today = report.as_of
        self.trace: Trace | None = None
        self.person = Person(first_name="-")

    @cached_property
    def fit(self) -> audience.Filter:
        return audience.Filter(reader_of(self.chart.birth.birth_date, self.today, self.person.life,
                                         self.person.activity), self.lang)  # fmt: skip

    def say(self, *path, **values) -> str:
        node = phrases()
        for key in path:
            node = node[key]
        text = node[self.lang]
        return fill(text, self.lang, **values) if values else text

    def p(self, planet: str) -> str:
        return i18n.planet(planet, self.lang)

    def planets(self, names: list[str]) -> str:
        return ", ".join(self.p(n) for n in names)

    def n(self, value) -> str:
        return i18n.num(value, self.lang)

    def date(self, value) -> str:
        return i18n.fmt_date(value, self.lang)

    def block(self, id_: str, lines=(), groups=(), tables=(), link=None) -> dict:
        return {"id": id_, "title": self.say("titles", id_), "place": PLACES[id_], "lines": [x for x in lines if x],
                "groups": [g for g in groups if g["lines"]], "tables": [t for t in tables if t["rows"]],
                "link": link}  # fmt: skip

    def table(self, head: list[str], rows: list[list[str]], caption: str = "", marked=()) -> dict:
        return {"caption": caption, "head": head, "rows": rows, "marked": list(marked)}

    # -- B2 ------------------------------------------------------------------------------------------------------
    def meaning(self, key: str, facts: str) -> str:
        """One of the phrasings of `key`, then the chart facts it rests on in brackets."""
        text = variant(key, fingerprint(self.chart), self.lang) + ("।" if self.lang == "hi" else ".")
        return because(text, facts, self.lang)

    def next_window(self) -> tuple[str, str, str] | None:
        """(phrase, matter, printed dates) of the earliest favourable window of the areas, from the one window
        function. A window that has already begun is never introduced as the next one."""
        writer = _Composer(self.chart, self.report, self.person, self.lang)
        found = []
        for order, kind in enumerate(SUMMARY_MATTERS):
            if kind == "marriage" and not (writer.reader.may_marry or writer.reader.married):
                continue  # not raised unasked
            if ahead := [t for t in writer.type_windows(kind)[0] if t.end > self.today]:
                first = min(ahead, key=lambda t: (t.start, t.end))
                found.append((max(first.start, self.today), order, kind, first))
        if not found:
            return None
        _, _, kind, window = min(found, key=lambda x: x[:2])
        dates = window_text([window], self.lang, window_horizon(self.today), self.today, mark=False)
        phrase = "window_running" if window.start <= self.today else "window"
        return phrase, writer.say("matter", kind), dates

    def strengths(self) -> list[str]:
        """The three houses the body's house table scores highest."""
        # a house the house table says needs effort is never called a strength while others are left
        # nor is one the twelve-house table reads as mild
        verdicts = depth_section.house_verdicts(self.chart, self.today)
        ranked = sorted(range(1, 13), key=lambda h: (needs_effort(self.chart, h), verdicts[h] == "mild",
                                                     -self.report.house_scores[h - 1], h))  # fmt: skip
        ranked = ranked[:3]
        return [self._strength(i, h) for i, h in enumerate(ranked)]

    def _strength(self, i: int, house: int) -> str:
        meaning = self.fit.terms(phrases()["houses"][house - 1][self.lang])
        meaning = meaning[:1].lower() + meaning[1:] if self.lang == "en" else meaning
        text = phrases()["summary"]["strength"][i][self.lang]
        h = i18n.house(house, self.lang)
        if not self.fit.fits(h, reading=True):  # money is not what the second and the twelfth house say to a child
            h = self.say("summary", "young_house", house)
        return self.placed(lord_of(self.chart, house), fill(text, self.lang, h=h, meaning=meaning))

    def birth_line(self) -> str:
        """Without a birth time only what holds all day is named, as in the panchang table below it."""
        x, lang = self.b.panchang, self.lang
        moon = None if x.moon_sign is None else i18n.sign(x.moon_sign, lang)
        star = None if x.nakshatra is None else i18n.nakshatra(x.nakshatra, lang)
        if not self.chart.time_dependent:
            return variant("birth", fingerprint(self.chart), lang, lagna=i18n.sign(self.chart.lagna.sign, lang),
                           moon=moon, nakshatra=star, pada=self.n(x.pada))  # fmt: skip
        if moon and star:
            return self.say("summary", "birth_unknown", moon=moon, nakshatra=star)
        if moon:
            return self.say("summary", "birth_unknown_sign", moon=moon)
        if star:
            return self.say("summary", "birth_unknown_nakshatra", nakshatra=star)
        return self.say("summary", "birth_unknown_none")

    def summary(self) -> dict:
        chart, b = self.chart, self.b
        first = self.birth_line()
        now, running = [], []
        for level, row in zip(i18n.DASHA_LEVELS, b.dashas.current, strict=False):
            running.append([i18n.period_name(row.lord, level, self.lang), self.date(row.end)])
        if not b.dashas.available:
            now.append(self.say("summary", "no_dasha"))
        if window := self.next_window():
            now.append(self.say("summary", window[0], matter=window[1], periods=window[2]))
            if chart.time_dependent:
                now.append(self.say("summary", "window_provisional"))
        else:
            now.append(self.say("summary", "no_window"))
        now.append(self.placed("saturn", self.saturn()))
        scores = self.report.house_scores
        areas = guidance.weakest_areas(scores)
        confirm = [self.say("summary", "confirm")] if b.sensitivity.confirm_birth_time else []
        actions = [self.action(a) for a in areas[: 3 - len(confirm)]] + confirm
        groups = [
            {"heading": self.say("summary", "strengths_head"), "lines": self.strengths()},
            {"heading": self.say("summary", "now_head"), "lines": now},
            {"heading": self.say("summary", "actions_head"), "lines": actions},
        ]
        head = [self.say("table", "period"), self.say("table", "to")]
        tables = [self.table(head, running, self.say("summary", "now_head"))]
        return self.block("summary", [first], groups, tables)

    def action(self, area: str) -> str:
        """The step of an area: the guidance library's for where the house's lord stands, else the area's own; then
        that placement in brackets."""
        house = guidance.ACTION_HOUSES[area]
        lord, placed, found, text = guidance.house_step(self.chart, house, self.lang, fingerprint(self.chart))
        reason = fill(depth_section.phrases()["line"]["placed_reason"][self.lang], self.lang,
            p=self.p(lord), placed=i18n.house(placed, self.lang))  # fmt: skip
        rules = found.get("rule_ids", []) if text else []
        if not (text and self.fit.fits(text)):  # the area's own step, or what is advised at the reader's age
            text = self.fit.text(self.say("summary", "action", area))
        line = because(text, reason, self.lang)
        if self.trace is not None:
            self.trace.add(line, [f"c.house.{house}.lord.{lord}", f"c.house.{house}.lord_in.{placed}"],
                           rules)  # fmt: skip
        return line

    def placed(self, planet: str, text: str) -> str:
        """`text`, then where the planet it turns on stands (change order 11, S10)."""
        base = self.chart.moon_sign if self.chart.time_dependent else self.chart.houses[0].sign
        house = (self.chart.planets[planet].sign - base) % 12 + 1
        reason = fill(depth_section.phrases()["line"]["placed_reason"][self.lang], self.lang,
            p=self.p(planet), placed=i18n.house(house, self.lang))  # fmt: skip
        line = because(text, reason, self.lang)
        if self.trace is not None:
            self.trace.add(line, [f"c.{planet}.house.{house}"])
        return line

    def saturn(self) -> str:
        """The Saturn period on the report date: running, in a break between two passes, or none."""
        gap = None
        for f in self.report.findings:
            if not f.id.startswith("saturn_"):
                continue
            spans = f.timing
            if not spans[0].start <= self.today < spans[-1].end:
                continue
            values = {"name": i18n.name("terms", f.plain_key.split(".")[1], self.lang),
                      "start": self.date(spans[0].start), "end": self.date(spans[-1].end)}  # fmt: skip
            if any(t.start <= self.today < t.end for t in spans):
                return capital(variant("saturn_on", fingerprint(self.chart), self.lang, **values))
            back = min(t.start for t in spans if t.start > self.today)
            gap = self.say("summary", "saturn_gap", back=self.date(back), **values)
        return gap or variant("saturn_off", fingerprint(self.chart), self.lang)

    # -- B1 ------------------------------------------------------------------------------------------------------
    def panchang(self) -> dict:
        x, lang = self.b.panchang, self.lang
        time = lambda value: self.n(value.strftime("%H:%M"))  # noqa: E731
        values = {
            "vaar": x.vaar and i18n.name("weekdays", x.vaar, lang),
            "sunrise": x.sunrise and time(x.sunrise),
            "sunset": x.sunset and time(x.sunset),
            "tithi": x.tithi and (
                f"{i18n.name('terms', f'{x.paksha}_paksha', lang)} "
                f"{i18n.name('tithis', 30 if x.tithi == 30 else (x.tithi - 1) % 15 + 1, lang)}"
            ),
            "nakshatra": None if x.nakshatra is None else
            f"{i18n.nakshatra(x.nakshatra, lang)}" + (f" - {self.n(x.pada)}" if x.pada else ""),
            "yoga": x.yoga and i18n.name("nitya_yogas", x.yoga, lang),
            "karana": x.karana and i18n.name("karanas", x.karana, lang),
            "moon_sign": None if x.moon_sign is None else i18n.sign(x.moon_sign, lang),
            "rashi_lord": x.rashi_lord and self.p(x.rashi_lord),
            "nakshatra_lord": x.nakshatra_lord and self.p(x.nakshatra_lord),
            **{k: getattr(x, k) and self.say("values", k, getattr(x, k))
               for k in ("varna", "vashya", "yoni", "gana", "nadi", "paya")},
        }  # fmt: skip
        rows = [[self.say("panchang", key), value] for key, value in values.items() if value]
        lines = []
        if self.chart.time_dependent:
            lines.append(self.say("panchang", "partial"))
        if x.vaar_basis == "civil_no_sunrise":
            lines.append(self.say("panchang", "civil"))
        head = [self.say("table", "item"), self.say("table", "value")]
        return self.block("panchang", lines, tables=[self.table(head, rows)])

    # -- B9 ------------------------------------------------------------------------------------------------------
    def houses(self) -> dict:
        lines = [
            self.say("house_line", no=self.n(n), n=capital(i18n.house(n, self.lang)),
                     meaning=phrases()["houses"][n - 1][self.lang])  # fmt: skip
            for n in range(1, 13)
        ]
        return self.block("houses", lines)

    def glossary(self) -> dict:
        # without a birth time no divisional chart is printed, so its words are not explained
        absent = {"navamsa", "dashamsa", "vargottama"} if self.chart.time_dependent else set()
        return self.block("glossary", [v[self.lang] for k, v in phrases()["glossary"].items() if k not in absent])

    # -- B4 ------------------------------------------------------------------------------------------------------
    def vargas(self) -> dict | None:
        if self.chart.time_dependent:
            return None
        d, lang = self.b.divisional, self.lang
        groups, tables = [], []
        for name, varga in (("d9", d.d9), ("d10", d.d10)):
            if name == "d10" and not self.fit.reader.works:  # as the career chapter
                continue
            facts = self.say("vargas", f"{name}_lagna", sign=i18n.sign(varga.lagna, lang), p=self.p(varga.lagna_lord),
                             h=self.n(varga.lagna_lord_house)).rstrip(".।")  # fmt: skip
            if name == "d10":
                facts += "; " + self.say("vargas", "d10_tenth", p=self.p(varga.tenth_lord),
                                         h=self.n(varga.tenth_lord_house)).rstrip(".।")  # fmt: skip
                if varga.d1_tenth_lord != varga.tenth_lord:
                    facts += "; " + self.say("vargas", "d10_d1_tenth", p=self.p(varga.d1_tenth_lord),
                                             h=self.n(varga.d1_tenth_lord_house)).rstrip(".।")  # fmt: skip
            lines = [self.meaning(f"{name}_head", facts)]
            if name == "d9":
                same = [self.p(x) if x != "lagna" else i18n.name("terms", "lagna", lang) for x in d.vargottama]
                lines.append(self.meaning("vargottama_some", ", ".join(same)) if same else
                             self.meaning("vargottama_none", self.p(varga.lagna_lord)))  # fmt: skip
            if varga.kendra_planets:
                lines.append(self.meaning(f"{name}_kendra", self.planets(varga.kendra_planets)))
            if name == "d9":
                for change, key in (("better", "d9_better"), ("weaker", "d9_weaker")):
                    if found := [x.planet for x in varga.planets if x.change == change]:
                        lines.append(self.meaning(key, self.planets(found)))
            title = i18n.name("terms", "navamsa" if name == "d9" else "dashamsa", lang)
            if name.upper() not in title:
                title = f"{title} ({name.upper()})"
            groups.append({"heading": title, "lines": lines})
            rows = [
                [self.p(x.planet), i18n.dignity_name(x.d1_dignity, lang) if x.d1_dignity else "-",
                 i18n.sign(x.sign, lang), i18n.dignity_name(x.dignity, lang) if x.dignity else "-"]
                for x in varga.planets
            ]  # fmt: skip
            head = [self.say("table", k) for k in ("planet", "d1", "varga_sign", "varga_dignity")]
            tables.append(self.table(head, rows, title))
        return self.block("vargas", groups=groups, tables=tables)

    # -- B5 ------------------------------------------------------------------------------------------------------
    def doshas(self) -> dict:
        m, k = self.b.mangal, self.b.kalsarpa
        seed = fingerprint(self.chart)
        if m.status in ("present", "present_cancelled", "not_present"):
            key = {"present": "present", "present_cancelled": "cancelled", "not_present": "absent"}[m.status]
            status = variant(f"mangal_{key}", seed, self.lang)
        else:
            status = self.say("doshas", "mangal", m.status or "unknown")
        mangal, rules, houses = [], [], []

        def named(ids: list[str]) -> str:
            return "; ".join(self.say("doshas", "cancel", c) for c in dict.fromkeys(ids))

        for ref in m.references:
            if ref.afflicted and m.status:
                label = self.say("doshas", "reference", ref.reference)
                houses.append(self.say("doshas", "house", ref=label, h=self.n(ref.house)).rstrip(".।"))
                rules += ref.cancelled_by
                # "present" overall: a rule cancels only the reference it applies to, and says which
                if m.status == "present" and ref.cancelled_by:
                    mangal.append(self.say("doshas", "cancelled_ref", ref=label, rules=named(ref.cancelled_by)))
        if houses:
            status = because(status, "; ".join(houses), self.lang)
        mangal.insert(0, self.placed("mars", status))
        if rules:
            if m.status != "present":
                mangal.append(self.say("doshas", "rule", rules=named(rules)))
            mangal.append(self.say("doshas", "rule_source"))
        if m.status and "lagna" not in m.references_checked:
            mangal.append(self.say("doshas", "no_lagna"))
        if k.status == "partial":
            kalsarpa = [self.say("doshas", "kalsarpa", "partial", list=self.planets(k.outside))]
        else:
            kalsarpa = [variant("kalsarpa_absent", fingerprint(self.chart), self.lang) if k.status == "not_present"
                        else self.say("doshas", "kalsarpa", k.status or "unknown")]  # fmt: skip
        kalsarpa[0] = self.placed("rahu", kalsarpa[0])
        kalsarpa.append(self.say("doshas", "later"))
        return self.block("doshas", groups=[
            {"heading": i18n.name("terms", "mangal_dosha", self.lang), "lines": mangal,
             "dosha": "mangal" if m.status == "present" else ""},
            {"heading": i18n.name("terms", "kalsarpa", self.lang), "lines": kalsarpa,
             "dosha": "kalsarpa" if k.status in ("partial", "present") else ""},
        ])  # fmt: skip

    # -- B3 ------------------------------------------------------------------------------------------------------
    def dasha_life(self) -> dict | None:
        d, lang = self.b.dashas, self.lang
        if not d.available:
            return None
        head = [self.say("table", "period"), self.say("table", "from"), self.say("table", "to")]
        current = {(i, r.lord, r.start) for i, r in enumerate(d.current)}

        def table(rows, prefix: list[str], level: int, caption: str) -> dict:
            out, marked = [], []
            for r in rows:
                label = i18n.dasha_label([*prefix, r.lord], lang)
                notes = [
                    self.say("table", key)
                    for key, on in (("running", (level, r.lord, r.start) in current),
                                    ("before_birth", r.ended_before_birth),
                                    ("since_before_birth", r.started_before_birth and not r.ended_before_birth),
                                    ("beyond", r.continues_beyond_table))
                    if on
                ]  # fmt: skip
                if (level, r.lord, r.start) in current:
                    marked.append(len(out))
                out.append([f"{label} ({', '.join(notes)})" if notes else label, self.date(r.start), self.date(r.end)])
            return self.table(head, out, caption, marked)

        following = next((r for r in d.mahadashas if r.next), None)
        maha = d.current[0].lord if d.current else None
        tables = [table(d.mahadashas, [], 0, "")]
        if maha:
            tables.append(table(d.current_antardashas, [maha], 1, i18n.period_name(maha, "mahadasha", lang)))
        if following:
            tables.append(table(d.next_antardashas, [following.lord], 1,
                                i18n.period_name(following.lord, "mahadasha", lang)))  # fmt: skip
        return self.block("dasha_life", tables=tables)

    # -- B7 ------------------------------------------------------------------------------------------------------
    def birth_time(self) -> dict | None:
        s = self.b.sensitivity
        lines = []
        if s.changes and s.confirm_birth_time:
            items = []
            for change in s.changes:
                values = {}
                if change == "planet_houses":
                    values["list"] = self.planets(s.planet_houses_changed)
                elif change == "dasha_dates":
                    values["days"] = self.n(s.dasha_shift_days)
                items.append(self.say("birth_time", "changes", change, **values))
            lines.append(self.say("birth_time", "intro", minutes=self.n(round(s.minutes)), items=", ".join(items)))
            if s.lower_confidence:
                parts = ", ".join(self.say("birth_time", "parts", x) for x in s.lower_confidence)
                lines.append(self.say("birth_time", "provisional", parts=parts))
        for key, on in (("near_sunrise", s.near_sunrise), ("near_sunset", s.near_sunset),
                        ("edge", s.lagna_near_sign_edge)):  # fmt: skip
            if on:
                lines.append(self.say("birth_time", key))
        return self.block("birth_time", lines) if lines else None

    # -- B8 ------------------------------------------------------------------------------------------------------
    def remedy_planets(self) -> list[tuple[str, str]]:
        """(role, planet): the running Mahadasha and Antardasha lords and the weakest afflicted planet."""
        out = [(role, r.lord) for role, r in zip(("maha", "antar"), self.b.dashas.current, strict=False)]
        facts = Facts(self.chart)
        taken = {p for _, p in out}
        afflicted = [p for p in SEVEN if facts.afflicted(p) and p not in taken]
        if self.chart.time_dependent:  # strength and combustion move with the hour
            afflicted = []
        if afflicted:
            out.append(("weak", min(afflicted, key=lambda p: planet_strength(self.chart, p))))
        seen: set[str] = set()
        return [(role, p) for role, p in out if not (p in seen or seen.add(p))]

    def remedies(self) -> dict | None:
        chosen = self.remedy_planets()
        if not chosen:
            return None
        groups = []
        used_days: set[str] = set()
        for role, planet in chosen:
            entry = phrases()["remedies"]["planets"][planet]
            day = self.say("remedies", "day", planet)
            lines = [
                self.say("remedies", "mantra", mantra=entry["mantra"]),
                self.say("remedies", "stotra", stotra=entry["stotra"][self.lang]),
                self.say("remedies", "daan", day=day, grain=entry["grain"][self.lang]),
                self.say("remedies", "seva", seva=entry["seva"][self.lang]),
                self.say("remedies", "routine", routine=entry["routine"][self.lang]),
            ]
            if day not in used_days:  # two planets of one weekday: the fasting line is told once
                lines.append(self.say("remedies", "fast", day=day))
                used_days.add(day)
            groups.append({"heading": self.say("remedies", "role", role, p=self.p(planet)), "lines": lines})
        lines = [self.say("remedies", "intro"), self.say("remedies", "fast_note"), self.say("remedies", "footer")]
        return self.block("remedies", lines, groups)

    # -- B10 -----------------------------------------------------------------------------------------------------
    def vastu(self) -> dict:
        lines = [x[self.lang] for x in phrases()["vastu"]["lines"]]
        return self.block("vastu", lines, link={"label": self.say("vastu", "link"), "route": "/vastu"})

    # -- B6 ------------------------------------------------------------------------------------------------------
    def yoga_rows(self, rows: list[dict], source) -> list[dict]:
        """The body's yoga rows with their strength, plus the yogas only Part B knows. A weak yoga is worded
        modestly; `source` localises a classical reference."""
        rated: dict[str, list] = {}
        for y in self.b.yogas:
            if y.status == "present":
                key = "dainya" if y.detail == "dainya" else y.id
                rated.setdefault(key, []).append(y)
        order = ("weak", "moderate", "strong")
        known = {("dainya" if r.get("key") == "dainya" else r["id"]) for r in rows}
        for key, found in rated.items():
            if key not in known and key in phrases()["yogas"]["lines"]:
                planets = list(dict.fromkeys(p for y in found for p in y.planets))
                rows.append({"id": key, "planets": planets, "source": source(found[0].source),
                             "line": phrases()["yogas"]["lines"][key][self.lang]})  # fmt: skip
        for row in rows:
            key = row.pop("key", row["id"])
            if key in ADVERSE_YOGAS:
                row["adverse"] = key
            found = rated.get(key) or []
            strengths = [y.strength for y in found if y.strength]
            if not strengths:
                continue
            best = max(strengths, key=order.index)
            row["strength"], row["strength_label"] = best, self.say("yogas", "strength", best)
            if best == "weak":
                adverse = found[0].nature == "adverse"
                topic = self.say("yogas", "topics", "dainya" if found[0].detail == "dainya" else row["id"])
                row["line"] = self.say("yogas", "weak_adverse" if adverse else "weak",
                                       name=i18n.name("yogas", row["id"], self.lang), topic=topic)  # fmt: skip
        return rows


def needs_effort(chart: Chart, house: int) -> bool:
    """The house table's "needs effort" band (Sarvashtakavarga below 25)."""
    from backend.app.part1 import _house_band, _sign_of  # it imports this module

    return _house_band(chart.sav_by_sign[_sign_of(chart, house)]) == "attention"


# change order 15: these carry a factor card
ADVERSE_YOGAS = ("dainya", "shakata", "kemadruma")


# blocks of chart readings; the others are reference text (legend, glossary, traditional practices)
INTERPRETIVE = ("summary", "birth_time", "vargas", "doshas", "dasha_life")


def build(
    chart: Chart, report: Report, lang: str, yoga_rows: list[dict], source, vastu: bool = False,
    trace: Trace | None = None, person: Person | None = None,
) -> dict:  # fmt: skip
    """{"version", "blocks"} for part1; `yoga_rows` (the body's yogas) are completed in place. `person`: whose age
    and family decide which matters are dated."""
    writer = _Writer(chart, report, lang, compute_part_b(chart, report.as_of))
    writer.person = person or writer.person
    writer.trace = trace
    writer.yoga_rows(yoga_rows, source)
    blocks = [writer.summary(), writer.birth_time(), writer.panchang(), writer.houses(), writer.vargas(),
              writer.doshas(), writer.dasha_life(), writer.remedies(), writer.vastu() if vastu else None,
              writer.glossary()]  # fmt: skip
    blocks = [b for b in blocks if b]
    if trace is not None:
        for block in (b for b in blocks if b["id"] in INTERPRETIVE):
            for line in [*block["lines"], *(x for g in block["groups"] for x in g["lines"])]:
                trace.add(line, [f"c.partb.{block['id']}"])
    return {"version": 1, "blocks": blocks}


def confidence_sections(sensitivity: Sensitivity) -> set[str]:
    """The composed sections whose basis line says the birth time should be confirmed."""
    if not sensitivity.confirm_birth_time:
        return set()
    return {s for part in sensitivity.lower_confidence for s in CONFIDENCE_SECTIONS.get(part, ())}


__all__ = ["CONFIDENCE_SECTIONS", "PLACES", "build", "confidence_sections", "phrases"]
