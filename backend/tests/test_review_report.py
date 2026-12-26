"""Regression tests for the independent review of the report text (docs/review/INDEPENDENT_REVIEW.md)."""

import re
from collections import Counter
from datetime import date
from functools import cache
from types import SimpleNamespace

import pytest

from backend import i18n
from backend.app.part1 import build_part1
from backend.app.schemas import BirthData
from backend.app.service import compute
from backend.narrator import audit, qa
from backend.narrator import questions as topics
from backend.narrator.composer import SENTENCE_END, RulesNarrator, _Composer
from backend.narrator.schema import Person, Question
from backend.narrator.validator import validate
from backend.narrator.wording import variants
from engine.partb.yogas import rated_yogas

AS_OF = date(2026, 12, 24)
BIRTHS = {
    "rohan": ("1990-08-15", "10:30", 18.5204, 73.8567),
    "meera": ("1995-01-26", "05:45", 21.1458, 79.0882),
    "arjun": ("1978-11-02", "22:15", 19.9975, 73.7898),
}
LANGS = ("en", "mr", "hi")


@cache
def computed(who: str):
    day, at, latitude, longitude = BIRTHS[who]
    return compute(BirthData(birth_date=day, birth_time=at, latitude=latitude, longitude=longitude), AS_OF)


def narrate(who: str, lang: str, *asked: tuple[str, str]):
    chart, _, report = computed(who)
    person = Person(first_name="Asha", questions=[Question(category="other", text=t, topic=k) for t, k in asked])
    return person, RulesNarrator().narrate(chart, report, person, lang)


def section(analysis, sid: str) -> list[str]:
    return [p.text for p in next(s for s in analysis.sections if s.id == sid).paragraphs]


def sentences(analysis, sid: str) -> list[str]:
    return [s for text in section(analysis, sid) for s in SENTENCE_END.split(text)]


@pytest.mark.parametrize(
    ("lang", "text", "kind"),
    [
        ("en", "When should I start a business?", "when"),
        ("en", "Which months are best for big decisions?", "months"),
        ("en", "Is the coming year good for expanding my business?", "year"),
        ("mr", "मी स्वतःचा व्यवसाय कधी सुरू करावा?", "when"),
        ("hi", "मेरी पढ़ाई के लिए अगला साल कैसा रहेगा?", "year"),
        ("hi", "शादी के लिए अच्छा समय कब है?", "when"),
    ],
)
def test_rpt01_a_question_about_time_gets_a_computed_answer_first(lang, text, kind):
    """The direct answer comes first (QUESTION_MAP 0.1), then dates computed from this chart."""
    assert topics.intent(text, lang)[0] == kind
    topic = topics.classify(text, lang)
    for who in BIRTHS:
        _, analysis = narrate(who, lang, (text, topic))
        said = sentences(analysis, "question_1")
        answers = {"verdict", "verdict_any", "fields", "open"}
        assert {b for b, *_ in audit.matched(said[0], lang)} & answers, (who, said[0])
        times = [n for x in said for b, n, *_ in audit.matched(x, lang) if b == "time"]
        assert any(audit.window_statement(x, lang) for x in said) or {"none", "none_review"} & set(times), (who, said)
        if kind in ("year", "months") and "good" in times:
            assert {"asked_yes", "asked_no"} & set(times), (who, said)


def test_rpt01_says_plainly_when_no_period_stands_out(monkeypatch):
    chart, _, report = computed("meera")
    person = Person(first_name="Meera", questions=[Question(category="marriage", text="When?", topic="marriage")])
    monkeypatch.setattr(_Composer, "type_windows", lambda self, kind: ([], [], None))
    said = " ".join(p.text for p in _Composer(chart, report, person, "en").section("question_1").paragraphs)
    assert qa.phrases()["time"]["none"]["en"].format(matter=qa.phrases()["matter"]["marriage"]["en"]) in said


def test_rpt02_a_later_question_keeps_its_dasha_and_period_lines():
    asked = ("When should I change my job?", "career")
    _, analysis = narrate("arjun", "en", asked, asked)
    windows = [
        [w for x in sentences(analysis, sid) if audit.window_statement(x, "en") for w in audit.spans_in(x, "en")]
        for sid in ("question_1", "question_2")
    ]
    assert windows[0] and [w.text for w in windows[0]] == [w.text for w in windows[1]]


@pytest.mark.parametrize("lang", LANGS)
def test_rpt03_a_question_holds_only_sentences_on_its_subject(lang):
    for who in BIRTHS:
        chart = computed(who)[0]
        for topic in ("education", "career", "health"):
            _, analysis = narrate(who, lang, ("?", topic))
            dumped = [x.model_dump() for x in analysis.sections]
            doc = SimpleNamespace(lang=lang, chart=chart, asked={}, sections=dumped)
            wrong = [i for i in audit.check_a8(doc) if i.code in ("untagged_sentence", "other_subject_sentence")]
            assert not wrong, (who, topic, wrong)


@pytest.mark.parametrize("lang", LANGS)
def test_rpt05_one_tone_for_a_period(lang):
    for who in BIRTHS:
        chart, _, report = computed(who)
        composer = _Composer(chart, report, Person(first_name="Asha"), lang)
        plan_end = report.months[-1].end
        assert all(p.end > plan_end for p in report.phases)
        for subject in ("career", "home", "marriage"):
            windows = composer.windows(subject)
            for month in report.months:
                first = month.changes[0].start if month.changes else month.end
                for start, end, tone in [(month.start, first, month.tone),
                                         *((c.start, c.end, c.tone) for c in month.changes)]:  # fmt: skip
                    assert {t.tone for t in windows if t.start < end and t.end > start} <= {tone}


def test_rpt06_house_lines_follow_the_legend():
    for who in BIRTHS:
        chart, transits, report = computed(who)
        for lang in LANGS:
            for row in build_part1(chart, transits, report, lang)["house_scores"]:
                band = "strength" if row["sav"] >= 30 else "middle" if row["sav"] >= 25 else "attention"
                # one of the band's phrasings, then the reason in brackets
                said = [x.split("{theme}")[0] for x in variants()[f"house_{band}"][lang]]
                ends = [x.split("{theme}")[-1].rstrip(".।") for x in variants()[f"house_{band}"][lang]]
                assert any(row["line"].startswith(a) and b in row["line"] for a, b in zip(said, ends, strict=True))


def test_rpt07_each_yoga_is_listed_once():
    for who in BIRTHS:
        chart, transits, report = computed(who)
        rows = build_part1(chart, transits, report, "en")["yogas"]
        lines = [(r["id"], r["line"]) for r in rows]
        assert len(lines) == len(set(lines))
        # change order 10, B6: the rows also carry the yogas only Part B computes
        found = [*chart.yogas, *rated_yogas(chart)]
        for row in rows:
            planets = {p for y in found if y.status == "present" and y.id == row["id"] for p in y.planets}
            assert set(row["planets"]) <= planets and row["planets"]


@pytest.mark.parametrize("lang", LANGS)
def test_rpt09_no_advice_is_given_in_more_than_two_months(lang):
    for who in BIRTHS:
        chart, transits, report = computed(who)
        person, analysis = narrate(who, lang)
        advice = Counter()
        for month, text in zip(report.months, section(analysis, "plan_12m"), strict=True):
            label = f"{i18n.month_year(month.start, lang)}: "
            assert text.startswith(label) and i18n.dasha_label(month.dasha, lang) in text
            rest = re.sub(r"\s*\([^()]*(?:\([^()]*\))?[^()]*\)", "", text.removeprefix(label))
            advice.update(s for s in SENTENCE_END.split(rest) if s)  # a month may carry tone and period only
        assert max(advice.values()) <= 2, advice.most_common(3)
        assert "plan_12m" not in validate(analysis, lang, chart, transits, report, person)


def test_ui11_the_current_dasha_shows_its_true_start():
    chart, transits, report = computed("rohan")
    current = next(r for r in build_part1(chart, transits, report, "en")["dashas"] if r["current"])
    assert current["start"] == str(chart.running_dasha(AS_OF)[1].start) and current["start"] < str(AS_OF)
