"""Regression tests for the independent review of the report text (docs/review/INDEPENDENT_REVIEW.md)."""

import re
from collections import Counter
from datetime import date
from functools import cache

import pytest

from backend import i18n
from backend.app.part1 import build_part1
from backend.app.schemas import BirthData
from backend.app.service import compute
from backend.narrator import questions as topics
from backend.narrator.composer import SENTENCE_END, RulesNarrator, _Composer, connectives, phrases
from backend.narrator.schema import Person, Question
from backend.narrator.validator import validate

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
    assert topics.intent(text, lang)[0] == kind
    topic = topics.classify(text, lang)
    for who in BIRTHS:
        _, analysis = narrate(who, lang, (text, topic))
        answer = section(analysis, "question_1")[1]
        heads = [v.split("{")[0] or v.split("}")[1] for k, v in connectives(lang)["answer"].items() if kind in k]
        assert any(h[:12] in answer for h in heads), (who, answer)


def test_rpt01_says_plainly_when_no_period_stands_out():
    chart, _, report = computed("meera")
    composer = _Composer(chart, report, Person(first_name="Meera"), "en")
    for kind in ("when", "year", "months"):
        answer = composer.direct_answer(kind, 12, "marriage", "marriage", [])
        assert "no " in answer and "stand" in answer and "{" not in answer


def test_rpt02_a_later_question_keeps_its_dasha_and_period_lines():
    asked = ("When should I change my job?", "career")
    _, analysis = narrate("arjun", "en", asked, asked)
    first, second = sentences(analysis, "question_1"), sentences(analysis, "question_2")
    facts = [s for s in first if "dasha, which runs" in s or s.startswith("For work and career")]
    assert facts and all(s in second for s in facts)


@pytest.mark.parametrize("lang", LANGS)
def test_rpt03_a_question_holds_only_sentences_on_its_subject(lang):
    for who in BIRTHS:
        for topic in ("education", "career", "health"):
            person, analysis = narrate(who, lang, ("?", topic))
            reason_words = connectives(lang)["reason"]["steps"]
            chart_sentences = [s for s in sentences(analysis, "question_1") if s.rstrip(".।").endswith(")")]
            for sentence in chart_sentences:
                if f"({reason_words})" in sentence:
                    continue
                body = sentence[: sentence.rindex(" (")]
                combined = [c.split("(")[0][:20] for v in connectives(lang)["combine"].values() for c in v]
                if not any(body.startswith(c) for c in combined):
                    assert topics.on_subject(body, topic, lang), (who, topic, sentence)


@pytest.mark.parametrize("lang", LANGS)
def test_rpt05_one_tone_for_a_period(lang):
    for who in BIRTHS:
        chart, _, report = computed(who)
        composer = _Composer(chart, report, Person(first_name="Asha"), lang)
        plan_end = report.months[-1].end
        assert all(p.start >= plan_end for p in composer.later_phases())
        for houses in ((10, 6), (4, 5), (7,)):
            windows = composer.agreed(composer.windows(houses))
            for month in report.months:
                told = {t.tone for t in windows if t.start < month.end and t.end > month.start}
                assert month.tone == "support" or "support" not in told
                assert month.tone == "prepare" or "prepare" not in {
                    t.tone for t in windows if t.start <= month.start and t.end >= month.end
                }


def test_rpt06_house_lines_follow_the_legend():
    for who in BIRTHS:
        chart, transits, report = computed(who)
        for lang in LANGS:
            for row in build_part1(chart, transits, report, lang)["house_scores"]:
                band = "strength" if row["sav"] >= 30 else "middle" if row["sav"] >= 25 else "attention"
                assert row["line"] == phrases()["house"][band][lang]


def test_rpt07_each_yoga_is_listed_once():
    for who in BIRTHS:
        chart, transits, report = computed(who)
        rows = build_part1(chart, transits, report, "en")["yogas"]
        lines = [(r["id"], r["line"]) for r in rows]
        assert len(lines) == len(set(lines))
        for row in rows:
            planets = {p for y in chart.yogas if y.status == "present" and y.id == row["id"] for p in y.planets}
            assert set(row["planets"]) <= planets and row["planets"]


@pytest.mark.parametrize("lang", LANGS)
def test_rpt09_no_advice_is_given_in_more_than_two_months(lang):
    for who in BIRTHS:
        chart, transits, report = computed(who)
        person, analysis = narrate(who, lang)
        advice = Counter()
        for month, text in zip(report.months, section(analysis, "plan_12m"), strict=True):
            head = f"{i18n.month_year(month.start, lang)}: {phrases()['tone'][month.tone][lang]}"
            assert text.startswith(head)
            rest = re.sub(r"^[;.।]\s*", "", text[len(head) :])
            advice.update(SENTENCE_END.split(rest))
        assert max(advice.values()) <= 2, advice.most_common(3)
        assert "plan_12m" not in validate(analysis, lang, chart, transits, report, person)


def test_ui11_the_current_dasha_shows_its_true_start():
    chart, transits, report = computed("rohan")
    current = next(r for r in build_part1(chart, transits, report, "en")["dashas"] if r["current"])
    assert current["start"] == str(chart.running_dasha(AS_OF)[1].start) and current["start"] < str(AS_OF)
