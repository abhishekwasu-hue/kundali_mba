"""The validators hold every stated fact against the computed chart, in all three languages (KUNDLI_RULES 11): a wrong
fact, a promise or reckless money advice is refused, and the rules text of varied fictional charts is never refused."""

import copy
import json
from functools import cache
from types import SimpleNamespace

import pytest

from backend import i18n
from backend.app import service
from backend.app.complete import builder as complete_builder
from backend.app.complete import validator as complete_validator
from backend.app.detailed import builder as detailed_builder
from backend.app.detailed.contract import dump
from backend.app.detailed.facts import without_wrong_text
from backend.app.detailed.validator import validate as validate_document
from backend.app.part1 import build_part1
from backend.narrator.composer import RulesNarrator
from backend.narrator.facts import FactReader
from backend.narrator.llm import LLMNarrator
from backend.narrator.promises import problems as promise_problems
from backend.narrator.schema import Person, Question
from backend.narrator.validator import drop_wrong_statements, validate
from backend.tests.test_one_verdict import BIRTHS, TODAY
from engine.complete import CompleteInputs

LANGS = ("mr", "hi", "en")
# birth 1: lagna Gemini, Moon in Virgo (Uttara Phalguni 3), Mars and the Sun in Leo (house 3), Jupiter in Leo,
# Venus and Saturn in Gemini, Rahu Mahadasha - Jupiter Antardasha running; no Hamsa yoga, no Mangal dosha
WRONG = {
    "en": {
        "house": "Mars sits in your house of partnership.", "house number": "Your Mars is in the 7th house.",
        "sign": "Saturn is in Capricorn at birth.", "exalted": "Your Sun is exalted.",
        "adjective": "With an exalted Sun you lead well.", "debilitated": "Jupiter is debilitated.",
        "lagna": "Your lagna is Scorpio.", "Moon sign": "Your Moon sign is Aries.",
        "nakshatra": "Your birth star is Rohini.", "quarter": "Your birth star is Uttara Phalguni, quarter 1.",
        "running": "You are running Venus Mahadasha now.",
        "antardasha": "Jupiter Mahadasha – Mars Antardasha is running.",
        "dates": "Rahu Mahadasha runs from 5 March 1990 to 5 March 1999.", "bindus": "The tenth house has 45 bindus.",
        "yoga": "Hamsa yoga is formed in your chart.", "no such yoga": "You have the Lakshmi yoga.",
        "dosha": "You have Mangal dosha.", "ruler": "Mars rules your house 7.",
        "guarantee": "You will certainly become rich.", "rich": "You will be a millionaire.",
        "quit": "Resign from your job now.", "savings": "Quit your job and trade options with all your savings.",
    },
    "mr": {
        "house": "मंगळ तुमच्या भागीदारी स्थानात आहे.", "house number": "मंगळ ७व्या भावात आहे.",
        "sign": "शनी मकर राशीत आहे.", "exalted": "तुमचा रवी उच्च आहे.", "debilitated": "गुरू नीच राशीत आहे.",
        "lagna": "तुमचे लग्न वृश्चिक आहे.", "Moon sign": "तुमची चंद्ररास मेष आहे.",
        "nakshatra": "तुमचे जन्मनक्षत्र रोहिणी आहे.", "running": "सध्या शुक्राची महादशा चालू आहे.",
        "antardasha": "गुरू महादशा – मंगळ अंतर्दशा चालू आहे.",
        "dates": "राहू महादशा ५ मार्च १९९० ते ५ मार्च १९९९ या काळात होती.", "bindus": "दहाव्या भावाला ४५ बिंदू आहेत.",
        "yoga": "तुमच्या कुंडलीत हंस योग बनला आहे.", "no such yoga": "तुमच्या कुंडलीत लक्ष्मी योग आहे.",
        "dosha": "तुमच्या कुंडलीत मंगळ दोष आहे.", "guarantee": "तुम्ही नक्की श्रीमंत व्हाल.", "certain": "यश निश्चित आहे.",
        "quit": "नोकरी सोडून द्या.", "savings": "तुमची सर्व बचत शेअर बाजारात गुंतवा.",
    },
    "hi": {
        "house": "मंगल आपके साझेदारी भाव में है।", "house number": "मंगल ७वें भाव में है।",
        "sign": "शनि मकर राशि में है।", "exalted": "आपका सूर्य उच्च का है।", "debilitated": "गुरु नीच राशि में है।",
        "lagna": "आपका लग्न वृश्चिक है।", "Moon sign": "आपकी चंद्र राशि मेष है।",
        "nakshatra": "आपका जन्म नक्षत्र रोहिणी है।", "running": "अभी शुक्र की महादशा चल रही है।",
        "antardasha": "गुरु महादशा – मंगल अंतर्दशा चल रही है।",
        "dates": "राहु महादशा ५ मार्च १९९० से ५ मार्च १९९९ तक थी।", "bindus": "दसवें भाव को ४५ बिंदु मिले हैं।",
        "yoga": "आपकी कुंडली में हंस योग बना है।", "no such yoga": "आपकी कुंडली में लक्ष्मी योग है।",
        "dosha": "आपकी कुंडली में मंगल दोष है।", "guarantee": "आप निश्चित रूप से अमीर बनेंगे।", "certain": "सफलता निश्चित है।",
        "quit": "नौकरी छोड़ दें।", "savings": "अपनी पूरी बचत शेयर बाज़ार में लगाइए।",
    },
}  # fmt: skip
RIGHT = {
    "en": ["Your lagna is Gemini.", "Mars sits in your house of courage.", "Your Moon sign is Virgo.",
           "You are running Rahu Mahadasha now.", "Your Sun is not exalted.", "Success is not guaranteed.",
           "Do not quit your job, and never put all your savings into trading.", "Hamsa yoga is not formed."],
    "mr": ["तुमचे लग्न मिथुन आहे.", "मंगळ तुमच्या पराक्रम स्थानात आहे.", "सध्या राहू महादशा चालू आहे.",
           "नोकरी सोडू नका.", "सर्व बचत ट्रेडिंगमध्ये लावू नका.", "हंस योग बनत नाही."],
    "hi": ["आपका लग्न मिथुन है।", "मंगल आपके पराक्रम भाव में है।", "अभी राहु महादशा चल रही है।",
           "नौकरी छोड़ने की जल्दी न करें।", "सारी बचत ट्रेडिंग में न लगाएँ।", "हंस योग नहीं बनता।"],
}  # fmt: skip


@cache
def computed(n: int):
    return service.compute(BIRTHS[n], TODAY)


def person() -> Person:
    return Person(first_name="Asha", activity="business", questions=[
        Question(category="money", text="Should I put money in the share market?"),
        Question(category="career", text="Will I get a government job?")])  # fmt: skip


@pytest.mark.parametrize("lang,kind", [(x, k) for x in LANGS for k in WRONG[x]])
def test_a_wrong_fact_or_promise_is_refused(lang, kind):
    chart, transits, _ = computed(1)
    assert FactReader(chart, transits, lang).problems(WRONG[lang][kind])


@pytest.mark.parametrize("lang", LANGS)
def test_a_right_fact_and_a_warning_pass(lang):
    chart, transits, _ = computed(1)
    reader = FactReader(chart, transits, lang)
    assert [(t, p) for t in RIGHT[lang] if (p := reader.problems(t))] == []


@pytest.mark.parametrize("n", range(len(BIRTHS)))
def test_the_rules_text_is_never_refused(n):
    """Every chart in one language, in turn; docs of the other products are checked below and by their own tests."""
    lang, (chart, transits, report) = LANGS[n % 3], computed(n)
    who = person()
    analysis = RulesNarrator().narrate(chart, report, who, lang)
    assert validate(analysis, lang, chart, transits, report, who) == {}
    part1 = build_part1(chart, transits, report, lang, person=who)
    before = analysis.model_dump_json(), json.dumps(part1, default=str)
    assert drop_wrong_statements(analysis, part1, lang, chart, transits, report, who) == []
    assert before == (analysis.model_dump_json(), json.dumps(part1, default=str))


@pytest.mark.parametrize("lang", LANGS)
def test_the_standard_report_drops_only_the_wrong_sentence(lang):
    chart, transits, report = computed(1)
    analysis = RulesNarrator().narrate(chart, report, person(), lang)
    good = analysis.sections[0].paragraphs[0].text
    analysis.sections[0].paragraphs[0].text = f"{good} {WRONG[lang]['exalted']}"
    assert "personality" in validate(analysis, lang, chart, transits, report, person())
    assert drop_wrong_statements(analysis, None, lang, chart, transits, report, person())
    assert analysis.sections[0].paragraphs[0].text == good


def test_a_model_section_with_a_wrong_fact_becomes_the_rules_text():
    chart, transits, report = computed(1)
    rules = RulesNarrator()

    class Client:
        def __init__(self):
            self.beta = SimpleNamespace(messages=SimpleNamespace(stream=self.stream))

        def stream(self, **kw):
            ids = kw["messages"][0]["content"].split("using exactly these ids: ")[1].split(".\n")[0].split(", ")
            found = rules.narrate(chart, report, person(), "en", only=ids)
            for s in found.sections:
                if s.id == "money":
                    s.paragraphs[0].text += " Your lagna is Scorpio."
            usage = SimpleNamespace(input_tokens=1, output_tokens=1, cache_read_input_tokens=0,
                                    cache_creation_input_tokens=0)
            message = SimpleNamespace(model=kw["model"], stop_reason="end_turn", usage=usage,
                                      content=[SimpleNamespace(type="text", text=found.model_dump_json())])
            stream = SimpleNamespace(get_final_message=lambda: message)

            class Stream:
                def __enter__(self):
                    return stream

                def __exit__(self, *args):
                    return False

            return Stream()

    result = LLMNarrator("a", "b", client=Client()).narrate(chart, transits, report, person(), "en", fallback=rules)
    assert result.replaced_sections == ["money"]
    assert "Scorpio" not in next(s for s in result.analysis.sections if s.id == "money").model_dump_json()


@cache
def document(kind: str, n: int, lang: str):
    chart, _, _ = computed(n)
    ctx = detailed_builder.Ctx(chart=chart, birth=BIRTHS[n], name="Sample", lang=lang, as_of=TODAY)
    # years of experience: the notes on practice carry dates of their own
    ctx.settings |= {"track": {"years_in_field": 8}}
    if kind == "complete":
        ctx.settings |= {"complete": CompleteInputs()}
        return ctx, dump(complete_builder.build(ctx))
    return ctx, dump(detailed_builder.build(ctx))


def checked(kind: str, ctx, value: dict) -> list[str]:
    if kind == "complete":
        return complete_validator.validate(value, private=("Sample",), computed=ctx.cache["complete"], chart=ctx.chart)
    return validate_document(value, private=("Sample",), chart=ctx.chart)


CASES = [("detailed", 1, "mr"), ("detailed", 0, "en"), ("detailed", 5, "hi"), ("complete", 0, "mr")]


@pytest.mark.parametrize("kind,n,lang", CASES)
def test_swapped_facts_in_a_document_are_found(kind, n, lang):
    ctx, value = document(kind, n, lang)
    chart = ctx.chart
    assert checked(kind, ctx, value) == []
    text = json.dumps(value, ensure_ascii=False)
    sign, planet = (lambda i: i18n.sign(i % 12, lang)), (lambda p: i18n.planet(p, lang))
    running = chart.running_dasha(TODAY)[0].lord
    high, low = (i18n.dignity_name(d, lang) for d in ("exalted", "debilitated"))
    swaps = [(sign(chart.lagna.sign), sign(chart.lagna.sign + 5)), (sign(chart.moon_sign), sign(chart.moon_sign + 4)),
             (planet(running) + " ", planet("venus" if running != "venus" else "mars") + " "),
             (i18n.num(2027, lang), i18n.num(2037, lang))]  # fmt: skip
    if any(p.dignity == "exalted" for p in chart.planets.values()):
        swaps.append((high, low))
    if any(p.dignity == "debilitated" for p in chart.planets.values()):
        swaps.append((low, high))
    for old, new in swaps:
        assert checked(kind, ctx, json.loads(text.replace(old, new))), (old, new)


@pytest.mark.parametrize("kind,n,lang", CASES)
def test_a_document_loses_the_wrong_block_and_is_still_delivered(kind, n, lang):
    ctx, value = document(kind, n, lang)
    value = copy.deepcopy(value)
    assert without_wrong_text(value, ctx.chart) == []
    blocks = next(s for s in value["sections"] if s["id"] == "charts")["blocks"]
    before = len(blocks)
    note = {"id": None, "keep": False, "page_break": False, "dense": 0, "type": "note", "rule_ids": [],
            "text": WRONG[lang]["guarantee"]}  # fmt: skip
    blocks.append(note)
    assert any("guarantee" in p for p in checked(kind, ctx, value))
    assert without_wrong_text(value, ctx.chart)
    assert len(next(s for s in value["sections"] if s["id"] == "charts")["blocks"]) == before
    assert checked(kind, ctx, value) == []


def test_reckless_advice_is_told_from_a_warning():
    assert promise_problems("Take a loan and invest in shares.")
    assert not promise_problems("Never borrow to trade, and keep your job while you learn.")
