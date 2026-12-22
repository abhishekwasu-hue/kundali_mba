import re
from datetime import date

import pytest

from backend.narrator.schema import Analysis, Paragraph, Person, Question, Section
from backend.narrator.template import TemplateNarrator
from backend.narrator.validator import Facts, contains, validate
from backend.tests.conftest import make_case

PERSON = Person(
    first_name="Asha", activity="job_government", hours_per_day=11, days_per_week=6,
    questions=[Question(category="career", text="Will I grow at work?"), Question(category="money", text="Savings?")],
)  # fmt: skip


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_template_analysis_passes_the_validator(cases, lang):
    for chart, transits, report in cases:
        analysis = TemplateNarrator().narrate(chart, report, PERSON, lang)
        assert [s.id for s in analysis.sections][-3:] == ["plan_12m", "coming_years", "closing"]
        assert validate(analysis, lang, chart, transits, report, PERSON) == {}
        assert len(next(s for s in analysis.sections if s.id == "plan_12m").paragraphs) == 12


@pytest.mark.parametrize(
    ("lang", "text", "expected"),
    [
        ("en", "This is a bad period for you.", "banned phrase"),
        ("en", "You will 100% succeed.", "banned phrase"),
        ("en", "Expect news in March 1888.", "date not in data"),
        ("en", "The year 2199 matters.", "year not in data"),
        ("en", "Look at the 14th house.", "no such house"),
        ("en", "नमस्कार", "Devanagari"),
        ("mr", "आपका वेळ चांगला आहे.", "wrong-language word"),
        ("hi", "आपका समय चांगला आहे।", "wrong-language word"),
        ("mr", "तुम्हाला 5 संधी आहेत.", "Devanagari digits"),
    ],
)
def test_validator_rejects(cases, lang, text, expected):
    chart, transits, report = cases[0]
    bad = Analysis(sections=[Section(id="career", title="T", paragraphs=[Paragraph(text=text)])])
    problems = validate(bad, lang, chart, transits, report, PERSON, expected=["career"])
    assert any(expected in p for p in problems["career"]), problems


def test_validator_contradiction_refs_missing_and_signs(cases):
    chart, transits, report = cases[1]
    phase = next(p for p in report.phases if p.tone == "prepare")
    span = f"{phase.start:%B %Y} to {phase.end:%B %Y}"
    missing_sign = next(
        n for i, n in enumerate(["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio",
                                 "Sagittarius", "Capricorn", "Aquarius", "Pisces"])
        if i not in {chart.lagna.sign, *(p.sign for p in chart.planets.values()), *(p.sign for p in transits.planets)}
    )  # fmt: skip
    bad = Analysis(sections=[Section(id="career", title="T", paragraphs=[
        Paragraph(text=f"{span} is favourable.", basis_refs=["nope"]),
        Paragraph(text=f"Your {missing_sign} sign and the Sun-Sun dasha."),
    ])])  # fmt: skip
    problems = validate(bad, "en", chart, transits, report, PERSON, expected=["career", "money"])
    assert problems["money"] == ["section is missing"]
    joined = " ".join(problems["career"])
    for part in ("contradicts", "unknown finding id", "sign not in data"):
        assert part in joined


def test_whole_word_matching():
    assert contains("धोका आहे", "धोका") and not contains("धोकादायक", "धोका")
    assert contains("A Danger here", "danger") and not contains("endanger", "danger")


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_no_repeated_sentence_and_no_period_within_one_month(cases, lang):
    for chart, _, report in cases:
        for section in TemplateNarrator().narrate(chart, report, PERSON, lang).sections:
            texts = [p.text for p in section.paragraphs if "(" in p.text]
            assert len(texts) == len(set(texts)), section.id
            for p in section.paragraphs:
                for start, end in re.findall(r"(\S+ [0-9०-९]{4}) - (\S+ [0-9०-९]{4})", p.text):
                    assert start.strip(":") != end.strip(".।,"), p.text


def test_dates_from_the_second_dasha_cycle_are_accepted():
    chart, transits, report = make_case(("1912-06-04", "08:30", 19.076, 72.8777, "exact"))
    facts = Facts(chart, transits, report, PERSON)
    current = chart.running_dasha(date(2030, 1, 1))[1]
    assert (current.end.month, current.end.year) in facts.month_years
    assert 2199 not in facts.years
