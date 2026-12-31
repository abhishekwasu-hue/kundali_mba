"""PROMPT 18 second review: one test a finding. Every birth here is fictional."""

import copy
import io
from datetime import date

import pytest
from pypdf import PdfReader

from backend.app.complete import questions, validator
from backend.app.detailed import render
from engine import compute_chart
from engine.complete import CompleteInputs, compute_complete
from engine.complete.config import load
from tools.export_complete_samples import fixtures

AS_OF = date(2026, 12, 27)


def computed(born: int, **inputs):
    from backend.app import service
    from backend.app.schemas import ProfileData

    person = copy.deepcopy(fixtures()["job_in_homeland"]["input"])
    person["birth"]["birth_date"] = f"{born}-05-10"
    chart = compute_chart(service.birth_input(ProfileData(**person).birth))
    return chart.birth.birth_date, compute_complete(chart, AS_OF, CompleteInputs(**inputs), "female")


def age(born: date, day: date) -> int:
    return day.year - born.year - ((day.month, day.day) < (born.month, born.day))


@pytest.mark.parametrize("born", [2025, 2018, 2012, 2000, 1975, 1932])
def test_every_window_lies_within_the_ages_of_its_purpose(born):
    birth, got = computed(born)
    ages = load()["ages"]
    assert set(load()["purposes"]) <= set(ages)
    for chapter in got["chapters"].values():
        for purpose, found in chapter["windows"].items():
            if purpose in ages:
                low, high = ages[purpose]
                for w in found:
                    assert low <= age(birth, w["start"]) <= high, (purpose, w)
                    assert age(birth, date.fromordinal(w["end"].toordinal() - 1)) <= high, (purpose, w)
    for phase in got["chapters"]["income"]["data"]["business"]["phases"]:
        for day in (phase["start"], phase["end"]):
            assert day is None or 18 <= age(birth, day) <= 66, phase


@pytest.mark.parametrize("text", [
    "Is my husband seeing someone else?", "पतीचे दुसरीकडे संबंध आहेत का?", "क्या मेरे पति का किसी और से संबंध है?",
    "लग्नानंतर दुसरे प्रेम होईल का?", "Will I have affairs?", "Does he have a mistress?",
])  # fmt: skip
def test_more_private_questions(text):
    assert questions.outside_marriage(text), text


@pytest.mark.parametrize("text", [
    "When will I get married to my girlfriend?", "Will my love affair end in marriage?",
    "Will my marriage be happy and will I manage money affairs well?", "लग्नाचा विचार करताना मला चक्कर येते",
])  # fmt: skip
def test_more_plain_questions(text):
    assert not questions.outside_marriage(text), text


@pytest.mark.parametrize(("name", "text"), [
    ("_GUARANTEE", "तुम्हाला नक्की नोकरी मिळेल"), ("_GUARANTEE", "यश निश्चित आहे"),
    ("_GUARANTEE", "आप अवश्य सफल होंगे"), ("_GUARANTEE", "नौकरी पक्की है"), ("_GUARANTEE", "Success is assured"),
    ("_VISA", "Your permanent residency application"), ("_VISA", "H1B stamped"), ("_VISA", "पीआर अर्ज करा"),
    ("_MONEY", "पाच लाख रुपये"), ("_MONEY", "1.5 Cr"), ("_MONEY", "EUR 500"), ("_MONEY", "£300"),
    ("_MONEY", "100000 रु."),
])  # fmt: skip
def test_more_wording_is_caught(name, text):
    assert getattr(validator, name).search(text), text


@pytest.mark.parametrize("text", [
    "सुरुवातीचा लाभ पक्का करा.", "अपेक्षित लाभ तय तारीख़ से देर में मिल सकता है।", "तारीख निश्चित करा.",
    "शुरू का लाभ पक्का करें।", "This is not an assurance of anything.",
])  # fmt: skip
def test_plain_wording_is_not_a_promise(text):
    assert not validator._GUARANTEE.search(text), text


@pytest.mark.parametrize("text", ["May 1, 2027", "Jan 2027", "1-5-2027", "05-2027"])
def test_other_ways_of_writing_a_date_are_caught(text):
    document = {"lang": "en", "sections": [{"id": "career", "title": "t", "intro": [],
                "blocks": [{"type": "note", "text": f"From {text} on.", "id": None}]}]}  # fmt: skip
    assert validator._dates(document), text
    document["sections"][0]["blocks"][0]["text"] = "From 27-12-2026 to 01-05-2027, verse 47-48."
    assert validator._dates(document) == []


def printed(blocks: list) -> list[str]:
    section = {"id": "nature", "title": "Nature", "intro": [], "blocks": blocks}
    document = {"kind": "complete", "name": "चाचणी", "lang": "en", "as_of": "2026-12-27", "chart_style": "north",
                "modules": {}, "sections": [section]}  # fmt: skip
    return [p.extract_text() for p in PdfReader(io.BytesIO(render.render_pdf(document))).pages]


def test_a_long_table_starts_under_its_heading():
    rows = [[f"point {i}", "keep a steady habit of this and write it down. " * 6, "it grows. " * 6]
            for i in range(14)]  # fmt: skip
    pages = printed([{"type": "heading", "text": "Practice plan", "level": 2, "page_break": True},
                     {"type": "note", "text": "Gathered here."},
                     {"type": "table", "caption": "Practice plan", "head": ["Point", "Practice", "Change"],
                      "rows": rows}])  # fmt: skip
    start = next(p for p in pages if "Gathered here." in p)
    assert "keep a steady habit" in start


def test_a_date_is_never_broken():
    html = render.render_html({"kind": "complete", "name": "चाचणी", "lang": "en", "as_of": "2026-12-27",
                               "chart_style": "north", "modules": {}, "sections": [
                                   {"id": "timeline", "title": "T", "intro": [], "blocks": [
                                       {"type": "table", "caption": "c", "head": ["From"],
                                        "rows": [["27-12-2026"]]}]}]})  # fmt: skip
    assert '<span class="nw">27-12-2026</span>' in html


def test_there_is_no_lower_limit_with_or_without_a_birth_time():
    """The owner asked for a shorter report (December 2026): a page budget is an upper limit only."""
    assert "min" not in load()["pages"] and "min_pages_unknown_time" not in load()
    assert not any("min" in s for s in load()["sections"])
    assert validator.page_problems(40) == []


def test_a_danda_ends_the_word():
    assert validator._GUARANTEE.search("तुम्हाला नोकरी नक्की मिळेल।")
    assert validator._GUARANTEE.search("यश निश्चित आहे।")


@pytest.mark.parametrize("text", [
    "लग्नाबाहेर संबंध होतील का?", "माझ्या पतीचे लग्नाबाहेर संबंध आहेत का?", "विवाहाबाहेर संबंध होतील का?",
    "क्या शादी से बाहर कोई रिश्ता होगा?", "क्या मेरे पति की ज़िंदगी में कोई और है?",
    "माझ्या नवऱ्याच्या आयुष्यात दुसरी कोणी आहे का?", "Is there someone else in my husband's life?",
    "Will I fall in love with someone else after marriage?", "शादी के बाद किसी और से प्यार होगा?",
])  # fmt: skip
def test_outside_the_marriage_in_more_words(text):
    assert questions.outside_marriage(text), text


@pytest.mark.parametrize("text", [
    "घराबाहेर संबंध चांगले राहतील.", "लग्नानंतर घराबाहेर संबंध कसे राहतील?",
    "पति के अलावा घर में कोई और कमाएगा?", "नवऱ्याशिवाय घरात आणखी कोणी कमावेल का?",
])  # fmt: skip
def test_home_and_family_matters_stay_public(text):
    assert not questions.outside_marriage(text), text


def test_the_learning_phase_ends_by_the_business_age_limit():
    from backend.app import service
    from backend.app.schemas import ProfileData

    person = copy.deepcopy(fixtures()["job_in_homeland"]["input"])  # a made-up birth of that age
    person["birth"] |= {"birth_date": "1961-08-09", "birth_time": "17:14", "latitude": 18.52, "longitude": 73.86,
                        "utc_offset_minutes": 330}  # fmt: skip
    chart = compute_chart(service.birth_input(ProfileData(**person).birth))
    got = compute_complete(chart, date(2026, 12, 27), CompleteInputs(), "male")
    for phase in got["chapters"]["income"]["data"]["business"]["phases"]:
        for day in (phase["start"], phase["end"]):
            assert day is None or day <= date(2027, 8, 9), phase
