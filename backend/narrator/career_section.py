"""The words of the career, job and trade reading (change order 13): report blocks and the tables of the questions.

Everything is computed by engine.career; here the verdicts, the rule paraphrases of content/rules_career and the
dates are laid out in the report's language. Only rules whose source was read are ever among the engine's hits. Every
line is registered in the trace with the chart conditions and rule ids it rests on.
"""

import re
from functools import cache
from pathlib import Path

import yaml

from backend import i18n
from backend.findings.windows import settled, tone_timeline
from backend.i18n.inflect import fill
from backend.narrator import depth_section
from backend.narrator.trace import Trace
from backend.narrator.validator import signs_in
from backend.narrator.wording import rank
from engine.career import compute_career, rules
from engine.models import Chart

# words no line about work or trade may carry: a question about the market is a question about trade
SPECULATION = re.compile(r"speculat|gambl|सट्ट|जुगार|जुआ|सट्ठे", re.IGNORECASE)
KIND_DOMAINS = {
    "career_direction": ("profession_field", "job"), "job_change": ("job",), "business": ("trade", "partnership"),
    "trade": ("trade", "wealth_gain", "wealth_retention", "partnership"),
}  # fmt: skip
RESULT = {"strong": "supported", "moderate_good": "supported", "moderate": "conditions", "weak": "prepare"}
BROAD = 4  # a rule listing this many houses reads nearly every chart: more particular ones are told first
AD_ROWS = 8


@cache
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "career_phrases.yaml").read_text(encoding="utf-8"))


@cache
def definitions() -> dict:
    return yaml.safe_load((rules.ROOT / "definitions.yaml").read_text(encoding="utf-8"))


@cache
def _records() -> dict:
    return {r["id"]: r for r in rules.load()}


class Reader:
    def __init__(self, chart: Chart, as_of, lang: str, seed: str, experience_years: float = 0,
                 tones=()) -> None:  # fmt: skip
        self.chart, self.lang, self.seed, self.today = chart, lang, seed, as_of
        # the periods agree with the month and year plan (`tones`), and the stages and sizes are built on that
        self.r = compute_career(chart, as_of, experience_years or None,
                                settle=settled(chart, tones or tone_timeline(chart, as_of)))  # fmt: skip
        self.known_time = not chart.time_dependent
        self.signs = {chart.lagna.sign, chart.moon_sign, *(p.sign for p in chart.planets.values())}

    def say(self, *path, **values) -> str:
        node = phrases()
        for key in path:
            node = node[key]
        text = node[self.lang]
        if isinstance(text, list):
            text = text[rank(self.seed, *path) % len(text)]
        return fill(text, self.lang, **values) if values else text

    def date(self, value) -> str:
        return i18n.month_year(value, self.lang)

    def span(self, start, end) -> str:
        return f"{self.date(start)} - {self.date(end)}"

    def pair(self, md: str, ad: str) -> str:
        return i18n.dasha_label([md, ad], self.lang)

    # -- rule texts ----------------------------------------------------------------------------------------------
    def usable(self, text: str) -> bool:
        named = {index for _, index in signs_in(text, self.lang)}
        return depth_section.usable(text, self.lang) and not SPECULATION.search(text) and named <= self.signs

    def rule_text(self, rule_id: str) -> str:
        rule = _records().get(rule_id)
        if not rule:
            return ""
        text = depth_section._inline(rule["text"][self.lang]).rstrip(".।")
        return text if self.usable(text) else ""

    def _order(self, h: dict) -> tuple:
        houses = (_records().get(h["rule_id"]) or {}).get("when", {}).get("house")
        broad = isinstance(houses, list) and len(houses) >= BROAD
        return -h["weight"], broad, rank(self.seed, h["rule_id"])

    def texts(self, hits: list[dict], limit: int, used: set[str], heavy: bool) -> tuple[list[str], list[dict]]:
        """(rule paraphrases, their hits): every weight-3 one when `heavy` (C3.4), then others up to `limit`, none
        of them told before."""
        out, taken, more = [], [], 0
        for h in sorted((h for h in hits if h["rule_id"]), key=self._order):
            must = heavy and h["weight"] >= 3
            if not must and (more >= limit or not h.get("counted", True)):
                continue
            text = self.rule_text(h["rule_id"])
            if not text and must:  # its words cannot be printed: name the verse instead
                source = _records()[h["rule_id"]]["source"]
                text = self.say("line", "verse", source=f"{source['work']} {i18n.num(source['chapter'], self.lang)}"
                                f".{i18n.num(source['verses'], self.lang)}")  # fmt: skip
            if not text or text.casefold() in used:
                continue
            used.add(text.casefold())
            out.append(text)
            taken.append(h)
            more += not must
        return out, taken

    def side(self, domains, polarity: str, limit: int, used: set[str]) -> tuple[list[str], list[dict]]:
        hits = [h for d in domains for h in self.r["domains"][d][polarity]]
        unique = {h["rule_id"]: h for h in hits}
        return self.texts(list(unique.values()), limit, used, polarity == "weakening")

    @staticmethod
    def conditions(hits: list[dict]) -> tuple[list[str], list[str]]:
        return ([c for h in hits for c in h["condition_ids"]] or ["c.career.no_rule"],
                [h["rule_id"] for h in hits if h["rule_id"]])  # fmt: skip

    # -- values ---------------------------------------------------------------------------------------------------
    def named(self, codes: list[str]) -> list[str]:
        """Field names; one with a word the report never prints (gem trade) is left out."""
        names = definitions()["fields"]
        found = [names[f][self.lang] for f in codes if f in names]
        return [x for x in found if depth_section.usable(x, self.lang)]

    def fields(self, most: int = 4) -> list[str]:
        """The livelihood planet's fields, those the tenth sign also names first."""
        own, sign = self.r["livelihood"]["fields"], self.r["tenth_sign"]["fields"]
        return self.named([f for f in own if f in sign] + [f for f in own if f not in sign])[:most]

    def current_period(self) -> dict | None:
        return next((p for p in self.r["dasha"] if p["start"] <= self.today < p["end"]), None)

    # -- tables ---------------------------------------------------------------------------------------------------
    def table(self, head, rows, caption: str = "", marked=()) -> dict:
        return {"caption": caption, "head": [self.say("head", h) for h in head], "rows": rows, "marked": list(marked)}

    def rank_table(self) -> dict:
        rows = []
        for x in self.r["comparison"]["ranked"]:
            good = "; ".join(f"{self.pair(p['md'], p['ad'])} ({self.span(max(p['start'], self.today), p['end'])})"
                             for p in x["good_periods"][:2])  # fmt: skip
            reading = self.say("verdict", x["verdict"]) if x["text_basis"] else self.say("value", "not_ranked")
            rows.append([i18n.num(x["rank"], self.lang), self.say("option", x["option"]), reading,
                         good or self.say("value", "none")])  # fmt: skip
        return self.table(("rank", "option", "reading", "good"), rows, self.say("caption", "rank"))

    def reading_cell(self, md: str, ad: str, verdict: str) -> str:
        return f"{self.pair(md, ad)}: {self.say('tone', verdict)}"

    def phase_table(self) -> dict:
        phases, rows = self.r["phases"], []
        for key, stage in (("prepare", phases["preparation"]), ("results", phases["results"])):
            for p in stage["periods"][:3]:
                stage_name = "results_slow" if key == "results" and p["verdict"] != "favourable" else key
                rows.append([self.say("value", stage_name), self.span(p["start"], p["end"]),
                             self.reading_cell(p["md"], p["ad"], p["verdict"])])  # fmt: skip
        if not phases["results"]["periods"]:
            rows.append([self.say("value", "results"), self.say("value", "none"), "-"])
        caption = self.say("caption", "phases")
        if phases["shortened"]:
            caption = f"{caption}. {self.say('caption', 'phases_short')}"
        return self.table(("stage", "period", "antardasha"), rows, caption)

    def window_table(self) -> dict:
        rows = []
        for w in self.r["windows"][:6]:
            readings = "; ".join(self.reading_cell(a["md"], a["ad"], a["verdict"]) for a in w["antardashas"])
            note = self.say("value", "careful") if w["inside_adverse"] else "-"
            rows.append([i18n.house(w["house"], self.lang), self.span(w["start"], w["end"]), readings, note])
        return self.table(("house", "period", "antardasha", "note"), rows, self.say("caption", "windows"))

    def dasha_table(self) -> dict:
        rows, marked = [], []
        for n, (p, s) in enumerate(zip(self.r["dasha"], self.r["advice"]["scale"], strict=True)):
            if n >= AD_ROWS:
                break
            if p["start"] <= self.today < p["end"]:
                marked.append(n)
            rows.append([self.pair(p["md"], p["ad"]), self.span(p["start"], p["end"]),
                         self.say("tone", p["verdict"]), self.say("value", s["stance"]),
                         self.say("value", "turns") if p["good_first_adverse_later"] else "-"])  # fmt: skip
        return self.table(("dasha", "period", "reading", "size", "note"), rows, self.say("caption", "dasha"), marked)

    def tables(self) -> list[dict]:
        """What every answer about work or trade carries: the two stages, and the windows with their Antardashas."""
        return [t for t in (self.phase_table(), self.window_table()) if t["rows"]]

    # -- report blocks ---------------------------------------------------------------------------------------------
    def block(self, id_: str, lines=(), groups=(), tables=(), link=None) -> dict:
        return {"id": id_, "title": self.say("titles", id_), "place": "career", "lines": [x for x in lines if x],
                "groups": [g for g in groups if g["lines"]], "tables": [t for t in tables if t["rows"]],
                "link": link}  # fmt: skip

    def weighing(self, trace: Trace) -> dict:
        used: set[str] = set()
        rows, groups = [], []
        for name, d in self.r["domains"].items():
            counted = [[h for h in d[side] if h.get("counted", True)] for side in ("supporting", "weakening")]
            label = self.say("domain", name)
            rows.append([label, self.say("verdict", d["verdict"]), *(i18n.num(len(x), self.lang) for x in counted)])
            lines = []
            for polarity, key, limit in (("supporting", "for", 3), ("weakening", "against", 3)):
                texts, hits = self.texts(d[polarity], limit, used, polarity == "weakening")
                if texts:
                    lines.append(trace.add(self.say("line", key, text="; ".join(texts)), *self.conditions(hits)))
            if not lines and any(counted):
                lines.append(trace.add(self.say("line", "as_above", domain=label), d["condition_ids"] or
                                       [f"c.career.domain.{name}"], d["rule_ids"]))  # fmt: skip
            partly = [h for h in d["partly"] if h["rule_id"]]
            texts, hits = self.texts(partly, 1, used, False) if name in ("trade", "job") else ([], [])
            if texts:
                lines.append(trace.add(self.say("line", "partly", text=texts[0]), *self.conditions(hits)))
            groups.append({"heading": f"{label}: {self.say('verdict', d['verdict'])}", "lines": lines})
        return self.block("career_weighing", groups=groups,
                          tables=[self.table(("area", "reading", "supports", "weakens"), rows)])  # fmt: skip

    def field_block(self, trace: Trace) -> dict:
        x, lines = self.r["livelihood"], []
        planet = i18n.planet(x["planet"], self.lang)
        if fields := self.fields(5):
            key = "livelihood" if x["agreement"] > 1 else "livelihood_split"
            line = self.say("line", key, p=planet, n=i18n.num(x["agreement"], self.lang),
                            of=i18n.num(x["of"], self.lang), fields=", ".join(fields))  # fmt: skip
            lines.append(trace.add(line, x["condition_ids"], x["rule_ids"]))
            state = x["strength"]
            line = self.say("line", "ease", p=planet, house=i18n.house(state["house"], self.lang),
                            state=self.say("strength", state["strength"]))  # fmt: skip
            lines.append(trace.add(line, state["condition_ids"]))
        tenth = self.r["tenth_sign"]
        if more := self.named(tenth["fields"])[:4]:
            line = self.say("line", "tenth", sign=i18n.sign(tenth["sign"], self.lang), fields=", ".join(more))
            lines.append(trace.add(line, tenth["condition_ids"], tenth["rule_ids"]))
        return self.block("career_fields", lines)

    def blocks(self, trace: Trace) -> list[dict]:
        """The report blocks; none without a birth time, since every one of them reads the houses."""
        if not self.known_time:
            return []
        advice = []
        if self.r["advice"]["retention"]:
            line = self.say("line", "retention")
            advice.append(trace.add(line, self.r["domains"]["wealth_retention"]["condition_ids"],
                                    self.r["domains"]["wealth_retention"]["rule_ids"]))  # fmt: skip
        advice.append(trace.add(self.say("line", "disclaimer"), ["c.career.disclaimer"]))
        link = {"route": "/income-plan", "label": self.say("link", "calculator")}
        return [
            self.weighing(trace), self.field_block(trace),
            self.block("career_compare", tables=[self.rank_table()]),
            self.block("career_timing", tables=self.tables()),
            self.block("career_advice", advice, tables=[self.dasha_table()], link=link),
        ]  # fmt: skip
