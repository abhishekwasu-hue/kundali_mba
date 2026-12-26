import re
from datetime import date

import pytest

from backend import i18n
from backend.narrator import qa
from backend.narrator.audit import matched
from backend.narrator.composer import RulesNarrator
from backend.narrator.schema import Analysis, Paragraph, Person, Question, Section
from backend.narrator.validator import Facts, _check_text, contains, signs_in, validate
from backend.tests.conftest import make_case

PERSON = Person(
    first_name="Asha", activity="job_government", hours_per_day=11, days_per_week=6,
    questions=[Question(category="career", text="Will I grow at work?"), Question(category="money", text="Savings?")],
)  # fmt: skip


DEVANAGARI = str.maketrans("0123456789", "०१२३४५६७८९")


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_rules_analysis_passes_the_validator(cases, lang):
    for chart, transits, report in cases:
        analysis = RulesNarrator().narrate(chart, report, PERSON, lang)
        assert [s.id for s in analysis.sections][-3:] == ["coming_years", "planets_now", "closing"]
        assert validate(analysis, lang, chart, transits, report, PERSON) == {}
        months = [p for s in analysis.sections if s.id == "plan_12m" for p in s.paragraphs if p.kind != "basis"]
        assert len(months) == 12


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
        for section in RulesNarrator().narrate(chart, report, PERSON, lang).sections:
            texts = [p.text for p in section.paragraphs if "(" in p.text]
            assert len(texts) == len(set(texts)), section.id
            for p in (x for x in section.paragraphs if x.kind != "basis"):
                for start, end in re.findall(r"(\S+ [0-9०-९]{4}) - (\S+ [0-9०-९]{4})", p.text):
                    assert start.strip(":") != end.strip(".।,"), p.text


def test_dates_from_the_second_dasha_cycle_are_accepted():
    chart, transits, report = make_case(("1912-06-04", "08:30", 19.076, 72.8777, "exact"))
    facts = Facts(chart, transits, report, PERSON)
    current = chart.running_dasha(date(2030, 1, 1))[1]
    assert (current.end.month, current.end.year) in facts.month_years
    assert 2199 not in facts.years


def test_planets_section_has_short_focus_paragraphs_and_a_table_for_the_rest(cases):
    for chart, _, report in cases:
        for lang in ("mr", "hi", "en"):
            section = next(
                s for s in RulesNarrator().narrate(chart, report, PERSON, lang).sections if s.id == "planets_now"
            )
            focus = report.transit.focus
            assert 2 <= len(focus) <= 3 and "moon" not in focus
            paragraphs = [p for p in section.paragraphs if p.kind != "basis"]
            assert [p.planet for p in paragraphs] == list(focus)
            assert all(20 <= len(p.text.split()) <= 120 for p in paragraphs), [p.text for p in paragraphs]
            tables = {t.id: t for t in section.tables}
            assert set(tables) == {"planets", "key_dates"}
            assert set(tables["planets"].planets) == set(chart.planets) - set(focus)


@pytest.mark.parametrize(
    ("planet", "text", "expected"),
    [
        ("focus", "The Sun moves on 3 March 2027 ahead.", "date not in data"),
        ("focus", "The Sun stands at 29.77 degrees.", "degree not in data"),
        ("focus", "Short.", "at least 20 needed"),
    ],
)
def test_planets_section_is_checked_against_the_transit_data(cases, planet, text, expected):
    chart, transits, report = cases[0]
    assert all(e.date != date(2027, 3, 3) for e in transits.events)
    analysis = RulesNarrator().narrate(chart, report, PERSON, "en")
    section = next(s for s in analysis.sections if s.id == "planets_now")
    for p in section.paragraphs:
        if p.planet == report.transit.focus[0]:
            p.text = text
    problems = validate(analysis, "en", chart, transits, report, PERSON)
    assert any(expected in x for x in problems.get("planets_now", [])), problems


def test_planets_section_needs_every_planet_and_the_dates(cases):
    chart, transits, report = cases[0]
    analysis = RulesNarrator().narrate(chart, report, PERSON, "en")
    section = next(s for s in analysis.sections if s.id == "planets_now")
    table = next(t for t in section.tables if t.id == "planets")
    gone = table.planets[0]
    keep = [i for i, p in enumerate(table.planets) if p != gone]
    table.rows, table.planets = [table.rows[i] for i in keep], [table.planets[i] for i in keep]
    section.tables = [t for t in section.tables if t.id != "key_dates"]
    problems = validate(analysis, "en", chart, transits, report, PERSON)["planets_now"]
    assert f"planet is missing: {gone}" in problems and "the list of key dates is missing" in problems


@pytest.mark.parametrize(
    ("text", "expected"),
    [("It turns on {other} this year.", "is not a date of"), ("It stands at {degree} degrees.", "is not a degree of")],
)
def test_a_focus_planet_may_only_use_its_own_dates_and_degrees(cases, text, expected):
    chart, transits, report = cases[0]
    planet, rival = report.transit.focus[:2]
    mine = Facts(chart, transits, report, PERSON)
    other = next(e.date for e in transits.events if e.planet == rival and e.date not in mine.planet_days[planet])
    degree = next(
        f"{p.degree:.2f}" for p in transits.planets
        if p.id != planet and all(abs(p.degree - d) > 0.05 for d in mine.planet_degrees[planet])
    )  # fmt: skip
    analysis = RulesNarrator().narrate(chart, report, PERSON, "en")
    section = next(s for s in analysis.sections if s.id == "planets_now")
    paragraph = next(p for p in section.paragraphs if p.planet == planet)
    paragraph.text += " " + text.format(other=f"{other.day} {other:%B %Y}", degree=degree)
    problems = validate(analysis, "en", chart, transits, report, PERSON)["planets_now"]
    assert any(expected in x for x in problems), problems


@pytest.mark.parametrize("written", ["March 17, 2027", "17th March 2027", "2027-03-17"])
def test_a_date_is_checked_however_it_is_written(cases, written):
    chart, transits, report = cases[0]
    facts = Facts(chart, transits, report, PERSON)
    assert date(2027, 3, 17) not in facts.days
    assert "date not in data: 17 March 2027" in _check_text(f"Act on {written}.", "en", facts)


def test_cancer_the_sign_may_be_entered(cases):
    facts = Facts(*cases[0], PERSON)
    assert not _check_text("Jupiter moves into Cancer.", "en", facts)
    assert _check_text("This may cause Cancer.", "en", facts)


@pytest.mark.parametrize(
    ("lang", "template"),
    [("en", "Act on {d} June."), ("en", "Act on June {d}."), ("mr", "{d} जूनला काम करा."), ("hi", "{d} जून को काम करें।"),
     ("mr", "{d} ते {d} जून या दिवसांत काम करा.")],
)  # fmt: skip
def test_a_date_without_a_year_must_be_in_the_data(cases, lang, template):
    facts = Facts(*cases[0], PERSON)
    day = next(d for d in range(1, 29) if (d, 6) not in facts.window_days(facts.days))
    text = template.format(d=day if lang == "en" else str(day).translate(DEVANAGARI))
    assert f"date not in data: {day} " in " ".join(_check_text(text, lang, facts))


@pytest.mark.parametrize("lang", ["en", "mr", "hi"])
def test_a_date_of_the_timeline_may_be_written_without_its_year(cases, lang):
    chart, transits, report = cases[0]
    facts = Facts(chart, transits, report, PERSON)
    day = transits.events[0].date
    month = i18n.name("months", day.month, lang)
    text = f"{str(day.day) if lang == 'en' else str(day.day).translate(DEVANAGARI)} {month}."
    assert not [x for x in _check_text(text, lang, facts) if x.startswith("date not in data")]


@pytest.mark.parametrize(
    ("lang", "written", "sign"),
    [("mr", "गुरू मीनेत येतो.", 11), ("mr", "तो मेषात आहे.", 0), ("mr", "शनी कर्केत आहे.", 3),
     ("mr", "तो कन्येत आहे.", 5), ("mr", "तो तुळेत आहे.", 6), ("hi", "गुरु मीन में है।", 11),
     ("hi", "वह मेष में है।", 0), ("hi", "वह तुला में है।", 6)],
)  # fmt: skip
def test_a_sign_is_recognised_in_its_inflected_forms(lang, written, sign):
    assert [index for _, index in signs_in(written, lang)] == [sign]


@pytest.mark.parametrize(("lang", "written"), [("mr", "हे तुला सांगतो."), ("mr", "धनात वाढ होते."), ("hi", "मेषपालन")])
def test_an_ordinary_word_is_not_taken_for_a_sign(lang, written):
    assert not signs_in(written, lang)


@pytest.mark.parametrize("lang", ["mr", "hi"])
def test_a_sign_that_is_not_in_the_data_is_refused_without_the_word_for_sign(cases, lang):
    facts = Facts(*cases[0], PERSON)
    missing = next(i for i in range(12) if i not in facts.signs)
    label = i18n.sign(missing, lang)
    text = f"गुरू {label}मध्ये आहे." if lang == "mr" else f"गुरु {label} में है।"
    assert f"sign not in data: {label}" in _check_text(text, lang, facts)


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_window_statements_are_sentences_and_a_repeat_names_the_other_matter(lang):
    said = qa.phrases()["time"]
    for key in ("good", "good_again", "care", "care_again"):
        assert not any(x[lang].startswith("{matter}:") for x in said[key]), "a label, not a sentence"
    assert "{other}" in said["same"][lang]
    entries = [v for k in qa.phrases()["verdict"].values() for v in k.values()]
    verdicts = [x.get("mr", "") for v in entries for x in (v if isinstance(v, list) else [v])]
    assert not any("या गोष्टी" in v for v in verdicts if "{needs}" in v)  # one need may follow: no plural lead


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_an_answer_does_not_give_the_same_advice_twice(cases, lang):
    texts = ("When should I start my own business?", "How can I save more?", "When will I marry?")
    asked = [Question(category="career", text=t) for t in texts]
    person = PERSON.model_copy(update={"questions": asked})
    for chart, _, report in cases:
        for s in RulesNarrator().narrate(chart, report, person, lang).sections:
            if not s.id.startswith("question_"):
                continue
            text = [p.text for p in s.paragraphs if p.kind != "basis"]
            answer = re.split(r"(?<=[.।])\s", text[0])[0]
            read = {n for x in text for s_ in re.split(r"(?<=[.।])\s", x) for b, n, *_ in matched(s_, lang)
                    if b == "reason"}  # fmt: skip
            for kind in read & set(qa.phrases()["need"]):
                assert qa.phrases()["need"][kind][lang] not in answer
