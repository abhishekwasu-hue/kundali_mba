"""Independent review ASTRO-2 and RPT-04: a report without a birth time. Rohan is a made-up person."""

from datetime import date

import pytest

from backend import i18n
from backend.app.part1 import build_part1
from backend.app.pdf import render_html
from backend.findings import build
from backend.narrator.composer import RulesNarrator, phrases
from backend.narrator.schema import Person, Question
from engine import BirthInput, compute_chart
from engine.transits import compute_transits

TODAY = date(2026, 12, 24)


@pytest.fixture(scope="module")
def unknown():
    birth = BirthInput(birth_date="1990-08-15", latitude=18.5204, longitude=73.8567, time_accuracy="unknown")
    chart = compute_chart(birth)
    transits = compute_transits(chart, TODAY)
    return chart, transits, build(chart, transits)


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_astro2_dasha_dates_carry_an_uncertainty_note(unknown, lang):
    chart, transits, report = unknown
    assert {"pada", "dasha"} <= set(chart.time_sensitive)
    person = Person(first_name="Rohan", questions=[Question(text="career", category="career", topic="career")])
    sections = RulesNarrator().narrate(chart, report, person, lang).sections
    note = phrases()["text"]["unknown_dates"][lang]
    dated = [s for s in sections if s.id in ("plan_12m", "coming_years", "question_1")]
    assert len(dated) == 3 and all(s.paragraphs[0].text.startswith(note) for s in dated)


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
