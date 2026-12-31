"""Case endings and ordinals of the rules-mode texts: the one helper (backend/i18n/inflect.py), every phrase file, and
whole rendered reports of fictional people, read by the mechanical scan in backend/tests/grammar.py."""

import re
from datetime import date, time
from functools import cache
from pathlib import Path

import pytest
import yaml

from backend.app import service
from backend.app.complete import builder as complete
from backend.app.detailed import builder as detailed
from backend.app.detailed.contract import dump
from backend.app.part1 import build_part1
from backend.app.schemas import ProfileData
from backend.i18n.inflect import fill, fill_known, oblique_hi, ordinal, ordinals
from backend.narrator.composer import RulesNarrator
from backend.tests.grammar import problems
from engine import compute_chart

ROOT = Path(__file__).resolve().parents[2]
LANGS = ("mr", "hi", "en")
AS_OF = date(2026, 12, 31)

# ---- the helper


@pytest.mark.parametrize(
    ("direct", "oblique"),
    [
        ("मन और भावनाएँ", "मन और भावनाओं"),
        ("आदतें", "आदतों"),
        ("काम पूरे करना", "काम पूरे करने"),
        ("साझा पैसा", "साझा पैसे"),
        ("पुरानी बातें", "पुरानी बातों"),
        ("चुना हुआ रास्ता", "चुने हुए रास्ते"),
        ("ज़िम्मेदारियाँ, दोस्त और योजनाएँ", "ज़िम्मेदारियों, दोस्त और योजनाओं"),
        ("सातवाँ भाव", "सातवें भाव"),
        ("योजना", "योजना"),  # a feminine noun, not an infinitive
        ("ज्ञान और संतोष", "ज्ञान और संतोष"),
    ],
)
def test_hindi_phrases_take_the_oblique_form_before_a_postposition(direct, oblique):
    assert oblique_hi(direct) == oblique
    assert fill("{x} पर ध्यान दें।", "hi", x=direct) == f"{oblique} पर ध्यान दें।"
    assert fill("{x}: ध्यान दें।", "hi", x=direct) == f"{direct}: ध्यान दें।"


def test_marathi_case_suffixes_join_the_stem():
    assert fill("{planet} ची स्थिती", "mr", planet="चंद्र") == "चंद्राची स्थिती"
    assert fill("{planet}चा स्वामी", "mr", planet="बुध") == "बुधाचा स्वामी"
    assert fill("{planet} बलवान आहे", "mr", planet="शुक्र") == "शुक्र बलवान आहे"


def test_the_name_of_a_person_is_never_inflected():
    assert fill("{name} की कुंडली", "hi", name="मीना") == "मीना की कुंडली"


def test_a_missing_value_is_an_error_except_for_ui_strings():
    with pytest.raises(KeyError):
        fill("{a} {b}", "mr", a="१")
    assert fill_known("{a} {b}", "mr", a="१") == "१ {b}"


@pytest.mark.parametrize(
    ("text", "lang", "words"),
    [
        ("१व्या भावाचा स्वामी", "mr", "पहिल्या भावाचा स्वामी"),
        ("२व्या चरणात", "mr", "दुसऱ्या चरणात"),
        ("६, ८ किंवा १२ व्या स्थानी", "mr", "सहाव्या, आठव्या किंवा बाराव्या स्थानी"),
        ("६वें भाव में", "hi", "छठे भाव में"),
        ("६, ८ या १२वें भाव में", "hi", "छठे, आठवें या बारहवें भाव में"),
        ("२३व्या वर्षी", "mr", "२३व्या वर्षी"),
        ("३१-१२-२०२६ रोजी", "mr", "३१-१२-२०२६ रोजी"),
        ("house 6", "en", "house 6"),
    ],
)
def test_ordinals_are_words(text, lang, words):
    assert ordinals(text, lang) == words


def test_all_twelve_ordinals_exist():
    for lang in ("mr", "hi"):
        assert len({ordinal(n, lang) for n in range(1, 13)}) == 12


# ---- the scan itself


@pytest.mark.parametrize(
    ("text", "lang"),
    [
        ("मन और भावनाएँ का फल", "hi"),
        ("आदतें पर ध्यान दें", "hi"),
        ("काम पूरे करना पर ध्यान दें", "hi"),
        ("साझा पैसा के मामलों में", "hi"),
        ("६ठे भाव का स्वामी", "hi"),
        ("सातवाँ भाव पर असर है", "hi"),
        ("चंद्र ची स्थिती", "mr"),
        ("सवय सुरू करणे बाबत बोला", "mr"),
        ("१ल्या भावाचा स्वामी", "mr"),
        ("चंद्राच्या हे क्षेत्र स्थिर होते", "mr"),
        ("ही चांगली चांगली वेळ आहे", "mr"),
        ("ही वेळ  आहे", "mr"),
        ("ही वेळ आहे..", "mr"),
        ("ही रास career साठी आहे", "mr"),
        ("Moving on taking a personal initiative", "en"),
        ("This is a easy step", "en"),
        ("Keep the the promise", "en"),
    ],
)
def test_the_scan_finds_the_faults_of_the_audit(text, lang):
    assert problems(text, lang)


@pytest.mark.parametrize(
    ("text", "lang"),
    [
        ("मन और भावनाओं का फल छठे भाव में मिलता है।", "hi"),
        ("योजना के लिए धीरे धीरे आगे बढ़ें और दाएँ से बाएँ देखें।", "hi"),
        ("चंद्राची स्थिती पहिल्या भावात आहे.", "mr"),
        ("हळू हळू पुढे जा; ३१-१२-२०२६ पर्यंत वेळ आहे.", "mr"),
        ("An hour a day is a useful habit.", "en"),
    ],
)
def test_the_scan_accepts_correct_sentences(text, lang):
    assert problems(text, lang) == []


# ---- every phrase file

# texts of other kinds: words of banned topics and people's own words for the filters, legal pages, fixtures
NOT_REPORT_TEXT = ("moderation", "keywords", "subjects", "legal", "fixtures", "banned", "purity")
# keys that hold regular expressions for reading a question or a sentence; the texts beside them are scanned
PATTERNS = {"content/audience.yaml": ("tags",),
            "content/questions/sensitive.yaml": ("person", "person_dev", "asks_something", "outcome", "child_sex", "death",
                                                    "pregnancy", "illness")}  # fmt: skip
SLOT = re.compile(r"\{\w+\}")


def strings(node, lang=None):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from strings(value, key if key in LANGS else lang)
    elif isinstance(node, list) and lang is None and len(node) == 3 and all(isinstance(x, str) for x in node):
        yield from zip(LANGS, node, strict=True)  # a UI string: [mr, hi, en]
    elif isinstance(node, list):
        for value in node:
            yield from strings(value, lang)
    elif isinstance(node, str) and lang:
        yield lang, node


def test_no_phrase_file_holds_a_detached_ending_or_a_direct_form():
    found = []
    for path in sorted([*ROOT.glob("content/**/*.yaml"), *ROOT.glob("backend/**/*.yaml")]):
        name = str(path.relative_to(ROOT))
        if any(word in name for word in NOT_REPORT_TEXT):
            continue
        of_file = next((x for x in LANGS if re.search(rf"[/_]{x}[/._]", name)), None)
        loaded = yaml.load(path.read_text(encoding="utf-8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        for key in PATTERNS.get(name, ()):
            loaded.pop(key)
        for lang, text in strings(loaded, of_file):
            # a placeholder stands for any word; Latin words are checked in the finished reports
            seen = SLOT.sub("X" if lang == "en" else "क्ष", text)
            found += [f"{name} [{lang}] {p}" for p in problems(seen, lang)
                      if not p.startswith(("Latin", "doubled", "Devanagari"))]  # fmt: skip
    assert found == []


@pytest.mark.parametrize("lang", LANGS)
def test_every_question_phrase_fits_every_matter(lang):
    texts = yaml.safe_load((ROOT / "backend/narrator/qa_phrases.yaml").read_text(encoding="utf-8"))
    matters = {text for of, text in strings(texts["matter"]) if of == lang}
    templates = {text for of, text in strings(texts) if of == lang and "{matter}" in text}
    assert len(matters) > 5 and len(templates) > 5
    for template in templates:
        for matter in matters:
            text = SLOT.sub("X" if lang == "en" else "क्ष", fill_known(template, lang, matter=matter))
            assert problems(text, lang) == [], text


# ---- whole reports of fictional people

PEOPLE = {
    "student": dict(gender="male", birth=(date(2004, 8, 19), time(3, 42), 19.99, 73.79, "exact"),
                    karma=dict(activity="student", goals=["goal_education"], hours_per_day=6),
                    complete=dict(marital_status="single")),
    "retired": dict(gender="female", birth=(date(1948, 2, 11), time(17, 25), 21.15, 79.09, "exact"),
                    karma=dict(activity="retired", goals=["goal_fitness"]),
                    complete=dict(marital_status="widowed", children_count=3)),
    "trader": dict(gender="male", birth=(date(1986, 11, 5), time(11, 10), 18.52, 73.86, "exact"),
                   karma=dict(activity="job_private", goals=["goal_finance"], experience_years=15, hours_per_day=10),
                   complete=dict(marital_status="married", children_count=1, trading="active", trading_years=6)),
    "abroad": dict(gender=None, birth=(date(1994, 1, 14), time(12, 0), 26.85, 80.95, "unknown"),
                   karma=dict(activity="business", goals=["goal_business"], experience_years=6),
                   complete=dict(marital_status="separated", abroad="living")),
}  # fmt: skip


def unfitted(ctx):
    """The complete patrika without the page count, which only shortens lists."""
    return complete.build(ctx, fit=False)


NAMES = {"mr": "चाचणी नमुना", "hi": "जाँच नमूना", "en": "Sample Person"}
QUESTIONS = {
    "mr": ["माझे लग्न कधी होईल?", "परदेशात स्थायिक होऊ का?"],
    "hi": ["मेरी शादी कब होगी?", "क्या मैं विदेश में बसूँगा?"],
    "en": ["When will I get married?", "Will I settle abroad?"],
}
# names of data sources and time standards stay in Latin letters
LATIN_NAMES = ("NASA", "JPL", "DE440s", "DE440", "UTC")
NOT_TEXT = {"type", "id", "svg", "rule_id", "rule_ids", "polarity", "status", "tone", "marked", "level", "lang", "kind",
            "key", "chart", "charts", "factor", "factors"}  # fmt: skip


@cache
def chart_of(who: str):
    return compute_chart(service.birth_input(profile(who, "en").birth))


def profile(who: str, lang: str) -> ProfileData:
    person = PEOPLE[who]
    day, clock, lat, lon, accuracy = person["birth"]
    return ProfileData(
        name=NAMES[lang], gender=person["gender"], karma=person["karma"],
        birth={"birth_date": day, "birth_time": clock, "time_accuracy": accuracy, "latitude": lat, "longitude": lon},
        complete={**person["complete"], "questions": QUESTIONS[lang]},
    )  # fmt: skip


def texts_of(node, key=""):
    if isinstance(node, dict):
        for k, value in node.items():
            if k not in NOT_TEXT:
                yield from texts_of(value, k)
    elif isinstance(node, list | tuple):
        for value in node:
            yield from texts_of(value, key)
    elif isinstance(node, str) and not re.fullmatch(r"[\w.:/-]*", node, re.ASCII):  # keys and codes are not text
        yield node


def faults(document, lang: str) -> list[str]:
    seen = dict.fromkeys(texts_of(document))
    assert len(seen) > 100
    return [f"{p} <- {t[:90]}" for t in seen for p in problems(t, lang, LATIN_NAMES)]


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("who", PEOPLE)
def test_the_standard_report_reads_correctly(who, lang):
    person = profile(who, lang)
    chart, transits, report = service.compute(person.birth, AS_OF)
    told = service.person_of(person)
    sections = RulesNarrator().narrate(chart, report, told, lang).model_dump()["sections"]
    part1 = build_part1(chart, transits, report, lang, vastu=True, person=told)
    assert faults([part1, sections], lang) == []


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize(("who", "build"), [("student", detailed.build), ("retired", detailed.build),
                                            ("trader", unfitted), ("abroad", unfitted)])  # fmt: skip
def test_the_paid_reports_read_correctly(who, build, lang):
    person = profile(who, lang)
    settings = {"complete": person.complete, "gender": person.gender, "track": person.karma.track_input()}
    ctx = detailed.Ctx(chart=chart_of(who), birth=person.birth, name=person.name, lang=lang, as_of=AS_OF,
                       settings=settings)  # fmt: skip
    assert faults(dump(build(ctx)), lang) == []
