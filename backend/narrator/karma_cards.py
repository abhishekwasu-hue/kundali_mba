"""Change order 15: the factor cards, tempering notes and maturity lines of the existing report and the answers.

Which weaknesses get a card is read from what the report itself printed (the trace) and from the chart; the advice is
the guidance library's (backend/karma/contract.py). Every weakness is met here: a factor the library does not cover
yet is logged once and printed without a card (`MISSING`; the library's own validator fails the build for it)."""

import logging
import re
from datetime import date
from functools import cache
from pathlib import Path

import yaml

from backend import i18n
from backend.i18n.inflect import fill
from backend.karma import library
from backend.karma.contract import MissingGuidance, card
from backend.narrator import depth_section
from backend.narrator.career_section import SPECULATION
from backend.narrator.rules import VAGUE_DIGNITY, tips_in
from backend.narrator.trace import _key, sentences
from engine.constants import PLANETS
from engine.karma import capacity, temper, years_of_practice
from engine.karma.factors import Facts
from engine.models import Chart

log = logging.getLogger(__name__)
MISSING: set[str] = set()
ADVERSE = ("weakening", "care", "mixed")
YOGAS = ("dainya", "shakata", "kemadruma")  # adverse combinations of the existing report
SATURN = ("sade_sati", "ashtama_shani", "kantaka_shani")
QA_CARE = ("c_afflicted", "c_bad", "c_dv", "c_saturn", "c_malefic", "c_lord_in", "c_weak_house", "c_home_ties")
# the condition ids of this report that are no rule ids, for the guidance coverage check
FACTOR_IDS = (
    *(f"c.{p}.{w}" for p in PLANETS for w in ("combust", "war.lost", "dignity.debilitated", "strength.mild")),
    *(f"c.house.{n}.weak" for n in range(1, 13)),
    *(f"c.yoga.{y}" for y in YOGAS),
    "c.dosha.mangal", "c.dosha.kalsarpa",
    *(f"c.saturn.{k}" for k in SATURN),
    *(f"c.qa.{k}" for k in QA_CARE),
)  # fmt: skip
_WEAKNESS = {"combust": "combust", "war.lost": "war_lost", "dignity.debilitated": "debilitated",
             "strength.mild": "strength_mild"}  # fmt: skip
_HOUSE_SAV = re.compile(r"c\.house\.(\d+)\.sav\.(\d+)$")
_HOUSE_WEAK = re.compile(r"c\.house\.(\d+)\.combine\.(both_weak|house_weak_lord_strong)$")
# chart conditions a card's "why" can name, most telling first (phrases["fact"])
_FACTS = (
    ("lord_in", re.compile(r"c\.house\.(?P<h>\d+)\.lord_in\.(?P<m>\d+)$")),
    ("occupant", re.compile(rf"c\.house\.(?P<h>\d+)\.occupant\.(?P<p>{'|'.join(PLANETS)})$")),
    ("aspect", re.compile(rf"c\.house\.(?P<h>\d+)\.aspect\.(?P<p>{'|'.join(PLANETS)})$")),
    ("sits", re.compile(rf"c\.(?P<l>ad|pd|md)\.(?P<p>{'|'.join(PLANETS)})\.house_from_lagna\.(?P<h>\d+)$")),
    ("rules", re.compile(rf"c\.(?P<l>ad|pd|md)\.(?P<p>{'|'.join(PLANETS)})\.rules_house\.(?P<h>\d+)$")),
    ("period", re.compile(rf"c\.(?P<l>ad|pd|md)\.(?P<p>{'|'.join(PLANETS)})$")),
)  # fmt: skip
_BRACKET = re.compile(r"\s*\((?:[^()]|\([^()]*\))*\)")
_QA = re.compile(rf"c\.qa\.({'|'.join(QA_CARE)})\.([a-z]*)\.(\d*)$")
_PLANET = re.compile(rf"c\.({'|'.join(PLANETS)})\.(combust|war\.lost|dignity\.debilitated|strength\.mild)$")
_LORD = re.compile(r"c\.(?:lord:(\d+)|(?:house|sign|dignity|combust):([a-z]+))$")


@cache
def phrases() -> dict:
    return yaml.safe_load((Path(__file__).parent / "karma_phrases.yaml").read_text(encoding="utf-8"))


def note(key: str, lang: str) -> str:
    return phrases()["note"][key][lang]


class Deck:
    def __init__(self, chart: Chart, as_of: date, lang: str, track: dict | None = None) -> None:
        self.chart, self.today, self.lang, self.track = chart, as_of, lang, track
        self.capacity = capacity(chart, as_of, track)
        self.facts = Facts(chart, as_of)
        self.maturity = {m["planet"]: m for m in self.capacity["maturity"]}
        self.tempered = temper("care", self.capacity)
        self._told_temper = False

    def say(self, *path, **values) -> str:
        node = phrases()
        for key in path:
            node = node[key]
        return fill(node[self.lang], self.lang, **values)

    # -- cards ----------------------------------------------------------------------------------------------------
    def chart_why(self, conditions) -> str:
        """The chart facts a line was read from, as one sentence; "" when none can be named."""
        matched: list[tuple[str, dict]] = []
        for key, pattern in _FACTS:
            for c in conditions:
                if not (m := pattern.match(c)):
                    continue
                values = m.groupdict()
                twin = next((v for k, v in matched if k == key and "l" in values
                             and v | {"l": ""} == values | {"l": ""}), None)  # fmt: skip
                if twin is not None:  # one planet ruling two levels is said once
                    both = {twin["l"], values["l"]}
                    twin["l"] = "md_ad" if both == {"md", "ad"} else "ad_pd" if both == {"ad", "pd"} else twin["l"]
                elif len(matched) < 2:
                    matched.append((key, values))
        words = {"p": lambda v: i18n.planet(v, self.lang), "l": lambda v: self.say("fact", "level", v)}
        matched = [(key, {k: words.get(k, lambda v: i18n.num(int(v), self.lang))(v) for k, v in values.items()})
                   for key, values in matched]  # fmt: skip
        keys = [k for k, _ in matched]
        if keys == ["sits", "rules"] and all(
            matched[0][1][k] == matched[1][1][k] for k in "pl"
        ):  # said once, not twice
            matched = [("sits_rules", matched[0][1] | {"r": matched[1][1]["h"]})]
        found = [self.say("fact", key, **values) for key, values in matched]
        if not found:
            return ""
        return self.say("fact", "lead", facts=f" {self.say('fact', 'and')} ".join(dict.fromkeys(found)))

    def make(self, ids: list[str], what: str = "", why: str = "", extra: str = "") -> dict | None:
        facts = {k: v for k, v in (("what", what), ("why", why)) if v}
        try:
            made = card(ids, self.lang, facts)
        except MissingGuidance:
            if fresh := [i for i in ids if i not in MISSING]:
                log.warning("no guidance for %s", ", ".join(fresh))
                MISSING.update(fresh)
            return None
        out = made.model_dump()
        if extra:
            out["improves"] = f"{out['improves']} {extra}"
        return out

    def planet_factor(self, planet: str, kind: str) -> dict | None:
        key = _WEAKNESS[kind]
        name = i18n.planet(planet, self.lang)
        weak = fill(i18n.t("karmaWeakPlanet", self.lang), self.lang, planet=name)
        what = self.say(key, "what", p=name, weak=weak)
        m, extra = self.maturity[planet], ""
        if m["weak"]:
            extra = self.say("maturity", "passed" if m["passed"] else "ahead", p=name,
                             age=i18n.num(m["age"], self.lang),
                             note=i18n.t("karmaMaturityNote", self.lang).rstrip(".।"))  # fmt: skip
        if m["weak"] and key != "strength_mild":
            what = f"{what} {weak}"  # BPHS 24.145-148: reduced or late, not denied
        return self.make([f"c.{planet}.{kind}"], what, self.say(key, "why"), extra)

    def planet_cards(self, planet: str) -> list[dict]:
        kinds = [f["condition_id"].split(".", 2)[2] for f in self.facts.weaknesses(planet)]
        return [c for k in kinds if (c := self.planet_factor(planet, k))]

    def house(self, n: int, rule_ids=()) -> dict | None:
        from backend.narrator.transit_section import phrases as transit_phrases

        name, theme = i18n.house(n, self.lang), transit_phrases()["houses"][n][self.lang]
        what = self.say("house_weak", "what", h=name, theme=theme)
        what = what[:1].upper() + what[1:]
        return self.make([*rule_ids, f"c.house.{n}.weak"], what, self.say("house_weak", "why"))

    def yoga(self, key: str) -> dict | None:
        name = i18n.name("yogas", "parivartana" if key == "dainya" else key, self.lang)
        return self.make([f"c.yoga.{key}"], self.say("yoga", "what", y=name), self.say("yoga", "why"))

    def dosha(self, key: str) -> dict | None:
        return self.make([f"c.dosha.{key}"], self.say(key, "what"), self.say(key, "why"))

    def saturn(self, kind: str, start: date, end: date) -> dict | None:
        why = self.say("saturn", "why", start=i18n.month_year(start, self.lang), end=i18n.month_year(end, self.lang))
        return self.make([f"c.saturn.{kind}"], self.say("saturn", "what"), why)

    def rules(self, rule_ids, conditions=()) -> list[dict]:
        """One card per guidance entry among the adverse rules of a line."""
        found: dict[str, list[str]] = {}
        for i in rule_ids:
            record = library.record(i)
            if record and record.get("polarity") in ADVERSE:
                entry = library.find([i])
                found.setdefault(entry.id if entry else i, []).append(i)
        out = []
        for ids in found.values():
            text = library.record(ids[0])["text"][self.lang]
            entry, what = library.find(ids), ""
            if entry and not (depth_section.usable(text, self.lang) and not SPECULATION.search(text)):
                what = getattr(entry.term, self.lang)  # words the report never prints are not quoted on a card
            out.append(self.make([*ids, *conditions], what, self.chart_why(conditions)))
        return [c for c in out if c]

    def conditions(self, ids) -> list[dict]:
        """Cards for the weaknesses a line names by its chart conditions."""
        out: list = []
        for i in ids:
            if m := _HOUSE_SAV.match(i):
                out += [self.house(int(m[1]))] if int(m[2]) < 25 else []
            elif m := _HOUSE_WEAK.match(i):
                out.append(self.house(int(m[1])))
            elif (m := _PLANET.match(i)) and i in {f["condition_id"] for f in self.facts.weaknesses(m[1])}:
                out.append(self.planet_factor(m[1], m[2]))
        return [c for c in out if c]

    def sentence(self, conditions, rule_ids, text: str = "") -> list[dict]:
        """The cards of one printed sentence: its adverse rules, and the weaknesses among its conditions. A library
        sentence worded as weak is followed by the weaknesses of the planet it reads."""
        out = self.rules(rule_ids, conditions) + self.conditions(conditions)
        for c in conditions:
            if m := _QA.match(c):
                made = self.house(int(m[3])) if m[1] == "c_weak_house" else self.make([f"c.qa.{m[1]}"], text)
                out += [made] if made else []
        if any(c.startswith("c.lib.") and c.endswith(".weak") for c in conditions):
            for c in conditions:
                if m := _LORD.match(c):
                    planet = self.facts.lord(int(m[1])) if m[1] else m[2]
                    out += self.planet_cards(planet) if planet in PLANETS else []
        return out

    def lines(self, lines, trace) -> list[dict]:
        out = []
        for line in lines:
            for one in sentences(line):
                if found := trace.find(one):
                    out += self.sentence(*found, text=one)
        return unique(out)

    # -- notes ----------------------------------------------------------------------------------------------------
    def temper_notes(self) -> list[str]:
        """Beside an adverse period, never in place of its cautions (K3.2). Said in full once."""
        if not self.tempered["label"]:
            return []
        label = f"{i18n.t('karmaConsolidate', self.lang)}{'।' if self.lang == 'hi' else '.'}"
        if self._told_temper:
            return [label]
        self._told_temper = True
        conditions = " ".join(i18n.t(k, self.lang) for k in self.tempered["conditions"])
        return [f"{label} {conditions}", i18n.t(offset_key(self.tempered["offsets"]), self.lang)]

    def experience_note(self, start: date) -> list[str]:
        years = self.capacity["track"]["facts"].get("years_in_field")
        if years is None or start <= self.today:
            return []
        total = years_of_practice(years, self.today, start)
        return [fill(i18n.t("karmaExperienceNote", self.lang), self.lang, years=i18n.num(total, self.lang))]


def unique(cards: list[dict]) -> list[dict]:
    seen: set = set()
    return [c for c in cards if not ((key := (c["factor_id"], c["what"])) in seen or seen.add(key))]


def offset_key(offsets: list[str]) -> str:
    """Which of the two softens the caution: nothing about experience is said when no track record was given."""
    track = any(x.startswith("track.") for x in offsets)
    resilient = any(not x.startswith("track.") for x in offsets)
    return "karmaOffsetNote" if track and resilient else "karmaOffsetTrack" if track else "karmaOffsetResilience"


def relabel(table: dict, care_words: tuple[str, ...], label: str, skip: set[int] = frozenset()) -> bool:
    """K3.2 in a table of readings: a care reading of a period that is not over reads as the tempered label."""
    found = False
    for i, row in enumerate(table["rows"]):
        if i in skip:
            continue
        for k, cell in enumerate(row):
            for word in care_words:
                if isinstance(cell, str) and (cell == word or f": {word}" in cell):
                    row[k] = label if cell == word else cell.replace(f": {word}", f": {label}")
                    cell, found = row[k], True
    return found


def care_words(lang: str) -> tuple[str, ...]:
    """The words the two report writers print for a care reading."""
    from backend.narrator import career_section

    return (depth_section.phrases()["value"]["care"][lang], career_section.phrases()["tone"]["care"][lang])


def compact(groups, lang: str) -> None:
    """A guidance entry printed once in full; after that what is weak, one action and a pointer. `groups`: the card
    lists in the order they are printed."""
    seen: dict[str, set[str]] = {}
    full: set[str] = set()
    for cards in groups:
        kept = []
        for c in cards:
            told = seen.get(c["factor_id"])
            if not c["compact"] and c["factor_id"] not in full:  # a short card before it never takes its place
                full.add(c["factor_id"])
                seen.setdefault(c["factor_id"], set()).add(c["what"])
                kept.append(c)
            elif told is None:
                seen[c["factor_id"]] = {c["what"]}
                kept.append(c)
            elif c["what"] not in told:
                told.add(c["what"])
                kept.append(c | {"compact": True, "actions": c["actions"][:1], "practice": None,
                                 "closing": i18n.t("karmaCardPointer", lang)})  # fmt: skip
        cards[:] = kept


def compact_document(part1: dict, sections: list, lang: str) -> None:
    """One report: a guidance entry printed in full in part1 is short in the paragraphs after it (report.html prints
    part1 first), and no card repeats a sentence (backend/app/once.py). `sections`: the analysis sections, as models
    or plain dicts."""
    from backend.app.once import once_report  # that module's package imports this one

    full: set[str] = set()

    def walk(node) -> None:
        if isinstance(node, list):
            for x in node:
                walk(x)
        elif isinstance(node, dict):
            if node.get("type") == "factor" and not node["compact"]:
                full.add(node["factor_id"])
            for v in node.values():
                walk(v)

    walk(part1)
    for section in sections:
        for p in section["paragraphs"] if isinstance(section, dict) else section.paragraphs:
            for c in (p.get("cards") or []) if isinstance(p, dict) else p.cards:
                if c["factor_id"] in full and not c["compact"]:
                    c.update(compact=True, actions=c["actions"][:1], practice=None, closing="")
    once_report(part1, sections, lang)


class _NoCard:
    """Stands for a card the library cannot give yet, so that the chapter is still written."""

    factor_id = ""

    def model_dump(self) -> None:
        return None


def nature_block(deck: Deck, trace=None, printed=()) -> dict | None:
    """"Your nature, strengths and capacity" (backend/karma/chapter.py): the one call into it, laid out as a block of
    part1. Nothing while the chapter is not there. A new group starts at every titled paragraph and after the cards,
    so that each card stays directly beneath what it is about. `printed`: the sentences the report already has, which
    are not said again. `trace`: each sentence is linked to the chart conditions it was read from."""
    try:
        from backend.karma.chapter import chapter
    except ImportError:
        return None

    def make_card(ids, lang, facts=None):
        try:
            return card(ids, lang, facts)
        except MissingGuidance:
            if fresh := [i for i in ids if i not in MISSING]:
                log.warning("no guidance for %s", ", ".join(fresh))
                MISSING.update(fresh)
            return _NoCard()

    found = chapter(deck.chart, deck.lang, deck.today, deck.track, make_card=make_card)
    def key(one: str) -> str:  # without the bracketed source or placement: the same words are not said twice
        return _key(_BRACKET.sub("", one))

    said = {key(one) for line in printed for one in sentences(line)}

    def fresh(x: dict, section: str) -> str:
        kept = []
        for one in sentences(x["text"]):
            # a quoted line that breaks the report's own wording rules (a lifestyle tip, "own or exalted") is left out
            if key(one) not in said and not (tips_in(one, deck.lang) or VAGUE_DIGNITY.search(one)):
                said.add(key(one))
                kept.append(one)
        if trace is not None:
            for one in kept:
                trace.add(one, x["factors"] or [f"c.nature.{section}"])
        return " ".join(kept)

    groups: list[dict] = []
    for section in found["sections"]:
        groups.append({"heading": section["heading"], "lines": [], "cards": []})
        for x in section["blocks"]:
            if x is None:
                continue
            if x["type"] == "factor":
                groups[-1]["cards"].append(x)
                continue
            if x.get("title") or groups[-1]["cards"]:
                groups.append({"heading": x.get("title") or "", "lines": [], "cards": []})
            if text := fresh(x, section["id"]):
                groups[-1]["lines"].append(text)
    groups = [g for g in groups if g["lines"] or g["cards"]]
    return {"id": "nature", "title": found["title"], "place": "top", "lines": [], "groups": groups, "tables": [],
            "link": None}  # fmt: skip


def as_markdown(cards, notes, lang: str) -> list[str]:
    """The cards and notes beneath a paragraph or a group, for the review exports."""
    out = []
    for c in cards:
        head = lambda key: i18n.t(f"karmaCard{key}", lang)  # noqa: E731
        source = f" [{c['source']}]" if c["source"] else ""
        practice = f"{c['practice']['text']} [{c['practice']['source']}]" if c["practice"] else ""
        layers = [("Watch" if c.get("mixed") else "What", c["what"]), ("Why", c["why"] and c["why"] + source),
                  ("Daily", c["daily"]), ("Reduces", c["reduces"]), ("Actions", " ".join(c["actions"])),
                  ("Practice", practice), ("Improves", c["improves"])]  # fmt: skip
        out += [f"> **{head(name)}:** {text}" for name, text in layers if text]  # a layer said before is absent
        out += [f"> {c['closing']}"] if c["closing"] else []
        out += [""]
    return [*out, *notes]
