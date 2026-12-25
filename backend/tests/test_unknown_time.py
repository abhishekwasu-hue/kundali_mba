"""Independent review ASTRO-2 and RPT-04: a report without a birth time. Rohan is a made-up person."""

import re
from datetime import date

import pytest

from backend import i18n
from backend.app.part1 import build_part1
from backend.app.pdf import render_html
from backend.findings import build
from backend.findings.scoring import house_score, planet_strength
from backend.narrator import qa
from backend.narrator.composer import RulesNarrator, phrases
from backend.narrator.schema import Analysis, Person, Question
from backend.narrator.validator import validate
from engine import BirthInput, compute_chart
from engine.transits import compute_transits

TODAY = date(2026, 12, 24)


@pytest.fixture(scope="module")
def unknown():
    birth = BirthInput(birth_date="1990-08-15", latitude=18.5204, longitude=73.8567, time_accuracy="unknown")
    chart = compute_chart(birth)
    transits = compute_transits(chart, TODAY)
    return chart, transits, build(chart, transits)


def says_it_has_no_dasha(dated, note, lang) -> bool:
    """Said in full once, at the first dated section; every other one says it on its basis line."""
    provisional = qa.phrases()["basis"]["provisional"][lang]
    first, *rest = dated
    return first.paragraphs[0].text.startswith(note) and all(provisional in s.paragraphs[-1].text for s in rest)


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_astro2_dasha_dates_carry_an_uncertainty_note(unknown, lang):
    chart, transits, report = unknown
    assert {"pada", "dasha"} <= set(chart.time_sensitive)
    person = Person(first_name="Rohan", questions=[Question(text="career", category="career", topic="career")])
    sections = RulesNarrator().narrate(chart, report, person, lang).sections
    note = phrases()["text"]["unknown_dates"][lang]
    dated = [s for s in sections if s.id in ("plan_12m", "coming_years", "question_1")]
    assert len(dated) == 3 and says_it_has_no_dasha(dated, note, lang)


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_rpt04_no_lagna_is_presented_without_a_birth_time(unknown, lang):
    chart, transits, report = unknown
    part1 = build_part1(chart, transits, report, lang)
    assert part1["header"]["lagna_sign"] is None and list(part1["charts"]) == ["moon"]
    birth = {"birth_date": "1990-08-15", "birth_time": "12:00:00", "time_accuracy": "unknown", "place_name": "Pune"}
    html = render_html({"name": "Rohan", "part1": part1, "birth": birth, "sections": []}, lang)
    body = html.split("<body>")[1]
    for key in ("lagnaChart", "d9Chart", "d10Chart"):
        assert i18n.t(key, lang) not in body
    assert i18n.t("yourLagna", lang).split("{")[0] not in body
    assert body.index(i18n.t("moonChart", lang)) < body.index(i18n.t("planetTable", lang))
    # once at the head of the report, once above the dasha table
    assert body.count(i18n.t("timeUnknownNote", lang)) == 2


DASHA_WORDS = {"mr": r"दशा|दशे|महादशा|अंतर्दशा", "hi": r"दशा|महादशा|अंतर्दशा", "en": r"\b(?:dasha|antardasha|mahadasha)\b"}


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_n1_n2_no_dasha_is_stated_without_a_birth_time(unknown, lang):
    chart, transits, report = unknown
    assert report.phases == [] and all(m.dasha == [] for m in report.months)
    assert not any(f.timing for f in report.findings if not f.id.startswith("saturn_"))
    assert not any(r.code == "dasha" for s in report.transit.scores for r in s.reasons)
    part1 = build_part1(chart, transits, report, lang)
    assert part1["header"]["dasha"] == [] and part1["dashas"] == [] and part1["pratyantar"] == []
    questions = [
        Question(text=text, category="career", topic="career")
        for text in {
            "mr": ("नोकरी कधी बदलेल?", "कोणत्या महिन्यात अर्ज करू?", "येत्या दोन वर्षांत करिअर कसे?"),
            "hi": ("नौकरी कब बदलेगी?", "किस महीने आवेदन करूँ?", "आने वाले दो साल करियर कैसा रहेगा?"),
            "en": ("When will I change my job?", "Which months suit applying?", "Will 2027 be good for my career?"),
        }[lang]
    ]
    person = Person(first_name="Rohan", questions=questions)
    sections = RulesNarrator().narrate(chart, report, person, lang).sections
    assert not list(validate(Analysis(sections=sections), lang, chart, transits, report, person))
    note = phrases()["text"]["unknown_dates"][lang]
    by_id = {s.id: s for s in sections}
    dated = ("plan_12m", "coming_years", "planets_now", "question_1", "question_2", "question_3")
    assert says_it_has_no_dasha([s for s in sections if s.id in dated], note, lang)
    text = " ".join(p.text for s in sections for p in s.paragraphs).replace(note, "")
    assert not re.search(DASHA_WORDS[lang], text, re.I)
    months = [p for p in by_id["plan_12m"].paragraphs if p.kind != "basis"]
    assert len(months) == 12 and by_id["coming_years"].paragraphs
    birth = {"birth_date": "1990-08-15", "birth_time": "12:00:00", "time_accuracy": "unknown", "place_name": "Pune"}
    html = render_html({"name": "Rohan", "part1": part1, "birth": birth, "sections": []}, lang)
    assert i18n.t("currentDasha", lang) not in html and i18n.t("pratyantarList", lang) not in html
    assert i18n.t("timeUnknownNote", lang) in html


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_ast2_3_no_strength_verdict_without_a_birth_time(unknown, lang):
    chart, transits, report = unknown
    part1 = build_part1(chart, transits, report, lang)
    assert part1["shadbala"] == [] and all(p["strong"] is None for p in part1["planets"])
    birth = {"birth_date": "1990-08-15", "birth_time": "12:00:00", "time_accuracy": "unknown", "place_name": "Pune"}
    html = render_html({"name": "Rohan", "part1": part1, "birth": birth, "sections": []}, lang)
    assert i18n.t("strengthNeedsTime", lang) in html
    assert i18n.t("toNurture", lang) not in html.split("<body>")[1].replace(i18n.t("strengthNeedsTime", lang), "")


def test_ast2_3_house_points_and_strengths_ignore_the_assumed_hour(unknown):
    chart, _, report = unknown
    hidden = chart.model_copy(update={
        "shadbala": {p: s.model_copy(update={"ratio": 0.1}) for p, s in chart.shadbala.items()},
    })  # fmt: skip
    assert [house_score(hidden, n) for n in range(1, 13)] == report.house_scores
    assert planet_strength(hidden, "saturn") == planet_strength(chart, "saturn")
