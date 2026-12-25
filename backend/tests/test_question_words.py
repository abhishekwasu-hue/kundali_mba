"""Independent review N4 and N5: how a question's time words are read, and which sentences are on its subject."""

import pytest

from backend.narrator import questions as q
from backend.narrator.composer import RulesNarrator
from backend.narrator.schema import Person
from backend.tests.conftest import make_case


@pytest.mark.parametrize(
    ("text", "lang", "kind", "months"),
    [
        ("माझे पुढचे वर्ष कसे असेल?", "mr", "year", 12),
        ("कोणत्या वर्षी घर घेता येईल?", "mr", "when", 12),
        ("येत्या दोन वर्षांत नोकरी कशी राहील?", "mr", "year", 24),
        ("लग्न केंव्हा होईल?", "mr", "when", 12),
        ("मला कधीकधी चिंता वाटते", "mr", None, 12),
        ("किस साल शादी होगी?", "hi", "when", 12),
        ("कौनसे महीने अच्छे हैं?", "hi", "months", 12),
        ("आने वाले दो साल कैसे रहेंगे?", "hi", "year", 24),
        ("What is the best period to buy a house?", "en", "when", 12),
        ("How are the next 3 years for my career?", "en", "year", 36),
        ("Will 2027 be good for my career?", "en", None, 12),
        ("When I meditate I feel anxious", "en", None, 12),
        ("When will I get a job?", "en", "when", 12),
        ("Tell me when my marriage will happen", "en", "when", 12),
    ],
)
def test_n4_time_words(text, lang, kind, months):
    assert q.intent(text, lang) == (kind, months)


def test_n4_a_named_year_is_read_and_clause_when_is_no_timing_question():
    assert q.asked_year("Will 2027 be good for my career?", "en") == 2027
    assert q.asked_year("२०२७ मध्ये करिअर कसे राहील?", "mr") == 2027
    assert q.asked_year("I have worked here since 2015", "en") is None
    assert q.classify("When I meditate I feel anxious", "en") != "timing"
    assert q.classify("मला कधीकधी वाईट वाटते", "mr") is None


@pytest.mark.parametrize(
    ("sentence", "lang"),
    [
        ("Your relationship can gain depth through shared responsibility.", "en"),
        ("Guard your sleep when working across distant time zones.", "en"),
        ("Skill in resolving property or household questions can serve you well.", "en"),
        ("जबाबदारी वाटून घेतल्याने तुमच्या नात्याला खोली येऊ शकते.", "mr"),
        ("परदेशातील वेळेनुसार काम करताना आपली झोप जपा.", "mr"),
        ("या गोष्टी तुम्ही आपल्या पद्धतीने सांभाळू शकता.", "mr"),
        ("साझा ज़िम्मेदारी से आपका रिश्ता गहराई पा सकता है।", "hi"),
        ("सोने से पहले काम की चिंता एक तरफ़ रखें।", "hi"),
        ("घर से किया जाने वाला काम खूब चल सकता है।", "hi"),
    ],
)
def test_n5_off_topic_lines_leave_a_career_answer(sentence, lang):
    assert not q.on_subject(sentence, "career", lang)


def test_n5_whole_words_and_stems():
    assert q.on_subject("Your colleagues notice the work.", "career", "en")
    assert q.on_subject("Recognition may follow.", "career", "en")
    assert not q.on_subject("You are ready to begin.", "education", "en")
    assert not q.on_subject("Tradition matters to you.", "trading", "en")
    assert q.on_subject("तुमच्या पदावर लक्ष ठेवा.", "career", "mr")


def test_a_business_answer_gives_no_health_advice():
    """"Professional check-ups" (of one's health) had reached the answer to a business question. The name is made up."""
    check_up = "नियमित व्यावसायिक तपासणी हा जबाबदारीने स्वतःची काळजी घेण्याचाच भाग आहे."
    assert not q.on_subject(check_up, "career", "mr")
    assert not q.on_subject("नियमित पेशेवर जाँच ज़िम्मेदार आत्म-देखभाल का हिस्सा है।", "career", "hi")
    assert not q.on_subject("Routine professional check-ups are part of responsible self-care.", "career", "en")
    assert q.on_subject("रोज थोडा व्यायाम करा.", "health", "mr")
    chart, _, report = make_case(("1982-11-04", "06:30", 21.2574, 77.5086, "exact"))
    person = Person(first_name="Asha", questions=[{"category": "business", "text": "व्यवसाय कसा राहील?"}])
    answer = RulesNarrator().narrate(chart, report, person, "mr", only=["question_1"]).sections[0]
    text = " ".join(p.text for p in answer.paragraphs)
    assert answer.topic == "career" and "व्यावसायिक तपासणी" not in text and "व्यायाम" not in text
