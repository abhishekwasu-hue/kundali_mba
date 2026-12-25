"""What is taken out of a person's free text before it is sent to the AI provider: names, birth date, time and place,
phone numbers, email addresses, handles and links. Best effort: another person's name written without an
introduction, or a spelling unlike any that is known, can get through, and the privacy texts say so."""

import json
import re
import unicodedata
from dataclasses import dataclass
from datetime import date, time
from functools import cache
from pathlib import Path

NAME = "[[name]]"  # sent instead of the first name, put back into the model's answer here

_GLOSSARY = Path(__file__).resolve().parents[2] / "docs" / "language" / "glossary.json"
_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")  # one character for one: positions stay
# \b does not work for Devanagari: its vowel signs are not "word" characters
_LETTER = r"[\w\u0900-\u0963\u0971-\u097F]"
_EXTRA_MONTHS = {8: ("ऑगस्ट", "अगस्त"), 9: ("सितम्बर", "Sept"), 10: ("ऑक्टोबर", "अक्तूबर"), 11: ("नवम्बर",),
                 12: ("दिसम्बर",)}  # fmt: skip
_NOT_A_NAME = {
    "mr", "mrs", "ms", "dr", "shri", "smt", "sri", "kumar", "kumari", "श्री", "श्रीमती", "सौ", "डॉ", "कुमार", "कुमारी",
}  # fmt: skip
_NOT_A_PLACE = {"new", "old", "city", "town", "nagar", "road", "north", "south", "east", "west", "navi", "district"}
# one Latin letter for each sound, so that a name or place typed in the other script is still noticed
_SOUNDS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलळवशषसहं",
                   "kkggnccjjnttddnttddnppbbnyrllvssshn", strict=True))  # fmt: skip


def plain(text: str) -> str:
    """Without the nukta and invisible joiners, so that one spelling is enough in the lists."""
    text = unicodedata.normalize("NFD", text).replace("\u093c", "")
    return unicodedata.normalize("NFC", text.replace("\u200c", "").replace("\u200d", "")).translate(_DIGITS)


def sound(word: str) -> str:
    """The consonants of a word, alike for both scripts."""
    if re.search(r"[\u0900-\u097f]", word):
        out = "".join(_SOUNDS.get(c, "") for c in plain(word))
    else:
        out = re.sub(r"(?<=[bcdgjkpst])h", "", word.lower()).translate(str.maketrans("wzfqm", "vjpkn"))
        out = re.sub(r"[^a-z]|[aeiou]", "", out)
    return re.sub(r"(.)\1+", r"\1", out)


@dataclass(frozen=True)
class Private:
    """What is known about the person and must not be sent."""

    name: str = ""
    places: tuple[str, ...] = ()
    birth_date: date | None = None
    birth_time: time | None = None


@cache
def _months() -> dict[int, tuple[str, ...]]:
    table = json.loads(_GLOSSARY.read_text(encoding="utf-8"))["months"]
    out = {}
    for number, names in enumerate(table.values(), 1):
        found = {names[lang] for lang in ("mr", "hi", "en")} | set(_EXTRA_MONTHS.get(number, ()))
        english = names["en"]
        out[number] = tuple(sorted({plain(n) for n in found | {english[:3]}}, key=len, reverse=True))
    return out


def _any(words) -> str:
    return "(?:" + "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)) + ")"


def _dates(birth: date | None) -> list[str]:
    every = _any({n for names in _months().values() for n in names})
    day = r"(?<!\d)\d{1,2}(?:st|nd|rd|th)?(?:[\s,./-]+of)?[\s,./-]*"
    year = r"[\s,.'/-]+(?:19|20)?\d\d(?!\d)"
    out = [
        r"(?<!\d)\d{1,4}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*\d{1,4}(?!\d)",  # 15-08-1990, 1990/8/15
        rf"{day}{every}(?![A-Za-z]){year}",
        rf"(?<![A-Za-z]){every}(?![A-Za-z])\.?\s*\d{{1,2}}(?:st|nd|rd|th)?,?{year}",
        r"(?:\bborn\b|\bbirth\b|\bdob\b|जन्म|पैदा)[^\d.।?!]{0,25}((?:19|20)\d\d)(?!\d)",  # a year of birth
    ]
    if birth:
        own, d = _any(_months()[birth.month]), rf"0?{birth.day}(?:st|nd|rd|th)?"
        out += [
            rf"(?<!\d){d}(?:\s+of)?[\s,./-]*{own}(?![A-Za-z])",
            rf"(?<![A-Za-z]){own}(?![A-Za-z])\.?\s*{d}(?!\d)",
            rf"(?<![A-Za-z]){own}(?![A-Za-z])[\s,.'-]*{birth.year}(?!\d)",
            rf"(?<![\d/.-])0?{birth.day}[/.-]0?{birth.month}(?![\d/])",
            rf"(?<!\d){birth.year}(?!\d)",
        ]
    return out


def _times(born: time | None) -> list[str]:
    half = r"(?:[ap]\.?\s?m\.?(?![A-Za-z]))"
    hour = rf"(?<![\d.])\d{{1,2}}(?:\.\d\d)?\s*(?:{half}|o.?clock|(?:वाज|बज){_LETTER}*)"
    out = [
        rf"(?<!\d)\d{{1,2}}\s*:\s*\d\d(?::\d\d)?(?!\d)(?:\s*{half})?",
        rf"(?<![\d.])\d{{1,2}}\.\d\d\s*{half}",
        hour,
        r"(?:सकाळी|दुपारी|संध्याकाळी|रात्री|पहाटे|सुबह|दोपहर|शाम|रात)\s*(?:के\s*)?\d{1,2}(?:[.:]\d\d)?",
    ]
    if born:
        hours = {born.hour, born.hour % 12 or 12}
        out.append(rf"(?<![\d.])0?(?:{'|'.join(map(str, sorted(hours)))})[\s.:h-]{born.minute:02d}(?!\d)")
    return out


def _words(text: str, skip: set[str], shortest: int) -> list[str]:
    found = re.split(r"[^\w\u0900-\u097f]+|[।॥_]", plain(text))
    return [w for w in found if len(w) >= shortest and w.lower() not in skip]


def _word_pattern(word: str) -> str:
    if re.search(r"[\u0900-\u097f]", word):  # case endings are joined on: रोहनला
        tail = f"{_LETTER}{{0,5}}" if len(word) >= 3 else ""
        return rf"(?<!{_LETTER}){re.escape(word)}{tail}(?!{_LETTER})"
    return rf"(?<![A-Za-z]){re.escape(word)}(?:['’]s)?(?![A-Za-z])"


def _spans(text: str, pattern: str, label: str, spans: list) -> None:
    for found in re.finditer(pattern, text, re.I):
        group = 1 if found.re.groups and found[1] is not None else 0
        spans.append((found.start(group), found.end(group), label))


def redact(text: str, private: Private | None = None) -> str:
    if not text:
        return text
    private = private or Private()
    text = unicodedata.normalize("NFC", text)
    seen = text.translate(_DIGITS)
    spans: list[tuple[int, int, str]] = []
    _spans(seen, r"(?:https?://|www\.)\S+", "[link removed]", spans)
    _spans(seen, r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*", "[email removed]", spans)  # also payment handles
    _spans(seen, r"(?<![\w.])@[\w.]{2,}", "[email removed]", spans)
    for pattern in _dates(private.birth_date):
        _spans(seen, pattern, "[date removed]", spans)
    for pattern in _times(private.birth_time):
        _spans(seen, pattern, "[time removed]", spans)
    for found in re.finditer(r"(?<![\w])(?:\+\s?)?\(?\d[\d().\s/-]{5,}\d", seen):
        years = re.fullmatch(r"(?:19|20)\d\d\s*[-/]\s*(?:19|20)?\d\d", found[0])
        if not years and len(re.sub(r"\D", "", found[0])) >= 7:
            spans.append((found.start(), found.end(), "[number removed]"))

    names = _words(private.name, _NOT_A_NAME, 2)
    towns = [p.split(",")[0].strip() for p in private.places if p and p.strip()]
    places = [w for t in towns for w in _words(t, _NOT_A_PLACE, 3)]
    for label, words in (("[name removed]", names), ("[place removed]", places + [t for t in towns if len(t) >= 3])):
        for word in words:
            _spans(seen, _word_pattern(word), label, spans)
    # the same name or place in the other script
    for label, words in (("[name removed]", names), ("[place removed]", places)):
        devanagari = {bool(re.search(r"[\u0900-\u097f]", w)) for w in words}
        hidden = {(sound(w), bool(re.search(r"[\u0900-\u097f]", w))) for w in words}
        hidden = {(s, script) for s, script in hidden if len(s) >= 3}
        if not devanagari:
            continue
        for found in re.finditer(r"[A-Za-z]+|[\u0900-\u0963\u0971-\u097f\u200c\u200d]+", seen):
            script = bool(re.search(r"[\u0900-\u097f]", found[0]))
            if any(sound(found[0]) == s and script != other for s, other in hidden):
                spans.append((found.start(), found.end(), label))
    word = rf"(?!(?:आहे|है)(?!{_LETTER})){_LETTER}+"
    _spans(seen, rf"(?:\bmy name is|\bi am called|माझे नाव|माझं नाव|मेरा नाम)\s+({word}(?:\s+{word})?)",
           "[name removed]", spans)  # fmt: skip
    _spans(seen, r"\bborn (?:in|at|near)\s+((?-i:[A-Z])[\w-]+)", "[place removed]", spans)

    out, done = [], 0
    for start, end, label in sorted(spans, key=lambda s: (s[0], -s[1])):
        if end <= done:
            continue
        if start >= done:
            out += [text[done:start], label]
        done = end
    return "".join(out) + text[done:]
