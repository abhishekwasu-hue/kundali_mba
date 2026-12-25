"""Birth date, time and place read from the text layer of a PDF, by their labels in Marathi, Hindi and English.
What is found only fills the form: the person checks and confirms it. Nothing leaves the server."""

import re
import unicodedata
from datetime import date

from backend import i18n

LABELS = {
    "birth_date": ["जन्म तारीख", "जन्मतारीख", "जन्म दिनांक", "जन्मदिनांक", "जन्म तिथि", "जन्मतिथि", "जन्म दिनाँक",
                   "date of birth", "birth date", "birthdate", "d.o.b", "dob"],
    "birth_time": ["जन्म वेळ", "जन्मवेळ", "जन्म वेळी", "जन्म समय", "जन्मसमय", "time of birth", "birth time",
                   "birthtime", "t.o.b", "tob"],
    "place_name": ["जन्म ठिकाण", "जन्मठिकाण", "जन्म स्थळ", "जन्मस्थळ", "जन्म स्थान", "जन्मस्थान", "जन्म गाव",
                   "place of birth", "birth place", "birthplace", "p.o.b", "pob"],
}  # fmt: skip
_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
# words that put a clock time in the second half of the day
_PM = ("दुपारी", "संध्याकाळी", "सायंकाळी", "दोपहर", "शाम", "सायं")
_NIGHT = ("रात्री", "रात्रौ", "रात")
_AM = ("सकाळी", "पहाटे", "सुबह", "प्रातः")


def _skeleton(text: str) -> tuple[str, list[int]]:
    """Letters and digits only, lower case, without vowel signs and spaces: text read out of a PDF loses or moves
    them. The second value gives the place of each kept character in the original."""
    kept, where = [], []
    for index, char in enumerate(text):
        if unicodedata.category(char)[0] in "LN":
            kept.append(char.lower())
            where.append(index)
    return "".join(kept), where


def _after(line: str, field: str) -> str | None:
    """What follows the field's label on this line."""
    bare, where = _skeleton(line)
    for label in sorted(LABELS[field], key=len, reverse=True):
        wanted = _skeleton(label)[0]
        at = bare.find(wanted)
        if at < 0:
            continue
        start, end = where[at], where[at + len(wanted) - 1] + 1
        # an English label must be a word of its own ("dob" is not the start of "Doberman")
        if wanted.isascii() and (line[max(start - 1, 0) : start].isalpha() or line[end : end + 1].isalpha()):
            continue
        rest = line[end:]
        # the label's own trailing vowel signs, then separators
        return re.sub(r"^[^\s:：=\-–|]*(?=[\s:：=\-–|])|^[\s:：=\-–|.]+", "", rest).lstrip(" :：=-–|.\t")
    return None


def _month(word: str) -> int | None:
    bare = _skeleton(word)[0]
    if not bare:
        return None
    for lang in ("mr", "hi", "en"):
        for number in range(1, 13):
            full = _skeleton(i18n.name("months", number, lang))[0]
            if bare == full or (lang == "en" and len(bare) == 3 and full.startswith(bare)):
                return number
    return None


def parse_date(text: str) -> str | None:
    text = text.translate(_DIGITS)
    found = None
    if m := re.search(r"(?<!\d)(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?!\d)", text):
        found = int(m[1]), int(m[2]), int(m[3])
    elif m := re.search(r"(?<!\d)(\d{1,2})\s*[-/.]\s*(\d{1,2})\s*[-/.]\s*(\d{4})(?!\d)", text):
        found = int(m[3]), int(m[2]), int(m[1])  # day first, as written in India
    elif m := re.search(r"(?<!\d)(\d{1,2})(?:st|nd|rd|th)?[\s,-]+([^\d,]{3,20}?)[\s,.-]+(\d{4})(?!\d)", text):
        if month := _month(m[2]):
            found = int(m[3]), month, int(m[1])
    elif m := re.search(r"([A-Za-z]{3,9})[\s.]+(\d{1,2})(?:st|nd|rd|th)?[\s,]+(\d{4})(?!\d)", text):
        month = _month(m[1])
        if month:
            found = int(m[3]), month, int(m[2])
    if not found:
        return None
    try:
        value = date(*found)
    except ValueError:
        return None
    return value.isoformat() if date(1850, 1, 1) <= value <= date.today() else None


def parse_time(text: str) -> str | None:
    text = text.translate(_DIGITS)
    m = re.search(r"(?<![\d./-])(\d{1,2})\s*(?:[:.]|वाजून|बजकर)\s*(\d{2})(?![\d./-])", text)
    if not m:
        return None
    hour, minute = int(m[1]), int(m[2])
    if hour > 23 or minute > 59:
        return None
    around = text.lower()
    # whole words only: without vowel signs "रात" is also inside "भारतीय"
    said = {_skeleton(w)[0] for w in re.split(r"[\s\d,;:()\[\]|/.–-]+", around)}

    def says(words) -> bool:
        return any(_skeleton(w)[0] in said for w in words)

    half = re.search(r"(?<![a-z])([ap])\.?\s?m(?![a-z])", around)
    if hour <= 12:
        if half:
            hour = hour % 12 + (12 if half[1] == "p" else 0)
        elif says(_PM):
            hour = hour % 12 + 12
        elif says(_NIGHT):  # "रात्री १२:३०" is after midnight, "रात्री ९" is before it
            hour = 0 if hour == 12 else hour + 12 if hour >= 6 else hour
        elif says(_AM):
            hour = hour % 12
    return f"{hour:02d}:{minute:02d}"


def parse_place(text: str) -> str | None:
    value = re.split(r"\s{2,}|\t|\||;", text.strip())[0]
    # control characters and lone surrogates of a damaged text layer cannot be sent back
    value = "".join(c for c in value if unicodedata.category(c) not in ("Cc", "Cs")).strip(" :-–.,")
    for field in LABELS:  # the next label on the same line is not part of the place
        for label in LABELS[field]:
            at = value.lower().find(label)
            if at > 0:
                value = value[:at].strip(" :-–.,")
    value = value[:60].strip()
    return value if len(value) >= 2 and any(c.isalpha() for c in value) else None


PARSERS = {"birth_date": parse_date, "birth_time": parse_time, "place_name": parse_place}


def prefill(texts: list[str]) -> dict[str, str]:
    """The first readable value of each field, from the first reading of the text layer that gives one."""
    out: dict[str, str] = {}
    for text in texts:
        lines = [x for x in text.splitlines() if x.strip()]
        for index, line in enumerate(lines):
            for field, parse in PARSERS.items():
                if field in out or (rest := _after(line, field)) is None:
                    continue
                # a table often puts the value on the next line
                if not rest.strip() and index + 1 < len(lines):
                    rest = lines[index + 1]
                if value := parse(rest):
                    out[field] = value
    return out
