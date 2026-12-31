"""The facts printed in a detailed or a complete patrika, held against the chart they were computed from.

`problems(document, chart)` compares every table and fact list it knows - planet positions, divisional charts, houses,
points, karakas, dashas with their dates, yogas - with the chart, and reads the sentences with the reader shared with
the standard report (backend.narrator.facts). `without_wrong_text` takes out the blocks whose sentences state something
the chart does not hold, so that one bad line neither reaches the reader nor keeps a paid report back; a wrong table
cannot be mended that way and stays a problem.
"""

import logging
import re
from collections.abc import Iterator
from datetime import date, timedelta
from functools import cache

from backend import i18n
from backend.narrator.facts import FactReader, dates_in
from backend.narrator.partb_section import phrases as partb_phrases
from engine.constants import PLANETS, SIGN_LORDS, VIMSHOTTARI
from engine.models import Chart, Transits
from engine.transits import compute_transits

from . import rules
from .sections.cover import phrases, say

log = logging.getLogger(__name__)
_LATIN = str.maketrans("०१२३४५६७८९", "0123456789")
SKY = ("transits", "saturn", "timeline", "glance")  # sections that speak of the sky ahead
# sections with charts of their own (year chart, KP cusps, divisional charts, karakamsha) or with definitions only
OTHER_FRAME = ("varshaphal", "kp", "lalkitab", "jaimini", "vargas", "glossary", "remedies")


def _v(cell) -> str:
    return (cell["v"] if isinstance(cell, dict) else str(cell)).translate(_LATIN)


def _blocks(blocks: list[dict]) -> Iterator[dict]:
    for block in blocks:
        yield block
        yield from _blocks(block.get("blocks") or [])
        yield from _blocks([x for x in block.get("items") or [] if isinstance(x, dict) and x.get("type") == "chart"])


@cache
def _names(lang: str) -> dict[str, dict[str, int | str]]:
    return {
        "planet": {i18n.planet(p, lang): p for p in PLANETS},
        "sign": {i18n.sign(i, lang): i for i in range(12)},
        "nakshatra": {i18n.nakshatra(i, lang): i for i in range(27)},
        "house": {i18n.house(n, lang): n for n in range(1, 13)},
    }


class _Reader:
    def __init__(self, document: dict, chart: Chart) -> None:
        self.doc, self.chart, self.lang = document, chart, document["lang"]
        self.names, self.out = _names(self.lang), []

    def expect(self, where: str, what: str, said, real) -> None:
        if said != real:
            self.out.append(f"{where}: wrong {what}: {said}")

    def sign(self, i: int) -> str:
        return i18n.sign(i, self.lang)

    def planets(self, ids) -> str:
        return ", ".join(i18n.planet(p, self.lang) for p in ids)

    # -- tables and lists --------------------------------------------------------------------------------------
    def run(self) -> list[str]:
        for section in self.doc["sections"]:
            sid, blocks = section["id"], list(_blocks(section["blocks"]))
            if sid not in ("varshaphal", "kp", "lalkitab"):  # they have charts of their own
                for block in blocks:
                    if block["type"] == "chart":
                        self.drawn(sid, block)
                    elif block["type"] == "table":
                        self.table(sid, block)
            if sid == "dashas":
                for block in blocks:
                    self.titled(_v(block.get("title") or block.get("text") or ""))
            lists = [b["rows"] for b in blocks if b["type"] == "kv"]
            if sid == "cover" and lists:
                self.cover(lists[0])
            elif sid == "basic" and lists:
                self.basic(lists[0])
            elif sid == "houses":
                for n, rows in enumerate(lists, 1):
                    self.house(n, rows)
            elif sid == "planets":
                for p, rows in zip(PLANETS, lists, strict=False):
                    self.planet(p, rows)
        return list(dict.fromkeys(self.out))

    def cover(self, rows) -> None:
        said = {k: _v(v) for k, v in rows}
        birth = self.chart.birth
        born = i18n.fmt_date(birth.birth_date, self.lang).translate(_LATIN)
        spoken = (born, birth.birth_date.strftime("%d-%m-%Y"))
        day = said.get(say("cover", self.lang, "date"))
        if day is not None and day not in spoken:
            self.out.append(f"cover: wrong birth date: {day}")
        clock = re.search(r"\d\d:\d\d", said.get(say("cover", self.lang, "time"), ""))
        if clock and not self.chart.time_dependent:
            self.expect("cover", "birth time", clock[0], birth.birth_time.strftime("%H:%M"))

    def basic(self, rows) -> None:
        moon, lang = self.chart.planets["moon"], self.lang
        star = i18n.nakshatra(moon.nakshatra, lang)
        real = {
            "nakshatra": [star, f"{star} - {moon.pada}"],
            "moon_sign": [self.sign(moon.sign)], "rashi_lord": [i18n.planet(SIGN_LORDS[moon.sign], lang)],
            "nakshatra_lord": [i18n.planet(VIMSHOTTARI[moon.nakshatra % 9][0], lang)],
        }  # fmt: skip
        labels = {partb_phrases()["panchang"][k][lang]: k for k in real}
        for label, value in rows:
            if (key := labels.get(label)) and _v(value) not in real[key]:
                self.out.append(f"basic: wrong {key}: {_v(value)}")

    def house(self, n: int, rows) -> None:
        chart, lang, where = self.chart, self.lang, f"houses: house {n}"
        h = chart.houses[n - 1]
        none = rules.say("common", "none", lang)
        t = lambda key: rules.say("houses", key, lang)  # noqa: E731
        real = {
            rules.say("common", "sign", lang): self.sign(h.sign), t("lord"): i18n.planet(h.lord, lang),
            t("lord_at"): i18n.house(chart.planets[h.lord].house, lang),
            t("occupants"): self.planets(h.occupants) or none, t("aspects"): self.planets(h.aspected_by) or none,
            t("sav"): str(chart.sav_by_sign[h.sign]),
        }  # fmt: skip
        for label, value in rows:
            if label in real:
                self.expect(where, label, _v(value), real[label])

    def planet(self, p: str, rows) -> None:
        lang, x = self.lang, self.chart.planets[p]
        where = f"planets: {p}"
        common = lambda key: rules.say("common", key, lang)  # noqa: E731
        for label, value in rows:
            value = _v(value)
            if label == common("sign"):
                self.expect(where, "sign", value, self.sign(x.sign))
            elif label == common("dignity"):
                self.expect(where, "dignity", value.split(",")[0].strip(), i18n.dignity_name(x.dignity, lang))
            elif label == common("house"):
                self.expect(where, "house", value, i18n.house(x.house, lang))
            elif label == rules.say("planets", "rules_houses", lang) and x.lord_of:
                self.expect(where, "houses ruled", value, ", ".join(map(str, x.lord_of)))
            elif label == rules.say("planets", "periods", lang):
                self.period(where, [p], dates_in(value, lang))

    def drawn(self, sid: str, block: dict) -> None:
        """A drawn chart: birth chart, Moon chart, or the divisional chart its title names."""
        chart, title = self.chart, block["title"]
        code = re.search(r"\bD(\d+)\b", title.translate(_LATIN))
        varga = f"D{code[1]}" if code and sid in ("vargas", "career", "family", "wealth") else None
        if sid == "charts" and title == phrases("charts")["d9"][self.lang]:
            varga = "D9"
        if varga is None and (code or sid == "jaimini"):
            return
        if varga and varga != "D1" and varga not in chart.vargas:
            return
        signs = {p: chart.planets[p].sign for p in PLANETS} if varga in (None, "D1") else chart.vargas[varga]
        for sign, there in enumerate(block["chart"]["planets_by_sign"]):
            for p in there:
                if p["id"] in signs and signs[p["id"]] != sign:
                    self.out.append(f"{sid}: {title}: {p['id']} drawn in the wrong sign")
        lagna = block["chart"].get("lagna_sign")
        if lagna is not None and not chart.time_dependent:
            real = {chart.lagna.sign} if varga in (None, "D1") else {chart.vargas[varga]["lagna"]}
            if varga is None:  # the Moon chart, and charts drawn from it
                real.add(chart.moon_sign)
            if lagna not in real:
                self.out.append(f"{sid}: {title}: wrong lagna")

    def table(self, sid: str, block: dict) -> None:
        lang, head = self.lang, [_v(h) for h in block["head"]]
        rows = [[_v(c) for c in row] for row in block["rows"]]
        columns = [_v(c[lang]) for c in phrases("charts")["columns"]]
        if head == columns:
            self.positions(sid, rows)
        elif all(re.fullmatch(r"D\d+", h) for h in head[1:]) and len(head) > 1:
            for row in rows:
                p = self.names["planet"].get(row[0])
                for h, value in zip(head[1:], row[1:], strict=False) if p else ():
                    signs = self.chart.vargas.get(h) or {q: self.chart.planets[q].sign for q in PLANETS}
                    self.expect(sid, f"{h} sign of {p}", value, self.sign(signs[p]))
        elif sid == "ashtakavarga" and len(head) == 4 and rows and rows[0][1] in self.names["sign"]:
            for row in rows:
                self.expect(sid, f"points of {row[1]}", row[2], str(self.chart.sav_by_sign[self.names["sign"][row[1]]]))
        elif sid == "jaimini" and head[:3] == [_v(say("jaimini", lang, k)) for k in ("karaka", "planet", "sign")]:
            for row in rows:
                if p := self.names["planet"].get(row[1]):
                    self.expect(sid, f"sign of {p}", row[2], self.sign(self.chart.planets[p].sign))
                    if not self.chart.time_dependent:
                        self.expect(sid, f"house of {p}", row[3], str(self.chart.planets[p].house))
        elif sid == "yogas" and head[:2] == [_v(rules.say("yogas", k, lang)) for k in ("yoga", "status")]:
            self.yogas(rows)
        elif sid == "dashas":
            self.dashas(block["caption"], rows)
        else:
            self.places(sid, head, rows)
        self.chained(sid, rows)

    def positions(self, sid: str, rows) -> None:
        chart, lang = self.chart, self.lang
        for row in rows:
            p = self.names["planet"].get(row[0])
            x = chart.planets[p] if p else chart.lagna
            real = [self.sign(x.sign), f"{i18n.nakshatra(x.nakshatra, lang)} - {x.pada}"]
            said = [row[1], row[3]]
            if p:
                real += [str(x.house), ", ".join(map(str, x.lord_of)) or "-",
                         i18n.dignity_name(x.dignity, lang) if x.dignity else "-"]  # fmt: skip
                said += [row[6], row[7], row[8]]
            real.append(self.sign(chart.vargas["D9"][p or "lagna"]))
            for what, a, b in zip(("sign", "nakshatra", "house", "lordship", "dignity", "D9 sign") if p else
                                  ("sign", "nakshatra", "D9 sign"), [*said, row[10]], real, strict=True):  # fmt: skip
                self.expect(sid, f"{what} of {p or 'the lagna'}", a, b)

    def yogas(self, rows) -> None:
        formed = FactReader(self.chart, None, self.lang).yogas
        ids = {i18n.name("yogas", y, self.lang): y for y in i18n.glossary()["yogas"]}
        absent = rules.say("yogas", "not_formed", self.lang)
        for row in rows:
            if (yid := ids.get(row[0])) and (row[1] != absent) != (yid in formed):
                self.out.append(f"yogas: wrong status of {row[0]}: {row[1]}")

    def dashas(self, caption: str, rows) -> None:
        """Mahadashas; Antardashas and Pratyantars of the lord their caption names."""
        planets, lang = self.names["planet"], self.lang
        lead = {
            rules.say("dashas", "vim", lang): [],
            **{rules.say("dashas", k, lang, lord=name): [p] for name, p in planets.items() for k in ("antar", "praty")},
        }.get(caption)
        for row in rows if lead is not None else ():
            lords = [*lead, *(planets[c] for c in row if c in planets)]
            self.period("dashas", lords, [d for c in row for d in dates_in(c, lang)], exact=True)

    def titled(self, title: str) -> None:
        """"Moon - Ketu antardasha (from - to)": the heading over the reading of a period."""
        found = dates_in(title, self.lang)
        lords = [self.names["planet"][x] for x in re.split(r"\s+(?:-\s+)?", title.split("(")[0])
                 if x in self.names["planet"]]  # fmt: skip
        if len(found) == 2 and lords:
            self.period("dashas", lords, found, exact=True)

    def places(self, sid: str, head: list[str], rows) -> None:
        """"Places read": place, sign, ruler, planets there, planets aspecting."""
        signs, planets = self.names["sign"], self.names["planet"]
        if len(head) != 5:
            return
        for row in rows:
            if row[1] not in signs or row[2] not in planets:
                continue
            s = signs[row[1]]
            self.expect(sid, f"ruler of {row[1]}", row[2], i18n.planet(SIGN_LORDS[s], self.lang))
            there = {planets[x] for x in row[3].split(", ") if x in planets}
            real = {p for p in PLANETS if self.chart.planets[p].sign == s}
            if there != real:
                self.out.append(f"{sid}: wrong planets in {row[1]}: {row[3]}")

    # -- periods ---------------------------------------------------------------------------------------------------
    def chained(self, sid: str, rows) -> None:
        """A row that names a dasha and its dates: the dates lie in it. A cell with both is read as a sentence."""
        reader = FactReader(self.chart, None, self.lang)
        for row in rows:
            chains = [m for c in row for m in [reader.re["chain"].search(c)] if m]
            found = [d for c in row for d in dates_in(c, self.lang)]
            if len(chains) == 1 and found:
                words = {**self.names["planet"]}
                lords = [words[chains[0][g]] for g in "mad" if chains[0][g] in words]
                # Saturn's tables, and a window with its Pratyantar, name the period in which it begins
                lords = lords[:2] if sid == "glance" else lords  # "running until": the date may pass the Pratyantar
                self.period(sid, lords, found[:1] if sid == "saturn" or len(lords) == 3 else found)

    def period(self, where: str, lords: list[str], found, exact: bool = False) -> None:
        spans = [(p[-1].start, p[-1].end) for p in _paths(self.chart, lords)]
        if not spans:
            self.out.append(f"{where}: no such dasha: {'-'.join(lords)}")
        elif found:
            born, slack = self.chart.birth.birth_date, timedelta(days=1)
            low, high = max(born, min(d[0] for d in found)), max(born, *(d[1] for d in found))  # a stay may be older
            fits = any(a - slack <= low and high <= b + slack and
                       (not exact or (abs(max(a, born) - low) <= slack and abs(b - high) <= slack))
                       for a, b in spans)  # fmt: skip
            if not fits:
                self.out.append(f"{where}: not the dates of {'-'.join(lords)}: {low} {high}")


def _paths(chart: Chart, lords: list[str]) -> list[tuple]:
    level = [(p,) for p in chart.timeline if p.lord == lords[0]] if lords else []
    for lord in lords[1:]:
        level = [(*path, c) for path in level for c in path[-1].children if c.lord == lord]
    return level


# -- sentences ---------------------------------------------------------------------------------------------------------
_TEXT = {  # block type -> the fields that are sentences
    "note": ("text",), "heading": ("text",), "rule": ("text", "detail"), "claim": ("title", "net", "notes"),
    "factor": ("what", "why", "daily", "reduces", "actions", "improves", "closing"),
}  # fmt: skip


def _lines(block: dict) -> list[str]:
    out = []
    for key in _TEXT.get(block["type"], ()):
        value = block.get(key)
        out += value if isinstance(value, list) else [value] if value else []
    return out


def without_own(text: str, private: tuple[str, ...]) -> str:
    """The text without the person's own words, the longest first: an occupation that is also a word of a question
    must not break the question up. A word of one or two letters goes only where it stands alone."""
    for own in sorted(filter(None, private), key=len, reverse=True):
        if len(own) > 2:
            text = text.replace(own, " ")
        else:
            text = re.sub(rf"(?<![\w\u0900-\u0963]){re.escape(own)}(?![\w\u0900-\u0963])", " ", text)
    return text


def _wrong(block: dict | list[str], reader: FactReader, sid: str, private: tuple[str, ...]) -> list[str]:
    found = []
    for text in _lines(block) if isinstance(block, dict) else block:
        text = without_own(text, private)
        if text.startswith(_checklists(reader.lang)):
            continue
        found += reader.problems(text, sky=sid in SKY, places=sid not in OTHER_FRAME)
    return found


@cache
def _checklists(lang: str) -> tuple[str, ...]:
    """The lead of a line that lists what was looked for, not what was found."""
    return (rules.phrases("yogas")["cancel_checked"][lang].split("{")[0],)


def _reader(document: dict, chart: Chart, transits: Transits | None) -> FactReader:
    as_of = date.fromisoformat(str(document["as_of"]))
    return FactReader(chart, transits or compute_transits(chart, as_of), document["lang"], as_of)


def _walk(blocks: list[dict]) -> Iterator[dict]:
    for block in _blocks(blocks):
        yield block
        if block["type"] == "claim":
            yield from [*block["for"], *block["against"]]


def problems(document: dict, chart: Chart, transits: Transits | None = None,
             private: tuple[str, ...] = ()) -> list[str]:  # fmt: skip
    reader, out = _reader(document, chart, transits), _Reader(document, chart).run()
    for section in document["sections"]:
        for block in _walk(section["blocks"]):
            out += [f"{section['id']}: {p}" for p in _wrong(block, reader, section["id"], private)]
        for text in section["intro"]:
            out += [f"{section['id']}: {p}" for p in reader.problems(text, places=False)]
    return list(dict.fromkeys(out))


def without_wrong_text(document: dict, chart: Chart, transits: Transits | None = None,
                       private: tuple[str, ...] = ()) -> list[str]:  # fmt: skip
    """Take out, in place, every block whose sentences the chart does not bear out. Returns what was found."""
    reader, out = _reader(document, chart, transits), []

    def keep(blocks: list[dict], sid: str) -> list[dict]:
        kept = []
        for block in blocks:
            if found := _wrong(block, reader, sid, private):
                out.extend(f"{sid}: {p}" for p in found)
                if block["type"] != "factor":
                    continue
                for key in _TEXT["factor"]:  # a card must stay under the weakness it answers: only its line goes
                    value = block.get(key)
                    if isinstance(value, list):
                        block[key] = [x for x in value if not _wrong([x], reader, sid, private)]
                    elif value and _wrong([value], reader, sid, private):
                        block[key] = ""
            if block.get("blocks"):
                block["blocks"] = keep(block["blocks"], sid)
                if not block["blocks"]:
                    continue
            if block["type"] == "claim":
                block["for"], block["against"] = keep(block["for"], sid), keep(block["against"], sid)
                if not (block["for"] or block["against"]):
                    continue
            kept.append(block)
        return kept

    for section in document["sections"]:
        section["blocks"] = keep(section["blocks"], section["id"])
    if out:
        log.error("sentences taken out of a report, the chart does not bear them out: %s", out[:10])
    return out
