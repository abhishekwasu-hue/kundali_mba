"""Second opinion (PROMPT 17 part D): each factor a claim names is checked against the chart. What cannot be
recognised is returned as "not checked"; nothing is guessed, and nobody who made a claim is commented on."""

import re
from datetime import date
from functools import cache

from backend import i18n
from backend.app.trust.guard import normal
from backend.findings.scoring import planet_strength
from backend.karma.contract import MissingGuidance, card
from engine.models import Chart
from engine.partb.doshas import kalsarpa, mangal_dosha
from engine.partb.panchang import birth_panchang
from engine.partb.yogas import rated_yogas
from engine.transits import compute_transits

LANGS = ("mr", "hi", "en")
PLANETS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
_ALIASES = {
    "sun": ("सूर्य", "रवी", "रवि", "surya", "ravi"), "moon": ("चंद्र", "chandra"),
    "mars": ("मंगळ", "मंगल", "mangal"), "mercury": ("बुध", "budh"), "jupiter": ("गुरू", "गुरु", "बृहस्पति", "guru"),
    "venus": ("शुक्र", "shukra"), "saturn": ("शनी", "शनि", "shani"), "rahu": ("राहू", "राहु"), "ketu": ("केतू", "केतु"),
}  # fmt: skip
_ORDINALS = (
    ("प्रथम", "पहिल्या", "पहले", "first", "lagna", "लग्नात", "लग्न में"), ("द्वितीय", "दुसऱ्या", "दूसरे", "second"),
    ("तृतीय", "तिसऱ्या", "तीसरे", "third"), ("चतुर्थ", "चौथ्या", "चौथे", "fourth"),
    ("पंचम", "पाचव्या", "पांचवें", "fifth"), ("षष्ठ", "सहाव्या", "छठे", "sixth"), ("सप्तम", "सातव्या", "सातवें", "seventh"),
    ("अष्टम", "आठव्या", "आठवें", "eighth"), ("नवम", "नवव्या", "नौवें", "ninth"), ("दशम", "दहाव्या", "दसवें", "tenth"),
    ("एकादश", "अकराव्या", "ग्यारहवें", "eleventh"), ("द्वादश", "बाराव्या", "बारहवें", "twelfth"),
)  # fmt: skip
_MANGAL = r"(मंगळ|मंगल) ?(चा )?(दोष)|मांगलिक|मंगलीक|\bmanglik|\b(mangal|kuja) ?dosha?\b|\bmars dosha?\b"
_KALSARPA = r"काल ?सर्प|\bkaa?l ?sarpa?"
_SADE = r"साडे ?साती|साढे ?साती|\bsade ?sati"
_ASHTAMA = r"अष्टम (शनी|शनि)|ढैय|अढैया|\bashtama ?shani|\bdhaiya"
_DASHA = r"(महादशा|अंतर्दशा|अंर्तदशा|दशा|\b(maha|antar)?dasha)"
_HOUSE = r"(भाव|स्थान|घर|\bhouse|\bbhava?\b)"
_REMEDY = r"रत्न|खडा|नीलम|पुखराज|पूजा|यंत्र|शांती|शांति|अनुष्ठान|हवन|\bgem|\bsapphire|\bpuja|\bpooja|\byantra|\bhavan"
_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


@cache
def _planet_words() -> dict[str, str]:
    """word -> planet."""
    out = {}
    for p in PLANETS:
        for word in (*(i18n.planet(p, lang) for lang in LANGS), *_ALIASES[p]):
            out[normal(word)] = p
    return out


def _planets_in(text: str) -> list[tuple[int, str]]:
    found = []
    for word, p in _planet_words().items():
        edge = r"(?<![a-z])" if word.isascii() else ""
        tail = r"(?![a-z])" if word.isascii() else ""
        found += [(m.start(), p) for m in re.finditer(edge + re.escape(word) + tail, text)]
    return sorted(set(found))


@cache
def _yoga_words() -> dict[str, str]:
    out = {}
    names = {y for y in i18n.glossary()["yogas"]}
    for key in names:
        for lang in LANGS:
            core = re.sub(r"\s*\b(yoga|yog)\b|\s*(योग)$", "", normal(i18n.name("yogas", key, lang))).strip()
            if len(core) > 3:
                out[core] = key
        out[key.replace("_", " ")] = key
    return out


def parse(segment: str) -> list[tuple]:
    """The factors one sentence names: (kind, ...)."""
    text = segment.translate(_DIGITS)
    found: list[tuple] = []
    ashtama = re.search(_ASHTAMA, text)
    if re.search(_SADE, text):
        found.append(("sade_sati",))
    if ashtama:
        found.append(("ashtama_shani",))
    if re.search(_KALSARPA, text):
        found.append(("kalsarpa",))
    mangal = re.search(_MANGAL, text)
    if mangal:
        found.append(("mangal",))
    found += [("yoga", key) for word, key in _yoga_words().items() if word in text]
    planets = _planets_in(text)
    if mangal:  # the planet word inside "mangal dosha" is that factor, not a second one
        planets = [(i, p) for i, p in planets if not mangal.start() <= i < mangal.end()]
    if planets and re.search(_DASHA, text):
        year = re.search(r"\b(19|20)\d\d\b", text)
        found += [("dasha", p, int(year[0]) if year else None) for p in dict.fromkeys(p for _, p in planets)]
    elif planets and not (ashtama and len(planets) == 1):
        house = None
        number = re.search(rf"(?<!\d)(1[0-2]|[1-9])\s*(st|nd|rd|th|व्या|वें|वे|ला|ल्या)?\s*{_HOUSE}", text) \
            or re.search(rf"{_HOUSE}\s*(no\.? ?)?(1[0-2]|[1-9])(?!\d)", text)  # fmt: skip
        if number:
            house = int(next(g for g in number.groups() if g and g.isdigit()))
        else:
            for n, words in enumerate(_ORDINALS, 1):
                if any(normal(w) in text for w in words):
                    house = n
                    break
        if house:
            found += [("house", p, house) for p in dict.fromkeys(p for _, p in planets)]
    return list(dict.fromkeys(found))


def _practices(ids: list[str], lang: str) -> list[str]:
    try:
        made = card(ids, lang).model_dump()
    except MissingGuidance:
        return [i18n.t("p17So_practice1", lang), i18n.t("p17So_practice2", lang)]
    return made["actions"][:3]


def _say(key: str, lang: str, **values) -> str:
    text = i18n.t(f"p17So_{key}", lang)
    for name, value in values.items():
        text = text.replace("{" + name + "}", str(value))
    return text


def _result(factor, label, status, strength, cite, explanation, practices=()):
    return {"factor": factor, "label": label, "status": status, "strength": strength, "citation": cite,
            "explanation": explanation, "practices": list(practices)}  # fmt: skip


class Check:
    def __init__(self, chart: Chart, today: date, lang: str) -> None:
        self.chart, self.today, self.lang = chart, today, lang

    def mangal(self):
        s, lang = mangal_dosha(self.chart), self.lang
        status = {"present": "present", "not_present": "not_present", "present_cancelled": "depends",
                  None: "depends"}[s.status]  # fmt: skip
        count = sum(r.afflicted for r in s.references)
        strength = None if status == "not_present" or not count else ("weak", "moderate", "strong")[min(count, 3) - 1]
        key = "absent" if status == "not_present" else status
        ids = ["c.mangal.present"] if status != "not_present" else []
        return _result("mangal", _label("mangal", lang), status, strength,
                       i18n.t("p17Cite_mangal", lang), _say(f"{key}_mangal", lang),
                       _practices(ids, lang) if ids else [])  # fmt: skip

    def kalsarpa(self):
        s, lang = kalsarpa(self.chart), self.lang
        status = {"full": "present", "partial": "depends", "not_present": "not_present", None: "depends"}[s.status]
        key = "absent" if status == "not_present" else status
        strength = {"full": "strong", "partial": "weak"}.get(s.status)
        return _result("kalsarpa", _label("kalsarpa", lang), status, strength, i18n.t("p17Cite_kalsarpa", lang),
                       _say(f"{key}_kalsarpa", lang),
                       [] if status == "not_present" else _practices(["c.kalsarpa.full"], lang))  # fmt: skip

    def saturn(self, kind: str):
        lang, name = self.lang, i18n.t(f"p17Saturn_{kind}", self.lang)
        cite = i18n.t("p17Cite_saturn", lang)
        if birth_panchang(self.chart).moon_sign is None:
            return _result(kind, name, "depends", None, cite, _say("depends_saturn", lang))
        now = next((s for s in compute_transits(self.chart, self.today, years_ahead=1).saturn_periods
                    if s.current and s.kind == kind), None)  # fmt: skip
        if now is None:
            return _result(kind, name, "not_present", None, cite, _say("absent_saturn", lang, name=name))
        said = _say("present_saturn", lang, name=name, start=i18n.fmt_date(now.start, lang),
                    end=i18n.fmt_date(now.end, lang))  # fmt: skip
        return _result(kind, name, "present", None, cite, said, _practices([f"c.saturn.{kind}"], lang))

    def yoga(self, key: str):
        lang = self.lang
        name = i18n.name("yogas", key, lang)
        rows = [y for y in rated_yogas(self.chart) if y.id == key or y.name_key == key]
        present = [y for y in rows if y.status == "present"]
        shaky = self.chart.time_dependent or "lagna" in self.chart.time_sensitive
        if present:
            status, best = ("depends" if shaky else "present"), max(present, key=lambda y: y.score or 0)
        elif not rows or shaky or any(y.status == "cancelled" for y in rows):
            status, best = "depends", None
        else:
            status, best = "not_present", None
        cite = rows[0].source if rows else None
        key_ = "absent" if status == "not_present" else status
        adverse = [y for y in present if y.nature == "adverse"]
        return _result(f"yoga:{key}", name, status, best.strength if best else None, cite,
                       _say(f"{key_}_yoga", lang, name=name),
                       _practices([f"c.yoga.{key}"], lang) if adverse else [])  # fmt: skip

    def dasha(self, planet: str, year: int | None):
        lang, name = self.lang, i18n.planet(planet, self.lang)
        factor, cite = f"dasha:{planet}", i18n.t("p17Cite_dasha", lang)
        label = f"{name} {_label('dasha', lang)}"
        if self.chart.time_dependent:
            return _result(factor, label, "depends", None, cite, _say("depends_dasha", lang))
        first, last = (date(year, 1, 1), date(year, 12, 31)) if year else (self.today, self.today)
        runs = [(a.start, a.end) for m in self.chart.timeline for a in m.children
                if planet in (m.lord, a.lord) and a.start <= last and a.end > first]  # fmt: skip
        shown = i18n.num(year or self.today.year, lang)
        if not runs:
            return _result(factor, label, "not_present", None, cite,
                           _say("absent_dasha", lang, name=name, year=shown))  # fmt: skip
        periods = f"{i18n.fmt_date(runs[0][0], lang)} – {i18n.fmt_date(runs[-1][1], lang)}"
        strength = planet_strength(self.chart, planet)
        grade = "strong" if strength >= 0.66 else "moderate" if strength >= 0.4 else "weak"
        return _result(factor, label, "present", grade, cite,
                       _say("present_dasha", lang, name=name, year=shown, periods=periods),
                       _practices([f"c.{planet}.strength.mild"], lang) if grade == "weak" else [])  # fmt: skip

    def house(self, planet: str, house: int):
        lang, name, chart = self.lang, i18n.planet(planet, self.lang), self.chart
        factor, cite = f"house:{planet}:{house}", i18n.t("p17Cite_house", lang)
        label = f"{name} – {i18n.house(house, lang)}"
        sign = chart.planets[planet].sign
        counted = chart.house_of_sign(sign, "lagna")
        if not chart.time_dependent and counted == house:
            status, key = "present", "present"
        elif chart.time_dependent or chart.house_of_sign(sign, "moon") == house or _chalit(chart, planet) == house:
            status, key = "depends", "depends"
        else:
            status, key = "not_present", "absent"
        said = _say(f"{key}_house", lang, name=name, house=i18n.num(house, lang))
        strength = None
        if status == "present":
            value = planet_strength(chart, planet)
            strength = "strong" if value >= 0.66 else "moderate" if value >= 0.4 else "weak"
        return _result(factor, label, status, strength, cite, said,
                       _practices([f"c.house.{house}.weak"], lang) if strength == "weak" else [])  # fmt: skip


def _chalit(chart: Chart, planet: str) -> int | None:
    return chart.chalit.houses.get(planet)


def _label(key: str, lang: str) -> str:
    words = {"mangal": ("मंगळ दोष", "मंगल दोष", "Mangal dosha"), "kalsarpa": ("कालसर्प", "कालसर्प", "Kalsarpa"),
             "dasha": ("दशा", "दशा", "period"), "claim": ("दावा", "दावा", "Claim")}  # fmt: skip
    return words[key][LANGS.index(lang)]


def check(chart: Chart, claim: str, lang: str, today: date) -> tuple[list[dict], list[str]]:
    """(one result for each factor and one for each sentence that names none, notes)."""
    one, results, seen = Check(chart, today, lang), [], set()
    for sentence in (s.strip() for s in re.split(r"(?<!\d)\.|\.(?!\d)|[।!?;\n]", claim)):
        if not sentence:
            continue
        found = parse(normal(sentence))
        if not found:
            results.append(_result("unrecognised", sentence[:200], "not_checked", None, None,
                                   _say("not_checked", lang)))  # fmt: skip
            continue
        for factor in found:
            if factor in seen:
                continue
            seen.add(factor)
            kind, *args = factor
            if kind in ("sade_sati", "ashtama_shani"):
                results.append(one.saturn(kind))
            else:
                results.append(getattr(one, kind)(*args))
    notes = [_say("method", lang)]
    if re.search(_REMEDY, normal(claim)):
        # practices are promised only when a factor above has some
        notes.insert(0, _say("remedy" if any(r["practices"] for r in results) else "remedy_plain", lang))
    return results, notes
