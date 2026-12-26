"""The words of the chart-specific depth sections (change order 11): S1-S7 as Part B style blocks.

Every line is registered in the trace with the chart conditions (and classical rule ids) it rests on (S10). A rule's
text or action is printed once per report: rule records repeat by design.
"""

from functools import cache
from pathlib import Path

import yaml

from backend import i18n
from backend.findings.windows import period_tone, tone_timeline
from backend.narrator import qa
from backend.narrator.rules import MAJORITY, VAGUE_DIGNITY, dasha_mentions, tips_in
from backend.narrator.trace import Trace
from backend.narrator.validator import contains, word_list
from engine.constants import PLANETS
from engine.depth import compute_depth, load_settings, rules, weigh
from engine.depth import houses as depth_houses
from engine.depth import natal as depth_natal
from engine.depth.context import Context
from engine.models import Chart

PLACES = {
    "houses12": "charts", "nakshatra": "charts", "jaimini": "strength", "strength": "strength", "antardasha": "dasha",
    "pratyantar": "dasha", "timeline": "dasha",
}  # fmt: skip
# the house a question of the form's category turns on (S1: the houses read in detail)
CATEGORY_HOUSE = {"career": 10, "money": 2, "education": 5, "family": 4, "marriage": 7, "health_lifestyle": 6,
                  "business": 7}  # fmt: skip
# the head house of each report area: its step is read in that section, so S1 does not repeat the action
AREA_HOUSES = (1, 10, 2, 5, 4, 7, 6)
MAX_DETAIL = 3
THEMES = {
    "wealth": "finance", "gains": "finance", "prosperity": "finance", "spending": "finance", "profit": "finance",
    "work": "career", "business": "career", "enterprise": "career", "employer": "career", "position": "career",
    "home": "family", "kin": "family", "marriage": "partnership", "relationships": "partnership",
    "love": "partnership", "knowledge": "learning", "education": "learning", "skills": "learning",
    "wisdom": "learning", "journeys": "travel", "relocation": "travel", "land": "property", "vehicles": "property",
    "devotion": "spiritual", "religion": "spiritual", "pilgrimage": "spiritual", "shrines": "spiritual",
    "faith": "spiritual", "charity": "community", "service": "community", "friends": "community",
    "reputation": "status", "honour": "status", "recognition": "status", "emotions": "mind", "spirit": "mind",
    "wellbeing": "health", "body": "health", "discipline": "health",
}  # fmt: skip


@cache
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "depth_phrases.yaml").read_text(encoding="utf-8"))


def usable(text: str, lang: str) -> bool:
    """A rule sentence that would break the report's wording rules is not printed."""
    plain = text.casefold()
    for sign in range(12):
        plain = plain.replace(i18n.sign(sign, lang).casefold(), " ")
    return not (
        any(contains(plain, p) for p in word_list("banned", lang)) or tips_in(text, lang)
        or VAGUE_DIGNITY.search(text) or MAJORITY.search(text) or dasha_mentions(text, lang)
    )  # fmt: skip


def _inline(text: str) -> str:
    """A rule text of several sentences read after one lead: the lead then covers all of it."""
    return text.strip().replace("। ", "; ").replace(". ", "; ")


def agreed(chart: Chart, row: dict, tones=()) -> dict:
    """The row's reading held against the tone the month and year plan prints for the same stretch (the dasha lords,
    Saturn over the Moon). Where the two disagree the report says "mixed", never both "favourable" and its opposite."""
    seen = {t.tone for t in tones if t.start < row["end"] and t.end > row["start"]}
    seen = seen or {period_tone(chart, [row["md"], row["ad"]])}
    against = {"favourable": "prepare", "care": "support"}.get(row["verdict"])
    return {**row, "verdict": "mixed"} if against in seen else row


def question_houses(questions) -> list[int]:
    out = [CATEGORY_HOUSE[q.category] for q in questions if q.category in CATEGORY_HOUSE]
    return list(dict.fromkeys(out or [10, 1]))[:MAX_DETAIL]


class _Writer:
    def __init__(self, chart: Chart, depth: dict, lang: str, trace: Trace, questions) -> None:
        self.chart, self.d, self.lang, self.trace, self.questions = chart, depth, lang, trace, questions
        self.seen: set[str] = set()

    def say(self, *path, **values) -> str:
        node = phrases()
        for key in path:
            node = node[key]
        text = node[self.lang]
        return text.format(**values) if values else text

    def p(self, planet: str) -> str:
        return i18n.planet(planet, self.lang)

    def n(self, value) -> str:
        return i18n.num(value, self.lang)

    def h(self, house: int) -> str:
        return i18n.house(house, self.lang)

    def date(self, value) -> str:
        return i18n.fmt_date(value, self.lang)

    def v(self, key: str) -> str:
        return self.say("value", key)

    def head(self, *keys) -> list[str]:
        return [self.say("head", k) for k in keys]

    def block(self, id_: str, lines=(), groups=(), tables=()) -> dict | None:
        out = {"id": id_, "title": self.say("titles", id_), "place": PLACES[id_], "lines": [x for x in lines if x],
               "groups": [g for g in groups if g["lines"]], "tables": [t for t in tables if t["rows"]],
               "link": None}  # fmt: skip
        return out if out["lines"] or out["groups"] or out["tables"] else None

    def table(self, head, rows, caption: str = "", marked=()) -> dict:
        return {"caption": caption, "head": head, "rows": rows, "marked": list(marked)}

    def once(self, rule_ids, field: str = "text", polarity: str | None = None) -> tuple[str, list[str]]:
        """(sentence, rule ids) of the most specific rule of the list that is not printed yet."""
        found = [r for r in map(rules.get, rule_ids) if r and (polarity is None or r.get("polarity") == polarity)]
        for rule in sorted(found, key=lambda r: -len(r["when"])):
            text = (rule.get(field) or {}).get(self.lang, "")
            if text and text not in self.seen and usable(text, self.lang):
                self.seen.add(text)
                return _inline(text), [rule["id"]]
        return "", []

    def led(self, lead: str, rule_ids, conditions, field: str = "text", polarity: str | None = None) -> str:
        text, ids = self.once(rule_ids, field, polarity)
        if not text:
            return ""
        return self.trace.add(self.say("line", "lead", lead=lead, text=text), conditions, ids)

    def act(self, lead: str, rule_ids, conditions) -> str:
        return self.led(self.say("line", "act_lead", lead=lead), rule_ids, conditions, "action")

    # -- S1 ------------------------------------------------------------------------------------------------------
    def houses(self) -> dict | None:
        rows = []
        for x in self.d["houses"]:
            lord = x["lord"]
            rows.append([
                f"{self.n(x['house'])}. {self.h(x['house'])}", i18n.sign(x["sign"], self.lang), self.n(x["sav"]),
                ", ".join(map(self.p, x["occupants"])) or "-", ", ".join(map(self.p, x["aspected_by"])) or "-",
                self.p(lord["planet"]), self.n(lord["house"]), self.v(x["verdict"]),
            ])  # fmt: skip
        groups = []
        for n in question_houses(self.questions):
            x = self.d["houses"][n - 1]
            lord = x["lord"]
            values = {"h": self.h(n), "p": self.p(lord["planet"]), "placed": self.h(lord["house"]),
                      "sign": i18n.sign(lord["sign"], self.lang), "sav": self.n(x["sav"]),
                      "v": self.v(x["verdict"])}  # fmt: skip
            line = self.say("line", "lord", **values)
            lead = self.say("line", "house_lead", p=values["p"], placed=values["placed"])
            lines = [self.trace.add(line[:1].upper() + line[1:], x["condition_ids"]),
                     self.led(lead, x["rule_ids"], x["condition_ids"])]  # fmt: skip
            if n not in AREA_HOUSES:
                lead = self.say("line", "act_for", h=self.h(n)).capitalize()
                lines.append(self.act(lead, x["rule_ids"], x["condition_ids"]))
            groups.append({"heading": self.h(n)[:1].upper() + self.h(n)[1:], "lines": [v for v in lines if v]})
        head = self.head("house", "sign", "sav", "in", "aspect", "lord", "lord_in", "verdict")
        note = []
        if self.d["provisional"]:
            note = [self.trace.add(self.say("line", "moon_note"), ["c.time_unknown"])]
        return self.block("houses12", note, groups, [self.table(head, rows)])

    # -- S3 ------------------------------------------------------------------------------------------------------
    def nakshatra(self) -> dict | None:
        x = self.d["nakshatra"]["moon"]
        if x["time_sensitive"] and self.chart.time_dependent:
            return None
        name = i18n.nakshatra(x["nakshatra"] - 1, self.lang)
        values = {"nak": name, "pada": self.n(x["pada"]), "sign": i18n.sign(x["pada_navamsa_sign"], self.lang),
                  "deity": phrases()["deity"][self.lang][x["nakshatra"] - 1]}  # fmt: skip
        lead = self.say("line", "moon_lead", nak=name, p=values["pada"])
        lines = [self.trace.add(self.say("line", "moon", **values), x["condition_ids"]),
                 self.led(lead, x["rule_ids"], x["condition_ids"]),
                 self.act(lead, x["rule_ids"], x["condition_ids"])]  # fmt: skip
        return self.block("nakshatra", lines)

    # -- S4 ------------------------------------------------------------------------------------------------------
    def answered_karakas(self) -> set[str]:
        """What a question's answer carries (S9) and the block therefore leaves to it."""
        out = set()
        for q in self.questions:
            if q.category in ("career", "business"):
                out |= {"amatyakaraka", "a10"}
            if q.category == "marriage":
                out |= {"darakaraka", "upapada"}
        return out

    def jaimini(self) -> dict | None:
        j = self.d["jaimini"]
        rows = [[self.v(k["karaka"]), self.p(k["planet"]), self.n(f"{k['degree']:.2f}"),
                 i18n.sign(k["sign"], self.lang)] for k in j["karakas"]]  # fmt: skip
        lines = []
        if j["time_sensitive"]:
            tie = self.say("line", "tie", list=", ".join(map(self.p, j["time_sensitive"])))
            lines.append(self.trace.add(tie, [f"c.jaimini.tie.{p}" for p in j["time_sensitive"]]))
        skip = self.answered_karakas()
        for k in j["karakas"]:
            if k["karaka"] in ("atmakaraka", "amatyakaraka", "darakaraka") and k["karaka"] not in skip:
                lead = self.say("line", "karaka_lead", name=self.v(k["karaka"]), p=self.p(k["planet"]))
                lines.append(self.led(lead, k["rule_ids"], k["condition_ids"]))
        for key, x in j["points"].items():
            if key in skip:
                continue
            text, ids = self.once(x["rule_ids"])
            if text:
                line = self.say("line", "point", name=self.v(key), sign=i18n.sign(x["sign"], self.lang),
                                h=self.h(x["house"]), text=text)  # fmt: skip
                lines.append(self.trace.add(line, x["condition_ids"], ids))
        return self.block("jaimini", lines, tables=[self.table(self.head("karaka", "planet", "degree", "sign"), rows)])

    def overall(self, planet: str) -> str:
        return self.v(self.d["strength"][planet]["verdict"])

    # -- S5, S7 --------------------------------------------------------------------------------------------------
    def strength(self) -> dict:
        by_planet = {a["planet"]: a for a in self.d["avasthas"]}
        rows = [[self.p(p), self.v(by_planet[p]["avastha"]), self.v(self.d["strength"][p]["verdict"])]
                for p in PLANETS]  # fmt: skip
        lines = []
        for state in ("yuva", "kumara", "bala", "vriddha", "mrita"):
            found = [a for a in by_planet.values() if a["avastha"] == state]
            if found:
                who = ", ".join(
                    self.say("line", "who_untimed", p=self.p(a["planet"]), v=self.overall(a["planet"]))
                    if self.chart.time_dependent else
                    self.say("line", "who", p=self.p(a["planet"]), h=self.h(self.chart.planets[a["planet"]].house),
                             v=self.overall(a["planet"]))
                    for a in found
                )  # fmt: skip
                text, ids = self.once(found[0]["rule_ids"])
                if text:
                    conds = [c for a in found for c in a["condition_ids"]]
                    lines.append(self.trace.add(self.say("line", "avastha", who=who, text=text), conds, ids))
        return self.block("strength", lines, tables=[self.table(self.head("planet", "avastha", "verdict"), rows)])

    # -- S2 ------------------------------------------------------------------------------------------------------
    def why(self, row: dict, lord: str) -> str:
        """The conditions of this chart that the matched rules ask for, in words."""
        p = self.chart.planets[lord]
        keys = []
        for found in map(rules.get, row["rule_ids"]):
            keys += [k for k in (found or {}).get("when", {}) if k.startswith("ad_") or k in ("moon_waxing",
                                                                                                "transit_support")]
        ids = set(row["condition_ids"])
        out = []
        timed = not self.chart.time_dependent
        if timed:
            out.append(self.say("fact", "from_lagna", n=self.h(p.house)))
        if p.dignity != "neutral":
            out.append(self.say("fact", "dignity", v=i18n.dignity_name(p.dignity, self.lang)))
        level = "md" if "pd" not in row else "ad"
        other = self.chart.planets[row[level]].sign
        out.append(self.say("fact", f"from_{level}", n=self.n((p.sign - other) % 12 + 1)))
        if p.combust:
            out.append(self.say("fact", "combust"))
        for key in ("with_benefic", "with_malefic", "with_lagna_lord", "with_yogakaraka"):
            if f"ad_{key}" in keys and any(i.endswith(f".{key}") for i in ids):
                out.append(self.say("fact", key))
        if "ad_is_yogakaraka" in keys and any(i.endswith(".is_yogakaraka") for i in ids):
            out.append(self.say("fact", "yogakaraka"))
        if "ad_rules_house" in keys and timed and p.lord_of:
            out.append(self.say("fact", "rules", n=", ".join(map(self.h, p.lord_of))))
        if "moon_waxing" in keys:
            out.append(self.say("fact", "waxing" if any(i.endswith(".moon_waxing") for i in ids) else "waning"))
        if "transit_support" in keys and any(i.endswith(".transit_support") for i in ids):
            out.append(self.say("fact", "transit"))
        out.append(self.say("fact", "strength", v=self.v(row["strength"])))
        return self.say("line", "ad_why", p=self.p(lord), facts=", ".join(out))

    def under(self, lord: str, label: str) -> str:
        """The period named with where its lord stands."""
        house = self.h(self.chart.planets[lord].house)
        return self.say("line", "placed_in", label=label, p=self.p(lord), house=house)

    def themes(self, row: dict) -> str:
        keys = dict.fromkeys(THEMES.get(t, t) for t in row["themes"])
        return ", ".join(self.say("themes", k) for k in list(keys)[:4] if k in phrases()["themes"])

    def period_table(self, rows: list[dict], levels: tuple[str, ...]) -> dict:
        out, marked = [], []
        for r in rows:
            if r["status"] == "current":
                marked.append(len(out))
            out.append([i18n.dasha_label([r[k] for k in levels], self.lang), self.date(r["start"]),
                        self.date(r["end"]), self.v(r["verdict"])])  # fmt: skip
        return self.table(self.head("period", "from", "to", "tone"), out, marked=marked)

    def period_lines(self, row: dict, lord: str, label: str, full: bool = True) -> list[str]:
        ids, lead = row["condition_ids"], self.why(row, lord)
        lines = []
        for polarity in ("good", "mixed", "care"):
            if (polarity == "mixed") and lines:
                continue
            if line := self.led(lead, row["rule_ids"], ids, polarity=polarity):
                lines.append(line)
        if not lines:
            return []
        if full and (themes := self.themes(row)):
            line = f"{self.under(lord, label)}: {self.say('line', 'themes', list=themes)}"
            lines.append(self.trace.add(line, ids, row["rule_ids"]))
        if full and row["conflict"]:
            text = self.say("line", "conflict", label=self.under(lord, label), v=self.v(row["verdict"]))
            lines.append(self.trace.add(text, ids, row["conflict"]["good"] + row["conflict"]["care"]))
        lines.append(self.act(self.under(lord, label), row["rule_ids"], ids))
        return [x for x in lines if x]

    def antardasha(self) -> dict | None:
        if self.chart.time_dependent:
            return None
        rows, groups = self.d["antardashas"], []
        for row in rows:
            if row["status"] == "past":
                continue
            label = i18n.dasha_label([row["md"], row["ad"]], self.lang)
            heading = f"{label}: {self.date(row['start'])} - {self.date(row['end'])}"
            groups.append({"heading": heading, "lines": self.period_lines(row, row["ad"], label)})
        return self.block("antardasha", groups=groups, tables=[self.period_table(rows, ("md", "ad"))])

    def pratyantar(self) -> dict | None:
        if self.chart.time_dependent:
            return None
        rows, groups = self.d["pratyantars"], []
        for row in rows[:4]:
            label = i18n.dasha_label([row["md"], row["ad"], row["pd"]], self.lang)
            heading = f"{label}: {self.date(row['start'])} - {self.date(row['end'])}"
            groups.append({"heading": heading, "lines": self.period_lines(row, row["pd"], label, full=False)})
        return self.block("pratyantar", groups=groups, tables=[self.period_table(rows, ("md", "ad", "pd"))])

    # -- S6 ------------------------------------------------------------------------------------------------------
    def because(self, theme: dict) -> str:
        out = []
        for c in theme["condition_ids"]:
            parts = c.split(".")
            if parts[2] in ("md_lord", "ad_lord"):
                out.append(self.say("why", parts[2], p=self.p(parts[3])))
            else:
                out.append(self.say("why", parts[2]))
        return "; ".join(list(dict.fromkeys(out))[:3])

    def timeline(self) -> dict:
        timed = not self.chart.time_dependent
        rows, lines = [], []
        matters = qa.phrases()["matter"]
        for y in self.d["timeline"]:
            years = f"{self.n(y['start'].year)}-{self.n(y['end'].year)}"

            def transit(planet: str, y=y) -> str:
                out = []
                for s in y[planet]:
                    text = i18n.sign(s["sign"], self.lang)
                    if s["enters_this_year"]:
                        text += f" ({self.date(s['start'])})"
                    houses = [self.n(s["house_from_lagna"])] if timed else []
                    houses.append(self.n(s["house_from_moon"]))
                    out.append(f"{text} {'/'.join(houses)} [{self.n(s['bav'])}]")
                return "; ".join(dict.fromkeys(out))

            changes = [f"{self.p(x['ad'])} ({self.date(x['start'])})" if x["changes_this_year"] else self.p(x["ad"])
                       for x in y["dashas"]] if timed else []  # fmt: skip
            phases = dict.fromkeys(self.v(x["kind"]) for x in y["saturn_phases"])
            theme = y["key_theme"][0]
            row = [f"{self.date(y['start'])} - {self.date(y['end'])}", transit("jupiter"), transit("saturn"),
                   ", ".join(phases) or "-", str(self.h(theme["house"]))]  # fmt: skip
            if timed:
                row.insert(1, ", ".join(changes))
                why = self.because(theme)
                line = self.say("line", "theme_head", years=years, h=self.h(theme["house"]), why=why)
                conds = list(theme["condition_ids"])
                if active := list(dict.fromkeys(w["subject"] for w in y["windows"] if w["subject"] in matters)):
                    names = ", ".join(matters[x][self.lang] for x in active)
                    line = f"{line.rstrip('.।')}; {self.say('line', 'window', matter=names)}"
                    conds += [f"c.year.window.{x}.{y['year']}" for x in active]
                lines.append(self.trace.add(line, conds))
            rows.append(row)
        keys = ["year", "jupiter", "saturn", "saturn_phase", "theme"]
        if timed:
            keys.insert(1, "dashas")
        legend = self.say("report", "transit_legend")
        return self.block("timeline", [legend, *lines] if timed else lines, tables=[self.table(self.head(*keys), rows)])


def build(chart: Chart, as_of, lang: str, trace: Trace, questions=(), windows=(), tones=()) -> list[dict]:
    """The depth blocks in printing order."""
    depth = compute_depth(chart, as_of, windows=windows)
    if not chart.time_dependent:
        tones = tones or tone_timeline(chart, as_of)
        for key in ("antardashas", "pratyantars"):
            depth[key] = [agreed(chart, row, tones) for row in depth[key]]
    w = _Writer(chart, depth, lang, trace, questions)
    blocks = [w.houses(), w.nakshatra(), w.jaimini(), w.strength(), w.antardasha(), w.pratyantar(), w.timeline()]
    return [b for b in blocks if b]


def house_verdicts(chart: Chart, as_of) -> dict[int, str]:
    """{house: strong | moderate | mild}, as the twelve-house table prints it."""
    return {x["house"]: x["verdict"] for x in depth_houses.analyse(Context(chart, as_of, load_settings()))}


def strength_factors(chart: Chart, lang: str) -> list[dict]:
    """S7 for the astrologer's view only: each planet's verdict with the factors and their weights."""
    say = phrases()
    out = []
    for planet in PLANETS:
        found = weigh(chart, planet)
        reasons = []
        for f in found["factors"]:
            name = f["id"].split(".")[2]
            measured = f" {i18n.num(f["value"], lang)}" if name in ("shadbala", "ishta", "vimshopaka") else ""
            reasons.append({"label": say["factor"][name][lang] + measured, "points": f["weight"]})
        out.append({"id": planet, "verdict": say["value"][found["verdict"]][lang], "reasons": reasons})
    return out


def unverified_jaimini(chart: Chart, as_of, lang: str) -> dict:
    """For the astrologer's view only: the matched Jaimini rules that could not be verified in the source text. They
    are never part of a customer's report."""
    say = phrases()
    layer = depth_natal.jaimini_layer(Context(chart, as_of, load_settings()))
    items = {k["karaka"]: k for k in layer["karakas"]} | layer["points"]
    lines = []
    for key, x in items.items():
        for rule in map(rules.get, x["unverified_rule_ids"]):
            lines.append(f"{say['value'][key][lang]}: {rule['text'][lang]} {rule['action'][lang]}")
    return {"title": say["titles"]["jaimini_unverified"][lang], "lines": lines}


def fixed_notes() -> set[str]:
    """Notes printed whatever the chart says: they explain the page, they are no reading."""
    return {v for key in ("need_detail", "transit_legend") for v in phrases()["report"][key].values()}
