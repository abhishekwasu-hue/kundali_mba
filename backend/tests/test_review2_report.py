"""Independent review 2, area "report". Rohan and Maria are made-up people."""

from datetime import date

import pytest

from backend import i18n
from backend.app.part1 import build_part1
from backend.app.pdf import TEMPLATES, render_html
from backend.app.vastu import report as vastu_report
from backend.findings import build
from backend.findings.builder import antardasha_tone
from backend.narrator.composer import RulesNarrator, _Composer
from backend.narrator.free_texts import alerts, texts
from backend.narrator.horoscope import ONE_DAY, HoroscopeFacts, compose
from backend.narrator.questions import on_subject
from backend.narrator.schema import Person, Question
from backend.narrator.transit_section import phrases as transit_phrases
from engine import BirthInput, compute_chart
from engine.transits import compute_transits

TODAY = date(2026, 12, 25)
BIRTH = {"birth_date": "1990-08-15", "latitude": 18.5204, "longitude": 73.8567}
QUESTION = Question(text="How can I increase my savings?", category="money", topic="money")


def reading(accuracy: str):
    chart = compute_chart(BirthInput(**BIRTH, birth_time="10:30", time_accuracy=accuracy))
    transits = compute_transits(chart, TODAY)
    return chart, transits, build(chart, transits)


def composer(chart, report) -> _Composer:
    person = Person(first_name="Rohan", questions=[QUESTION])
    narrator = RulesNarrator()
    narrator.narrate(chart, report, person, "en")
    return _Composer(chart, report, person, "en")


def test_report2_2_answers_and_coming_years_use_one_rule_without_a_birth_time():
    chart, _, report = reading("unknown")
    c = composer(chart, report)
    years = c.year_tones()
    for houses in ((2, 11), (10,), (7,), (6,)):
        for w in c.windows(houses):
            if w.tone == "support":
                assert not any(y.tone == "prepare" and y.start <= w.start < y.end for y in years), (houses, w)


def test_report2_2_one_antardasha_has_one_tone_with_a_birth_time():
    chart, _, report = reading("exact")
    c = composer(chart, report)
    windows = c.saturn_windows()
    tones = {
        a.end: antardasha_tone(chart, m, a, TODAY, windows) for m in chart.timeline for a in m.children if a.end > TODAY
    }
    for houses in ((2, 11), (10,), (7,)):
        assert all(w.tone == tones[w.end] for w in c.windows(houses))
    for name in ("career", "money"):
        overall = next(f for f in report.findings if f.id == f"{name}_overall")
        assert all(t.tone == tones[t.end] for t in overall.timing)
    for phase in c.later_phases():
        assert phase.tone in {tones[e] for e in tones}


def test_report2_3_the_weekly_horoscope_does_not_speak_of_today():
    _, transits, _ = reading("exact")
    for moon in range(12):
        for lang in ("mr", "hi", "en"):
            facts = HoroscopeFacts(period="week", date=TODAY, moon_sign=moon, transits=transits.planets,
                                   dasha="jupiter", pratyantar="venus")  # fmt: skip
            document, _ = compose(facts, lang, set())
            items = [i for s in document["sections"] for i in s["items"]]
            assert items and not [i for i in items if ONE_DAY.search(i)]
    assert ONE_DAY.search("आज शांत राहा") and not ONE_DAY.search("आजी आणि आजार")


def test_report2_4_the_verb_gain_is_not_a_money_word():
    assert not on_subject("Your relationship can gain depth through shared responsibility.", "money", "en")


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_report2_5_the_plan_names_the_pratyantar(lang):
    chart, _, report = reading("exact")
    sections = RulesNarrator().narrate(chart, report, Person(first_name="Rohan"), lang).sections
    text = " ".join(p.text for s in sections if s.id == "plan_12m" for p in s.paragraphs)
    assert {"mr": "प्रत्यंतर", "hi": "प्रत्यंतर", "en": "pratyantar"}[lang] in text


def test_report2_6_and_17_header_name_and_lagna_point():
    chart, transits, report = reading("exact")
    part1 = build_part1(chart, transits, report, "en")
    birth = {**BIRTH, "birth_time": "10:30:00", "time_accuracy": "exact", "place_name": "Pune"}
    html = render_html({"name": "Maria D'Souza & Rao", "part1": part1, "birth": birth, "sections": []}, "en")
    assert '@top-right { content: "Maria D\'Souza & Rao";' in html
    assert "(ascendant) (" not in html


@pytest.mark.parametrize(("lang", "word"), [("mr", "होईल"), ("hi", "होगा"), ("en", "turns")])
def test_report2_10_alerts_are_sentences_about_what_is_coming(lang, word):
    event = {"kind": "retrograde", "date": "2027-02-01", "planet": "jupiter"}
    line = alerts([event], lang)["sections"][0]["items"][0]
    assert word in line and " - " not in line
    assert all("{date}: " not in v for v in texts(lang)["alerts"].values() if isinstance(v, str)) or lang == "en"


def test_report2_13_no_empty_sections_in_a_vastu_report_without_a_plan():
    template = vastu_report._template().environment.loader.get_source(vastu_report._template().environment,
                                                                        "vastu.html")[0]  # fmt: skip
    assert "{% if results %}" in template and "{% if citations %}" in template
    assert i18n.t("vastuRptChecks", "en")


def test_report2_7_and_11_hindi_aspect_sentence_and_matching_page_break():
    template = transit_phrases()["focus"]["aspects"]["hi"]
    assert "{themes} पर" not in template and "इन विषयों पर" in template
    css = (TEMPLATES / "matching.html").read_text(encoding="utf-8")
    assert "section { break-inside: avoid; }" in css


def test_v2_s2_a_break_between_two_passes_is_not_called_only_ahead():
    person = Person(first_name="Rohan")
    for as_of, ahead, broken in ((date(2026, 12, 25), True, False), (date(2027, 11, 15), False, True)):
        chart = compute_chart(BirthInput(**BIRTH, birth_time="10:30", time_accuracy="exact"))
        report = build(chart, compute_transits(chart, as_of))
        narrator = RulesNarrator()
        narrator.narrate(chart, report, person, "en")
        text = " ".join(p.text for p in _Composer(chart, report, person, "en").saturn())
        assert ("lies ahead" in text) is ahead, text
        assert ("now in a break" in text) is broken, text
