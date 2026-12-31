"""What a text says about the chart, held against the chart itself (KUNDLI_RULES 11).

`FactReader(chart, transits, lang).problems(text)` reads the plain statements of a sentence - a planet in a sign or a
house, its dignity, the lagna, the Moon sign, the birth star, the running period, a period with its dates, bindus, a
named yoga or dosha - and returns those the computed chart does not bear out. It knows only what the engine computed,
never how the text was made, so it reads the rules text, a stored document and a language model's text alike.

A statement it cannot read is left alone: it is a check for wrong facts, not a grammar of every sentence. What it does
read is compared in the frame the sentence names: birth chart, a divisional chart, or the sky now and ahead.
"""

import re
from datetime import date, timedelta
from functools import cache, cached_property

from backend import i18n
from backend.findings.scoring import reference_houses
from backend.narrator import promises
from engine.constants import PLANETS, SIGN_LORDS
from engine.models import Chart, Transits
from engine.partb.doshas import kalsarpa, mangal_dosha
from engine.partb.yogas import rated_yogas
from engine.positions import dignity

_W = r"[\w\u0900-\u0963\u0966-\u097F]"
_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
END = r"(?:\s*[.।;!?])"

# other spellings a writer may use
_PLANETS = {
    "mr": {"sun": "रवि|सूर्य", "moon": "चंद्रमा|चन्द्र", "mars": "मंगल", "jupiter": "गुरु|बृहस्पती", "saturn": "शनि",
           "rahu": "राहु", "ketu": "केतु"},
    "hi": {"sun": "रवि", "moon": "चंद्रमा|चन्द्रमा|चन्द्र", "mars": "मङ्गल", "jupiter": "बृहस्पति",
           "saturn": "शनी", "rahu": "राहू", "ketu": "केतू"},
    "en": {},
}  # fmt: skip
_SIGN_STEMS = {"कन्या": "कन्य", "तूळ": "तू?ु?ळ", "धनू": "धनू|धनु", "धनु": "धनु"}
_ORDINAL = {
    "en": "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth",
    "mr": "पहिल् दुसऱ् तिसऱ् चौथ् पाचव् सहाव् सातव् आठव् नवव् दहाव् अकराव् बाराव्",
    "hi": "पहले दूसरे तीसरे चौथे पाँचवें छठे सातवें आठवें नौवें दसवें ग्यारहवें बारहवें",
}
_DIGNITY = {
    "en": {"exalted": r"exalted|exaltation|exalts", "debilitated": r"debilitated|debilitation|debility|fallen",
           "own": r"(?:in|is|at)?\s*(?:its |his |her )?own sign|own house", "moolatrikona": r"moolatrikona"},
    "mr": {"exalted": r"उच्च(?:\s*(?:राशीत|राशीचा|राशीची|राशीचे|रास|स्थितीत|चा|ची|चे))?|उच्चीचा|उच्चीची",
           "debilitated": r"नीच(?:\s*(?:राशीत|राशीचा|राशीची|राशीचे|रास|स्थितीत|चा|ची|चे))?|नीचीचा|नीचीची",
           "own": r"स्वराशीत|स्वराशीचा|स्वराशी|स्वरास|स्वगृही|"
                  r"स्वतःच्या राशीत", "moolatrikona": r"मूलत्रिकोण(?:ात)?|मूळत्रिकोण(?:ात)?"},
    "hi": {"exalted": r"उच्च(?:\s*(?:राशि में|राशि का|राशि|स्थिति में|का|की|के))?",
           "debilitated": r"नीच(?:\s*(?:राशि में|राशि का|राशि|स्थिति में|का|की|के))?",
           "own": r"स्वराशि(?:\s*में)?|स्वगृही|अपनी (?:ही )?राशि में", "moolatrikona": r"मूलत्रिकोण(?:\s*में)?"},
}  # fmt: skip
# nouns that make उच्च / नीच another word (higher education, high office), and "neecha bhanga"
_NOT_DIGNITY = re.compile(
    rf"^(?:\s*(?:शिक्षण|शिक्षा|पद|पदा|अधिकार|विद्या|बळ|बल|दर्ज|स्तर|वर्ग|लोग|आणि नीच|या नीच|-नीच|/)|{_W})|"
    rf"^\s*(?:दोष)?\s*भंग")
_NO = {
    "en": r"\b(?:not|no|none|never|nor|neither|without|cannot|isn't|doesn't)\b",
    "mr": rf"(?<!{_W})(?:नाही|नाहीत|नसल्याने|नसून|नसते|नसतो|नव्हे|नव्हते|नको|नका|नसेल|नसताना|बनत नाही)(?!{_W})",
    "hi": rf"(?<!{_W})(?:नहीं|न|नही|मत|बिना)(?!{_W})",
}
_IF = {
    "en": r"\b(?:if|when|whether|unless|would|means|refers|asks whether|tradition|a placing|between a lord)\b",
    "mr": rf"(?<!{_W})(?:जर|तर|तेव्हा|जेव्हा|असल्यास|झाल्यास|असता|म्हणजे|का|संकल्पना|परंपर\w*)(?!{_W})|"
          rf"(?:ल्यास)(?!{_W})",
    "hi": rf"(?<!{_W})(?:अगर|यदि|जब|तो|हो तो|होने पर|यानी|अर्थ|मतलब|क्या|अवधारणा|परंपरा)(?!{_W})",
}
_NOW = {
    "en": r"\b(?:now|today|currently|at present|current|running|presently)\b",
    "mr": rf"(?<!{_W})(?:सध्या|सध्याच्या|सध्याची|सध्याचा|आता|आज|चालू|सुरू|सुरु|गोचरात)(?!{_W})",
    "hi": rf"(?<!{_W})(?:अभी|अब|आज|इस समय|वर्तमान|चल रही|चल रहा|चालू|गोचर में|फ़िलहाल)(?!{_W})",
}
_SKY = {
    "en": r"\b(?:transit\w*|passing|passes|moves?|moving|enters?|entering|leaves?|leaving|coming (?:year|months)|"
          r"returns?|turns?|retrograde until|until|from \d|stays? (?:in|until)|ahead|soon)\b",
    "mr": r"गोचर|भ्रमण|जात आहे|जातो|जाते|जाईल|प्रवेश|येत्या|येतो|येईल|राहील|पर्यंत|पासून|मार्गी|पुढे|दरम्यान|"
          r"मधून|ातून",
    "hi": r"गोचर|भ्रमण|गुज़र|गुजर|जाएगा|जाता है|प्रवेश|आने वाले|आएगा|आता है|रहेगा|तक|मार्गी|आगे|के दौरान",
}
_BIRTH = {
    "en": r"\bat birth\b|\bbirth chart\b|\bnatal\b|\byour chart\b|\bwere born\b",
    "mr": r"जन्मकुंडली|जन्म कुंडली|जन्मतः|जन्मवेळी|जन्माच्या वेळी|कुंडलीत",
    "hi": r"जन्मकुंडली|जन्म कुंडली|जन्म के समय|कुंडली में|कुंडली के",
}
_VARGA = {
    "D9": r"navam[sś]h?a|\bD9\b|नवांश|नवमांश", "D10": r"da[sś]h?am[sś]h?a|\bD10\b|tenth divisional|दशमांश|दशांश",
}
# frames this reader does not compute: the sentence is not judged on places there
_OTHER = (
    r"\bD(?:[2-8]|1[1-9]|[2-9]\d)\b|drekkana|dwadas|dvadas|sapta[mv]|trims|hora\b|shasht|vimsam|"
    r"द्रेष्काण|सप्तमांश|सप्तांश|द्वादशांश|त्रिंशांश|चतुर्थांश|"
    r"karak[ao]?m|कारकांश|swamsa|स्वांश|arudha|आरूढ|आरुढ|upapada|उपपद|chalit|चलित|annual|varsha|"
    r"वर्ष(?:ाची )?कुंडली|वार्षिक|वर्षफल|muntha|मुंथा|"
    r"\bKP\b|केपी|cusp|sub lord|उपस्वामी|solar return|char dasha|चर दशा|padas?\b(?= falls)"
)
_NAK = {"en": r"nakshatra|birth star|\bstar\b|quarter", "mr": r"नक्षत्र|चरण", "hi": r"नक्षत्र|चरण"}
_YOGA_YES = {
    "en": r"\b(?:forms?|formed|form here|present|holds?|has|have|shows?|carr(?:y|ies)|applies|exists?|enjoy|"
          r"gives?|is running|there is|active|running)\b",
    "mr": rf"(?<!{_W})(?:आहे|आहेत|बनतो|बनला|बनते|होतो|झाला|लागू|दिसतो|असल्याने|तयार)(?!{_W})",
    "hi": rf"(?<!{_W})(?:है|हैं|बनता|बना|बनती|बन रहा|होता|लागू|मौजूद|दिखता|होने से)(?!{_W})",
}
# well-known names outside the library: the engine never found them, so no text may say that they are there
_UNKNOWN_YOGA = {
    "en": r"(?:lakshmi|laxmi|kubera?|akhanda samrajya|maha ?bhagya|kahala|parvata|chamara|shankha|sankha|bheri|"
          r"indra|dhwaja|"
          r"guru[- ]chandal|kaal? sarp|pitra dosha|angarak|grahan) ?(?:yoga|dosha)?",
    "mr": r"(?:लक्ष्मी|कुबेर|अखंड साम्राज्य|महाभाग्य|गुरु ?चांडाळ|अंगारक|ग्रहण|पितृ) ?(?:योग|दोष)",
    "hi": r"(?:लक्ष्मी|कुबेर|अखंड साम्राज्य|महाभाग्य|गुरु ?चांडाल|अंगारक|ग्रहण|पितृ) ?(?:योग|दोष)",
}
_SADE = {"en": r"sade[\s-]?sati", "mr": r"साडेसाती", "hi": r"साढ़े ?साती|साढ़ेसाती|साडेसाती"}
_KALA = {"en": r"kala?[\s-]?sarpa?", "mr": r"काल\s?सर्प", "hi": r"काल\s?सर्प"}
_MANGAL = {"en": r"mangal(?:ik)? dosha|manglik(?! rule)|kuja dosha", "mr": r"मंगळ ?दोष|मांगलिक(?! (?:नियम|कार्य))",
           "hi": r"मंगल ?दोष|मांगलिक(?! (?:नियम|कार्य))"}
_LEVEL = {
    "en": (r"Maha[\s-]?dasha", r"Antar[\s-]?dasha", r"Pratyantar(?:[\s-]?dasha)?"),
    "mr": (r"महादश(?:ा|े\w*)", r"अंतर्दश(?:ा|े\w*)", r"प्रत्यंतर(?:\s?दश(?:ा|े\w*))?"),
    "hi": (r"महादशा", r"अंतर्दशा", r"प्रत्यंतर(?:\s?दशा)?"),
}
_BINDU = {
    "en": r"(?:bindus?|points?)", "mr": r"(?:बिंदू|बिंदु|गुण)", "hi": r"(?:बिंदु|बिंदू|अंक)",
}
# a number that is a threshold, not a count
_LIMIT = re.compile(
    r"(?:below|under|over|above|than|least|most|about|or more|or fewer|or less|to|-|पेक्षा|किंवा|अधिक|जास्त|"
    r"कमी|ते|\d\s*से|से कम|से अधिक|से ज़्यादा|या)\s*$",
    re.I)
_LIMIT_AFTER = re.compile(r"^\s*(?:or (?:more|fewer|less)|to \d|-\s?\d|पेक्षा|किंवा|ते \d|से कम|से अधिक|"
                          r"से ज़्यादा|या (?:अधिक|उससे)|and above)", re.I)


def alternatives(words) -> str:
    return "|".join(sorted((w for w in words if w), key=len, reverse=True))


@cache
def planet_words(lang: str) -> dict[str, str]:
    """Every way of writing a planet -> its id."""
    out = {}
    for p in PLANETS:
        for word in (i18n.planet(p, lang), *_PLANETS[lang].get(p, "").split("|")):
            if word:
                out[word] = p
    return out


@cache
def _patterns(lang: str) -> dict[str, re.Pattern]:
    planets = alternatives(planet_words(lang))
    signs, houses = [], []
    for i in range(12):
        label, name = i18n.sign(i, lang), i18n.house(i + 1, lang)
        base = _SIGN_STEMS.get(label, "") if lang != "en" else ""
        stem = f"(?:{label}{'|' + base if base else ''})"
        ordinal, n = _ORDINAL[lang].split()[i], i + 1
        if lang == "en":
            suffix = {1: "st", 2: "nd", 3: "rd"}.get(n, "th")
            signs.append(f"(?P<s{i}>{label})")
            houses.append(f"(?P<h{n}>{name}|{n}{suffix} (?:house|bhava)|{ordinal} (?:house|bhava)|"
                          f"house (?:number )?{n}(?!\\d))")
        elif lang == "mr":
            signs.append(rf"(?P<s{i}>{stem}(?:े|ा|)(?:त(?!{_W})|मध्ये|तून(?!{_W}))|{label}\s+(?:राशीत(?:ून)?|"
                         rf"राशीमध्ये|राशीचा|राशीची|राशीचे))")
            word = rf"(?:{n}\s?(?:व्या|ल्या|ऱ्या|थ्या)|{ordinal}या)\s+(?:भाव|स्थान|घर)(?:ात(?:ून)?|ामध्ये|ी)"
            houses.append(rf"(?P<h{n}>{name}(?:ात(?:ून)?|ामध्ये|ी)|{name.split()[0]} (?:भाव|स्थान)(?:ात(?:ून)?|"
                          rf"ी)|{word}|"
                          rf"(?<!\d){n} (?:स्थानात|भावात|स्थानातून)|(?:स्थान|"
                          rf"भाव)(?: क्रमांक)? {n}(?!\d)(?: मध्ये| मधून)?)")
        else:
            signs.append(rf"(?P<s{i}>{label}\s+(?:राशि\s+)?(?:में|से))")
            word = rf"(?:{n}\s?(?:वें|वे|ले|रे|थे|ठे)|{ordinal})\s+(?:भाव|घर|स्थान)"
            houses.append(rf"(?P<h{n}>(?:{name}|{word}|(?:भाव|घर)(?: क्रमांक)? {n}(?!\d))\s*(?:में|से होकर|"
                          rf"से गुज़र|से गुजर))")
    b, e = rf"(?<!{_W})", rf"(?!{_W})"
    if lang == "en":
        place = (r"\b(?:in|into|through|occup(?:ies|ying)|tenant(?:s|ing)|enters|entering|:)\s+(?:the |your |its |"
                 r"his |her |house of the )?(?:zodiac )?(?:signs? )?(?:of )?")
        sign, house = place + f"(?:{'|'.join(signs)})" + e, place + f"(?:{'|'.join(houses)})" + e
    else:
        sign, house = b + f"(?:{'|'.join(signs)})", b + f"(?:{'|'.join(houses)})"
    level = _LEVEL[lang]
    case = {"mr": "(?:ा?(?:ची|च्या|चा|चे))?", "hi": r"(?:\s+(?:की|के))?", "en": ""}[lang]
    link = r"\s*(?:–|-|—|,|/|and|with|मधील|मध्ये|की|के|में)?\s*"
    return {
        "planet": re.compile(rf"{b}(?P<p>{planets}){e}"),
        "sign": re.compile(sign), "house": re.compile(house),
        "chain": re.compile(rf"{b}(?P<m>{planets}){case}\s*{level[0]}(?:{link}(?P<a>{planets}){case}\s*{level[1]}"
                            rf"(?:{link}(?P<d>{planets}){case}\s*{level[2]})?)?"),
        "dignity": re.compile("|".join(f"(?P<{k}>{b}(?:{v}))" for k, v in _DIGNITY[lang].items()), re.I),
        "anysign": re.compile(b + "(?:" + "|".join(
            rf"(?P<n{i}>{i18n.sign(i, lang)})" for i in range(12)) + ")" + e),
    }  # fmt: skip


def _which(found: re.Match, prefix: str) -> int:
    return next(int(k[1:]) for k, v in found.groupdict().items() if v and k[0] == prefix and k[1:].isdigit())


_MONTH = {lang: {i18n.name("months", m, lang): m for m in range(1, 13)} for lang in ("mr", "hi", "en")}


def dates_in(plain: str, lang: str) -> list[tuple[date, date, int, int]]:
    """(first day, last day, where it starts, where it ends) of every date with a year: a day, or a whole month."""
    names, out = "|".join(_MONTH[lang]), []
    for m in re.finditer(rf"(?:(?<!\d)(\d{{1,2}})(?:st|nd|rd|th)? )?({names}),? (\d{{4}})|"
                         rf"(?<!\d)(\d{{1,2}})-(\d{{2}})-(\d{{4}})(?!\d)", plain):
        try:
            if m[2]:
                y, mo = int(m[3]), _MONTH[lang][m[2]]
                first = date(y, mo, int(m[1]) if m[1] else 1)
                last = first if m[1] else date(y + mo // 12, mo % 12 + 1, 1) - timedelta(days=1)
            else:
                first = last = date(int(m[6]), int(m[5]), int(m[4]))
        except ValueError:
            continue
        out.append((first, last, m.start(), m.end()))
    return out


def clauses(text: str, ends: str = r"(?<=[.।!?;])\s+") -> list[str]:
    """Sentences and their parts; what stands in brackets is a statement of its own."""
    out, inner = [], re.compile(r"\(([^()]*)\)")
    while found := inner.search(text):
        out.append(found[1])
        text = text[: found.start()] + " " + text[found.end():]
    parts = [p.strip() for p in re.split(ends, text) if p.strip()]
    return [*parts, *(x for p in out for x in re.split(ends, p) if x.strip())]


class FactReader:
    def __init__(self, chart: Chart, transits: Transits | None, lang: str, as_of: date | None = None) -> None:
        self.chart, self.transits, self.lang = chart, transits, lang
        self.as_of = as_of or (transits.as_of if transits else None)
        self.re = _patterns(lang)
        self.sign_of_house, self.house_of, self.sav = reference_houses(chart)
        self.base = self.sign_of_house(1)
        self._names = alternatives(planet_words(lang))

    # -- what the chart holds ------------------------------------------------------------------------------------
    @cached_property
    def yogas(self) -> set[str]:
        return {y.id for y in rated_yogas(self.chart) if y.status == "present"}

    @cached_property
    def named_yogas(self) -> set[str]:
        """Yogas a sentence may name: those formed, and two that the career library reads more widely than the yoga
        engine - Gajakesari from the lagna as well as the Moon, Adhi from part of the benefics."""
        found, signs = set(self.yogas), {p: self.chart.planets[p].sign for p in PLANETS}
        points = (self.chart.lagna.sign, self.chart.moon_sign)
        if any((signs["jupiter"] - s) % 3 == 0 for s in points):
            found.add("gajakesari")
        if any((signs[p] - s) % 12 in (5, 6, 7) for p in ("mercury", "jupiter", "venus") for s in points):
            found.add("adhi")
        return found

    @cached_property
    def yoga_names(self) -> dict[str, re.Pattern]:
        out = {}
        for yid, names in i18n.glossary()["yogas"].items():
            words = re.escape(names[self.lang]).replace(r"\ ", r"[\s-]?").replace(r"\-", r"[\s-]?")
            out[yid] = re.compile(rf"(?<!{_W}){words}", re.I)
        return out

    def sky(self, planet: str, now: bool) -> set[int]:
        """The signs a planet is in today, or passes within the time the transits look at."""
        if not self.transits:
            return set(range(12))
        today = {p.sign for p in self.transits.planets if p.id == planet}
        if now:
            return today
        if planet == "moon":
            return set(range(12))
        return today | {s.sign for s in self.transits.stays if s.planet == planet} | {
            e.sign for e in self.transits.events if e.planet == planet}  # fmt: skip

    def _spans(self, lords: list[str]):
        level = [(p,) for p in self.chart.timeline if p.lord == lords[0]]
        for lord in lords[1:]:
            level = [(*path, c) for path in level for c in path[-1].children if c.lord == lord]
        return [(path[-1].start, path[-1].end) for path in level]

    # -- reading -------------------------------------------------------------------------------------------------
    def problems(self, text: str, sky: bool = False, places: bool = True) -> list[str]:
        """`sky`: the text stands in a section about transits; `places`: whether it speaks of the birth chart at all
        (a year chart or a KP table does not)."""
        out = promises.problems(text)
        plain = text.translate(_DIGITS)
        subject, self._chart_before = None, None  # "it" and "तो" mean the planet, and the chart, of the sentence before
        for sentence in clauses(plain, r"(?<=[.।!?])\s+"):  # a period and its dates may stand around a semicolon
            out += self._periods(sentence)
        for clause in clauses(plain):
            if places:
                found, subject = self._places(clause, sky, subject)
                out += found + self._points(clause, sky) + self._bindus(clause) + self._yogas(clause)
        return list(dict.fromkeys(out))

    def _has(self, table: dict, text: str) -> bool:
        return re.search(table[self.lang], text, re.I) is not None

    def _subjects(self, clause: str) -> list[tuple[int, int, str]]:
        """Planets that something may be said of: not "Moon sign", "Jupiter's", nor the lord of a named period."""
        level = "|".join(_LEVEL[self.lang])
        stop = {"en": rf"^(?:'s|’s|\s+(?:signs?|day|nakshatra|chart|return|{level}|dasha|bindus|transit|period)\b)",
                "mr": rf"^\s*(?:राश|रास|नक्षत्र|कुंडली|दोष|{level}|दशा|गोचर)",
                "hi": rf"^\s*(?:राशि|नक्षत्र|कुंडली|दोष|{level}|दशा|गोचर|(?:का|की|के|से|"
                      rf"को)(?!{_W}))"}[self.lang]  # fmt: skip
        out = []
        for m in self.re["planet"].finditer(clause):
            if not re.match(stop, clause[m.end():], re.I):
                out.append((m.start(), m.end(), planet_words(self.lang)[m["p"]]))
        return out

    def _said_of(self, clause: str, at: int, subjects, carried: str | None) -> list[str]:
        """The planets a place or dignity at `at` belongs to: the nearest before it, with those it is joined to."""
        before = [s for s in subjects if s[1] <= at]
        if not before:
            lead = {"en": r"^\W*(?:.{0,40}\b)?(?<!against )it\b", "mr": r"^\W*(?:.{0,30}\s)?(?:तो|ती|"
                                                           r"ते)\s", "hi": r"^\W*(?:.{0,40}\s)?(?:वह|यह)\s"}[self.lang]
            return [carried] if carried and re.match(lead, clause[:at] + " ", re.I) else []
        start, end, planet = before[-1]
        gap = clause[end:at]
        # what stands between belongs to another thing: a house's ruler, an aspect, a second chart fact
        cut = {"en": r"\b(?:ruler|lord|looks|aspects?|who|which|while|whose|house|from|with|and the)\b|:.*:",
               "mr": r"स्वामी|दृष्टी|पाह|ज्या|जो|भावाचा|कडे|"
                     r"सोबत", "hi": r"स्वामी|दृष्टि|देख|जो|जिस|के साथ"}[self.lang]  # fmt: skip
        if len(gap) > 90 or re.search(cut, gap, re.I):
            return []
        out = [planet]
        for s in reversed(before[:-1]):
            if not re.fullmatch(r"\s*(?:,|and|&|आणि|व|और|,\s*(?:and|आणि|और))\s*", clause[s[1]:start]):
                break
            out.append(s[2])
            start = s[0]
        return out

    def _places(self, clause: str, sky: bool, carried: str | None) -> tuple[list[str], str | None]:
        subjects = self._subjects(clause)
        subject = subjects[0][2] if len({s[2] for s in subjects}) == 1 else None if subjects else carried
        if re.search(_OTHER, clause, re.I):
            return [], subject
        varga = next((v for v, words in _VARGA.items() if re.search(words, clause, re.I)), None)
        birth, now = self._has(_BIRTH, clause), self._has(_NOW, clause)
        moving = not varga and (now or sky or self._has(_SKY, clause) or bool(dates_in(clause, self.lang)))
        strict_now = now and not self._has(_SKY, clause)
        if birth and not re.search(_SKY[self.lang], clause, re.I):
            moving = moving and sky
        signs = self.chart.vargas[varga] if varga else {p: self.chart.planets[p].sign for p in PLANETS}
        name, out = (lambda p: i18n.planet(p, self.lang)), []
        origin = self._counted_from(clause)

        said_there = None if varga or subjects else self._chart_before
        self._chart_before = varga or said_there

        def allowed(p: str) -> set[int]:
            there = {self.chart.vargas[said_there][p]} if said_there else set()
            return {signs[p]} | there | (self.sky(p, strict_now) if moving else set())

        for m in self.re["sign"].finditer(clause):
            s = _which(m, "s")
            for p in self._said_of(clause, m.start(), subjects, carried):
                if s not in allowed(p):
                    out.append(f"{name(p)} is not in {i18n.sign(s, self.lang)}")
        counted = [s for s in subjects if s[2] != origin or len(subjects) == 1]
        for m in self.re["house"].finditer(clause):
            h = _which(m, "h")
            for p in self._said_of(clause, m.start(), counted, carried):
                if varga:
                    bases = {self.chart.vargas[varga]["lagna"]}
                elif origin:
                    bases = {self.chart.planets[origin].sign}
                else:
                    bases = {self.base} | ({self.chart.moon_sign} if moving else set())
                if h not in {(s - b) % 12 + 1 for s in allowed(p) for b in bases}:
                    out.append(f"{name(p)} is not in house {h}")
        for m in self.re["dignity"].finditer(clause):
            kind = next(k for k in ("exalted", "debilitated", "own", "moolatrikona") if m[k])
            rest = clause[m.end():]
            if _NOT_DIGNITY.match(rest) or self._has(_NO, clause) or self._has(_IF, clause):
                continue
            before = re.match({"en": rf"\s+({self._names})\b", "mr": rf"\s+({self._names})(?!{_W})",
                               "hi": rf"\s+({self._names})(?!{_W})"}[self.lang], rest)  # "an exalted Sun"
            told = [planet_words(self.lang)[before[1]]] if before else None
            told = told or self._said_of(clause, m.start(), subjects, carried)
            for p in told:
                if not any(self._dignity(p, s, kind, natal=not varga and s == signs[p]) for s in allowed(p)):
                    out.append(f"{name(p)} is not {kind}")
        if not varga:
            out += self._ownership(clause)
        return out, subject

    def _counted_from(self, clause: str) -> str | None:
        """The planet a house is counted from, "from the Moon"; None for the lagna."""
        planets = self._names
        pattern = {"en": rf"\bfrom (?:the |your )?({planets})\b", "mr": rf"({planets})(?:ा)?पासून",
                   "hi": rf"({planets}) से (?!(?:जुड़|संबंध))"}[self.lang]  # fmt: skip
        found = re.search(pattern, clause, re.I)
        return planet_words(self.lang).get(found[1]) if found else None

    def _dignity(self, planet: str, sign: int, kind: str, natal: bool) -> bool:
        real = {dignity(planet, sign)} | ({self.chart.planets[planet].dignity} if natal else set())
        if kind == "own":
            return SIGN_LORDS[sign] == planet or bool(real & {"own", "moolatrikona"})
        if kind == "moolatrikona" and not natal:
            return SIGN_LORDS[sign] == planet or "exalted" in real
        return kind in real

    def _ownership(self, clause: str) -> list[str]:
        """"Mars, ruler of your house 5"."""
        planets = self._names
        n = {"en": r"(?:the |your )?(?:house (\d+)|(\d+)(?:st|nd|rd|"
                   r"th) house)", "mr": r"(\d+)(?:व्या|ल्या|ऱ्या|थ्या) (?:भावाचा|स्थानाचा) स्वामी",
             "hi": r"(\d+)(?:वें|ले|रे|थे|ठे) (?:भाव|स्थान) का स्वामी"}[self.lang]  # fmt: skip
        pattern = {
            "en": rf"({planets})(?:,| is| stands| rules)?(?: the| as the)?(?: ruler of| lord of| rules)? {n}",
            "mr": rf"({planets})(?: हा| ही)? {n}", "hi": rf"({planets}) {n}",
        }[self.lang]
        if self.lang == "en":
            pattern = rf"({planets})(?:, (?:the )?(?:ruler|lord) of| is the (?:ruler|lord) of| rules) {n}"
        out = []
        for m in re.finditer(pattern, clause):
            p, h = planet_words(self.lang)[m[1]], int(next(g for g in m.groups()[1:] if g))
            if 1 <= h <= 12 and p not in ("rahu", "ketu") and SIGN_LORDS[self.sign_of_house(h)] != p:
                out.append(f"{i18n.planet(p, self.lang)} does not rule house {h}")
        return out

    # -- lagna, Moon sign, birth star -----------------------------------------------------------------------------
    def _points(self, clause: str, sky: bool) -> list[str]:
        out = []
        if re.search(_OTHER, clause, re.I):
            return out
        varga = next((v for v, words in _VARGA.items() if re.search(words, clause, re.I)), None)
        lagna = {
            "en": r"\b(?:lagna|ascendant|rising sign)\b(?:, the sign [^,]+,)?(?: sign)?(?:\s+(?:is|in|falls in|"
                  r"of|was|:))+\s*(?:the )?(?:sign )?{s}|"
                  r"{s}\s+(?:lagna|ascendant|rising)\b",
            "mr": r"(?:लग्न|लग्नरास|लग्नराशी)(?:, म्हणजे [^,]+,)?\s*(?:हे |ही |:)?\s*{s}\s*(?:आहे|रास|राशी|"
                  r"राशीत|राशीचे)|{s}\s+लग्न(?:ाची|ाचे|ाचा|ाच्या)?(?!{w})",
            "hi": r"लग्न(?:, यानी [^,]+,)?\s*(?:राशि\s*)?(?::)?\s*{s}\s*(?:है|राशि|में)|{s}\s+लग्न(?!{w})",
        }[self.lang]
        moon = {
            "en": r"\b(?:Moon|birth|natal|janma) (?:sign|rashi|rasi)(?: sign)?(?:\s+(?:is|:))?\s*(?:the )?{s}|"
                  r"{s} (?:Moon|birth) sign|\byour (?:sign|rashi) is {s}",
            "mr": r"(?:चंद्रराशी|चंद्र राशी|चंद्ररास|चंद्र रास|जन्मराशी|जन्मरास|जन्म रास|तुमची रास|"
                  r"तुमची राशी)\s*(?::|ही)?\s*{s}|{s} (?:ही )?(?:चंद्रराशी|चंद्र राशी|चंद्ररास|चंद्र रास|"
                  r"जन्मराशी|जन्मरास)",
            "hi": r"(?:चंद्र राशि|चंद्रराशि|जन्म राशि|जन्मराशि|आपकी राशि)\s*:?\s*{s}|{s} (?:चंद्र राशि|"
                  r"चंद्रराशि|जन्म राशि|जन्मराशि)",
        }[self.lang]
        signs = "|".join(i18n.sign(i, self.lang) for i in range(12))
        slot = rf"(?<!{_W})(?:{signs})(?!{_W})"
        index = {i18n.sign(i, self.lang): i for i in range(12)}
        for m in re.finditer(lagna.replace("{s}", slot).replace("{w}", _W), clause):
            said = index[re.search(slot, m[0])[0]]
            if varga:
                if said != self.chart.vargas[varga]["lagna"]:
                    out.append(f"the lagna of {varga} is not {i18n.sign(said, self.lang)}")
            elif self.chart.time_dependent or said != self.chart.lagna.sign:
                out.append(f"the lagna is not {i18n.sign(said, self.lang)}")
        if not varga:
            for m in re.finditer(moon.replace("{s}", slot).replace("{w}", _W), clause):
                said = index[re.search(slot, m[0])[0]]
                if said != self.chart.moon_sign:
                    out.append(f"the Moon sign is not {i18n.sign(said, self.lang)}")
        return out + self._stars(clause, sky)

    def _stars(self, clause: str, sky: bool) -> list[str]:
        if not (context := re.search(_NAK[self.lang], clause, re.I)):
            return []
        chart, out = self.chart, []
        rising = re.search(r"lagna|rising|ascendant|लग्न", clause, re.I)
        birth = re.search(r"birth (?:star|nakshatra)|nakshatra (?:is|:)|जन्म ?नक्षत्र|नक्षत्र:", clause, re.I)
        moon = chart.planets["moon"]
        about_moon = birth or "moon" in {x[2] for x in self._subjects(clause)}
        if rising and re.search(r"moon|birth star|चंद्र|रास|राशि", clause, re.I):
            points = [chart.lagna, moon]
        else:
            points = [chart.lagna] if rising else [moon] if about_moon else [
                moon, chart.lagna, *chart.planets.values()]  # fmt: skip
        named = [i for i in range(27) if re.search(rf"(?<!{_W}){i18n.nakshatra(i, self.lang)}(?!{_W})", clause)]
        if sky or self._has(_SKY, clause):
            return []
        for i in named:
            at = re.search(rf"(?<!{_W}){i18n.nakshatra(i, self.lang)}", clause).start()
            if abs(at - context.start()) > 40:
                continue
            if i not in {p.nakshatra for p in points}:
                out.append(f"no birth star {i18n.nakshatra(i, self.lang)} in this chart")
            elif len(points) == 1 and str(points[0].pada) not in (said := self._quarter(clause)) and said:
                out.append(f"the quarter of the birth star is not {said}")
        return out

    def _quarter(self, clause: str) -> str:
        found = re.search(r"(?:pada|quarter|चरण)\s*(\d)(?!\d)|(\d)\s*(?:st|nd|rd|th|ल्या|ऱ्या|थ्या|रे|ले|थे)?\s*"
                          r"(?:pada|quarter|चरण)", clause)  # fmt: skip
        return (found[1] or found[2]) if found else ""

    # -- periods -------------------------------------------------------------------------------------------------
    def _periods(self, clause: str) -> list[str]:
        out, words = [], planet_words(self.lang)
        chains = []
        for m in self.re["chain"].finditer(clause):
            lords = [words[m[g]] for g in "mad" if m[g]]
            if not self._spans(lords):
                out.append(f"no such dasha: {'-'.join(lords)}")
            else:
                chains.append((m.start(), m.end(), lords))
        if self.as_of and chains and not self._has(_NO, clause):
            running = [p.lord for p in self.chart.running_dasha(self.as_of)]
            for start, end, lords in chains if len(chains) == 1 else ():
                near = f"{clause[max(0, start - 30):start]}|{clause[end:end + 25]}"
                if self._has(_NOW, near) and not dates_in(clause, self.lang) and lords != running[: len(lords)]:
                    out.append(f"not the running dasha: {'-'.join(lords)}")
        out += self._dated(clause, chains)
        return out

    def _dated(self, clause: str, chains) -> list[str]:
        """One period with its own dates: the dates lie in it."""
        if len(chains) != 1:
            return []
        start, end, lords = chains[0]
        slack = timedelta(days=31)
        found = [d for d in dates_in(clause, self.lang) if min(abs(d[2] - end), abs(start - d[3])) < 60]
        if not found:
            return []
        low, high = min(d[0] for d in found), max(d[1] for d in found)
        # a window with its Pratyantar names the one in which it begins
        if any(a - slack <= low and (high if len(lords) < 3 else low) <= b + slack for a, b in self._spans(lords)):
            return []
        return [f"not the dates of {'-'.join(lords)}: {clause[found[0][2]:found[-1][3]]}"]

    # -- bindus --------------------------------------------------------------------------------------------------
    def _bindus(self, clause: str) -> list[str]:
        out, word = [], _BINDU[self.lang]
        planets = {s[2] for s in self._subjects(clause)}
        counts = [m for m in re.finditer(rf"(?<![\d.])(\d{{1,3}})\s+(?:SAV |Sarvashtakavarga |Ashtakavarga |"
                                         rf"सर्वाष्टकवर्ग |अष्टकवर्ग )?{word}(?!{_W})", clause, re.I)
                  if not _LIMIT.search(clause[: m.start()]) and not _LIMIT_AFTER.match(clause[m.end():])]  # fmt: skip
        house = {self._house_number(m) for m in self._houses_named(clause)}
        for m in counts:
            n = int(m[1])
            if n > 8 and len(house) == 1 and len(counts) == 1:
                if n != self.sav(next(iter(house))):
                    out.append(f"house {next(iter(house))} does not have {n} bindus")
            elif n > 8 and n not in self.chart.sav_by_sign:
                out.append(f"no house has {n} bindus")
            elif n <= 8 and len(planets) == 1 and (row := self.chart.bav.get(next(iter(planets)))) and n not in row:
                out.append(f"{next(iter(planets))} has no sign with {n} bindus")
        return out

    def _houses_named(self, clause: str):
        words = alternatives(_ORDINAL[self.lang].split())
        names = alternatives(i18n.house(n, self.lang) for n in range(1, 13))
        if self.lang == "en":
            pattern = rf"\bhouse (\d+)(?!\d)|\b(\d+)(?:st|nd|rd|th) house|\b({words}) house|({names})"
        elif self.lang == "mr":
            pattern = (rf"(?:भाव|स्थान) (\d+)|(\d+)\s?(?:व्या|ल्या|ऱ्या|थ्या)? (?:भाव|स्थान)|({words})या (?:भाव|"
                       rf"स्थान)|({names})")
        else:
            pattern = rf"भाव (\d+)|(\d+)\s?(?:वें|वे|ले|रे|थे|ठे)? भाव|({words}) भाव|({names})"
        return re.finditer(pattern, clause)

    def _house_number(self, m: re.Match) -> int:
        if m[1] or m[2]:
            return min(12, max(1, int(m[1] or m[2])))
        if m[3]:
            return _ORDINAL[self.lang].split().index(m[3]) + 1
        return next(n for n in range(1, 13) if i18n.house(n, self.lang) == m[4])

    # -- yogas and doshas ----------------------------------------------------------------------------------------
    def _yogas(self, clause: str) -> list[str]:
        if not self._has(_YOGA_YES, clause) or self._has(_NO, clause) or self._has(_IF, clause):
            return []
        out, said = [], set()
        for yid, pattern in self.yoga_names.items():
            if pattern.search(clause):
                said.add(yid)
        # "Neecha-bhanga Raja yoga" also holds the words "Raja yoga"
        if said & {"neecha_bhanga", "vipareeta_raja"}:
            said.discard("raja_kendra_trikona")
        out += [f"yoga not in the chart: {i18n.name('yogas', y, self.lang)}" for y in sorted(said - self.named_yogas)]
        if m := re.search(rf"(?<!{_W})(?:{_UNKNOWN_YOGA[self.lang]})(?!{_W})", clause, re.I):  # noqa: SIM102
            if re.search(r"yoga|dosha|योग|दोष", m[0], re.I):
                out.append(f"yoga not in the library: {m[0]}")
        if self._has(_MANGAL, clause) and mangal_dosha(self.chart).status in ("not_present", "present_cancelled"):
            out.append("Mangal dosha is not in the chart")
        if self._has(_KALA, clause) and kalsarpa(self.chart).status == "not_present":
            out.append("Kalsarpa is not in the chart")
        if self._has(_SADE, clause) and self._has(_NOW, clause) and self.transits:
            kinds = {e.kind for e in self.transits.saturn_episodes if any(s.current for s in e.stays)}
            if "sade_sati" not in kinds:
                out.append("Sade Sati is not running")
        return out
