"""The product's main path (change order 4): a complete report with no API key, composed from the library."""

import re

import pytest

from backend.app import config
from backend.narrator import library as lib
from backend.narrator.composer import MIN_WORDS, SENTENCE_END, RulesNarrator, fingerprint
from backend.narrator.library import BANDS, library
from backend.narrator.questions import classify, closest
from backend.tests.test_api import auth, client, guest, work  # noqa: F401
from tools.lint_content import basis_problems
from tools.lint_content import main as lint
from tools.make_samples import sample_cases

# a key left unfilled, or a lookup that failed
BROKEN = re.compile(r"\{|\}|\bNone\b|\bnan\b|topic_|lord_\d|_house_|_from_|dignity_|yoga_")


@pytest.fixture(scope="module")
def samples():
    return list(sample_cases())


def test_the_library_is_complete_and_clean():
    assert lint([]) == 0


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        ({"basis": "BPHS: the Sun gives vitality.", "verified": False}, []),
        ({"basis": "BPHS ch. 24: the Sun gives vitality.", "verified": False}, ["chapter or verse number"]),
        ({"basis": "Phaladeepika chapter viii: houses.", "verified": False}, ["chapter or verse number"]),
        ({"basis": "BPHS ch. 24: the Sun gives vitality.", "verified": True}, []),
        ({"basis": "BPHS: the Sun gives vitality."}, ["verified"]),
    ],
)
def test_lint_rejects_unchecked_chapter_numbers(entry, expected):
    problems = basis_problems(entry)
    assert len(problems) == len(expected) and all(e in p for e, p in zip(expected, problems, strict=True))


def test_no_report_shows_a_citation(samples):
    citation = re.compile(r"BPHS|Phaladeepika|Saravali|(?:ch\.|chapter|verse|श्लोक|अध्याय)\s*[0-9०-९]", re.IGNORECASE)
    for lang, n, *_, analysis, _ in samples:
        for section in analysis.sections:
            for p in section.paragraphs:
                assert not citation.search(p.text), (lang, n, section.id, p.text)


def test_every_sample_passes_the_validator(samples):
    assert {(lang, n): problems for lang, n, *_, problems in samples if problems} == {}


def test_no_section_is_empty_short_or_holds_a_placeholder(samples):
    for lang, n, data, _, _, _, analysis, _ in samples:
        for section in analysis.sections:
            text = " ".join(p.text for p in section.paragraphs)
            text = text.replace(data.questions[0].text, "")
            assert text.strip(), (lang, n, section.id)
            assert not BROKEN.search(text), (lang, n, section.id, BROKEN.search(text).group())
            kind = "question" if section.id.startswith("question_") else section.id
            if kind in MIN_WORDS:  # the planets section has its own limits, checked by the validator
                assert len(text.split()) >= MIN_WORDS[kind], (lang, n, section.id, len(text.split()))


def test_no_sentence_appears_twice_in_a_report(samples):
    for lang, n, *_, analysis, _ in samples:
        sentences = [
            s
            for sec in analysis.sections
            if sec.id != "planets_now" and not sec.id.startswith("question_")
            for p in sec.paragraphs
            if p.kind != "basis"
            for s in SENTENCE_END.split(p.text)
        ]
        twice = {s for s in sentences if sentences.count(s) > 1}
        assert not twice, (lang, n, twice)


def test_the_same_chart_always_reads_the_same_and_two_charts_differ(samples):
    lang, _, _, chart, _, report, analysis, _ = samples[0]
    from backend.app.service import person_of

    person = person_of(samples[0][2])
    assert RulesNarrator().narrate(chart, report, person, lang) == analysis
    other = samples[1]
    assert fingerprint(chart) != fingerprint(other[3])

    library_sentences = {v for entry in library(lang).values() for band in BANDS for v in entry[band]}

    def body(a):  # the readings of the chart itself; dates of the sky and the fixed practical steps are shared
        told = {s for sec in a.sections for p in sec.paragraphs for s in SENTENCE_END.split(p.text)}
        return {s for s in told for v in library_sentences if s.endswith(v)}

    mine, theirs = body(analysis), body(other[6])
    assert len(mine & theirs) < len(mine) / 4


def test_a_report_needs_no_key_even_in_llm_mode(client, monkeypatch):  # noqa: F811
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("NARRATOR_MODE", "llm")
    config.get_settings.cache_clear()
    me = guest(client)
    body = {
        "name": "Asha Rao", "lang": "en", "consent_age": True, "consent_storage": True,
        "birth": {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "Pune", "latitude": 18.52,
                  "longitude": 73.86},
        "questions": [{"category": "money", "text": "Please tell me about zebras"}],
    }  # fmt: skip
    url = f"/api/v1/kundli/{client.post('/api/v1/kundli', json=body, headers=me).json()['id']}"
    assert work()
    document = client.get(url, headers=me).json()
    assert document["status"] == "ready"
    assert all(s["paragraphs"] for s in document["sections"])
    question = next(s for s in document["sections"] if s["id"] == "question_1")
    assert len(question["choices"]) == 2 and question["topic"] == question["choices"][0]

    second = question["choices"][1]
    assert client.post(f"{url}/questions/1/topic", json={"topic": second}, headers=me).status_code == 204
    after = next(s for s in client.get(url, headers=me).json()["sections"] if s["id"] == "question_1")
    assert after["topic"] == second and after["paragraphs"] != question["paragraphs"]
    assert client.post(f"{url}/questions/2/topic", json={"topic": second}, headers=me).status_code == 404
    assert client.get(f"{url}/pdf", headers=me).status_code in (200, 402, 403)


QUESTIONS = {
    "en": [
        ("Will I get a promotion in my job?", "career"), ("How can I increase my savings?", "money"),
        ("Is trading in stocks good for me?", "trading"), ("Will I clear the exam?", "education"),
        ("When will I get married?", "marriage"), ("How will my children do?", "children"),
        ("Can I buy a flat?", "home"), ("How can I sleep better?", "health"),
        ("Will I settle abroad?", "travel"), ("How should I begin meditation?", "spiritual"),
        ("Which month is the best time?", "timing"), ("Tell me about zebras", None),
    ],
    "mr": [
        ("माझ्या नोकरीत बढती होईल का?", "career"), ("माझी बचत कशी वाढेल?", "money"),
        ("शेअर बाजारात गुंतवणूक करावी का?", "trading"), ("पुढील शिक्षणासाठी काय करावे?", "education"),
        ("माझे लग्न कधी होईल?", "marriage"), ("मुलांच्या प्रगतीसाठी काय करावे?", "children"),
        ("नवीन घर घेता येईल का?", "home"), ("तब्येतीसाठी दिनक्रम कसा ठेवावा?", "health"),
        ("परदेशात जाण्याची संधी आहे का?", "travel"), ("ध्यान साधना कशी सुरू करावी?", "spiritual"),
        ("योग्य वेळ कोणती?", "timing"), ("झेब्रा कसा असतो?", None),
    ],
    "hi": [
        ("क्या मेरी नौकरी में पदोन्नति होगी?", "career"), ("मेरी बचत कैसे बढ़ेगी?", "money"),
        ("क्या शेयर में निवेश ठीक है?", "trading"), ("आगे की पढ़ाई के लिए क्या करूँ?", "education"),
        ("मेरी शादी कब होगी?", "marriage"), ("बच्चों की तरक्की के लिए क्या करें?", "children"),
        ("क्या मैं नया मकान ले पाऊँगा?", "home"), ("सेहत के लिए दिनचर्या कैसी रखूँ?", "health"),
        ("क्या विदेश जाने का मौका है?", "travel"), ("ध्यान साधना कैसे शुरू करूँ?", "spiritual"),
        ("सही समय कौन-सा है?", "timing"), ("ज़ेबरा कैसा होता है?", None),
    ],
}  # fmt: skip


@pytest.mark.parametrize(("lang", "text", "topic"), [(lang, *q) for lang, qs in QUESTIONS.items() for q in qs])
def test_question_classification(lang, text, topic):
    assert classify(text, lang) == topic


@pytest.mark.parametrize("lang", ["en", "mr", "hi"])
def test_two_choices_are_offered_when_no_topic_matches(lang):
    first, second = closest(QUESTIONS[lang][-1][0], lang, "money")
    assert first == "money" and second in lib.TOPICS and second != first
