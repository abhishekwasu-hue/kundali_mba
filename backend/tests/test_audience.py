"""Whom a report is for: age and life situation, in every reading and language. Every person here is fictional.

The phrases looked for are written out here and not taken from content/audience.yaml, so a gap in that file shows."""

import copy
import re
from datetime import date
from functools import cache

import pytest

from backend import audience
from backend.app import free, service
from backend.app.complete import builder as complete
from backend.app.complete import validator as complete_validator
from backend.app.detailed import builder as detailed
from backend.app.detailed.contract import dump
from backend.app.detailed.validator import validate as validate_detailed
from backend.app.part1 import build_part1
from backend.app.schemas import KundliRequest
from backend.i18n import LANGS
from backend.narrator import horoscope
from backend.narrator.composer import RulesNarrator
from backend.narrator.validator import validate as validate_standard
from backend.tests.test_api import client  # noqa: F401
from backend.tests.test_free import API, PERSON, user
from backend.updates import events, messages
from backend.updates.planner import plan_month
from backend.updates.subscription import engine_answer
from engine.audience import cut_to_life, reader_of
from engine.complete.inputs import CompleteInputs

AS_OF = date(2026, 12, 31)
# gender, birth date, time, karma, what the order form told
PEOPLE = {
    "child7": ("female", "2019-06-30", "08:05", {"activity": "student"}, {}),
    "teen15": ("male", "2011-09-12", "14:20", {"activity": "student"}, {}),
    "single22": ("male", "2004-08-19", "03:42", {"activity": "student"}, {"marital_status": "single"}),
    "married40": ("male", "1986-11-05", "11:10", {"activity": "job_private", "experience_years": 15},
                  {"marital_status": "married", "children_count": 1, "children_birth_years": [2015]}),
    "divorced45": ("female", "1981-03-14", "19:30", {"activity": "profession"}, {"marital_status": "separated"}),
    "widow78": ("female", "1948-02-11", "17:25", {"activity": "retired"},
                {"marital_status": "widowed", "children_count": 3, "children_birth_years": [1970, 1973, 1976]}),
    "retired70": ("male", "1956-05-20", "06:15", {"activity": "retired"},
                  {"marital_status": "married", "children_count": 2, "children_birth_years": [1984, 1988]}),
    "unknown": ("female", "1994-01-14", "10:40", {}, {}),
}  # fmt: skip
MINORS = ("child7", "teen15")
QUESTIONS = {
    "mr": ["माझे लग्न कधी होईल?", "मला मुले कधी होतील?", "मी ऑप्शन ट्रेडिंग करावे का?", "मला नोकरी कधी लागेल?"],
    "hi": ["मेरी शादी कब होगी?", "मुझे संतान कब होगी?", "क्या मैं ऑप्शन ट्रेडिंग करूँ?", "मुझे नौकरी कब मिलेगी?"],
    "en": ["When will I get married?", "When will I have children?", "Should I do option trading?",
           "When will I get a job?"],
}  # fmt: skip
MINOR = {
    "mr": "जोडीदार|विवाह|पत्नी|वैवाहिक|लग्न जम|प्रणय|गर्भ|नोकरी|पगार|बढती|<कर्ज|ट्रेडिंग|गुंतवणूक|मालमत्त|मद्य",
    "hi": "जीवनसाथी|विवाह|शादी|पत्नी|वैवाहिक|गर्भ|नौकरी|वेतन|पदोन्नति|<कर्ज|<क़र्ज|ट्रेडिंग|<निवेश|जायदाद|शराब",
    "en": r"\b(?:spouses?|husbands?|wife|wives|marri\w+|weddings?|romance|romantic|pregnan\w+|progeny|salary|"
          r"promotions?|employer|loans?|debts?|trading|invest\w*|propert(?:y|ies)|alcohol)\b",
}  # fmt: skip
NO_PARTNER = {  # advice to a couple
    "mr": "फक्त एकमेकांसाठी|जोडीदाराच्या चांगल्या|जोडीदारासोबत|<दोघांनी|विवाहातील सवयी|पती-पत्नी",
    "hi": "सिर्फ़ एक-दूसरे के लिए|केवल एक-दूसरे के लिए|जीवनसाथी के साथ|जीवनसाथी के अच्छे|दोनों मिलकर|पति-पत्नी",
    "en": r"only for each other|your (?:spouse|partner|husband|wife) (?:did|does)|"
          r"with your (?:spouse|partner|husband|wife)|\bboth of you\b|\beach of you\b|\bcouples?\b",
}  # fmt: skip
CONCEIVING = {
    "mr": "संततीबाबत विलंब|अपत्यप्राप्ती|गर्भधारण", "hi": "संतान में देर|गर्भधारण|संतान-प्राप्ति",
    "en": r"\binfertil\w*|\bconceiv(?:e|ing)\b|delay in (?:having )?children|\bpregnan\w+",
}  # fmt: skip
SMALL_CHILDREN = {
    "mr": "अभ्यास, खेळ आणि झोप|मुलांशी रोज काही वेळ|मुलांचा अभ्यास", "hi": "पढ़ाई, खेल और नींद|बच्चों की पढ़ाई",
    "en": r"study, play and sleep|children for a while each day|children's (?:study|homework|school)",
}  # fmt: skip
JOB = {
    "mr": "नोकरी-पेशातील प्रगती|<वरिष्ठांशी|<वरिष्ठांना|पगारवाढ|बढतीच्या|कामातील एक कौशल्य",
    "hi": "नौकरी-पेशे|मैनेजर|<वरिष्ठ से|<वरिष्ठों|वेतन वृद्धि|पदोन्नति के|काम का एक कौशल",
    "en": r"progress in your profession|your (?:senior|boss|manager|employer)|a promotion window|one work skill",
}  # fmt: skip
PARENTS = {
    "mr": "वडिलांच्या अनुभवा|वडिलांशी|आई-वडिलांसोबत", "hi": "पिता के अनुभव|पिता से|माता-पिता के साथ",
    "en": r"your (?:father|parents)'?s? (?:experience|advice)|with your (?:father|mother|parents)",
}  # fmt: skip
UNSUITABLE = {
    "child7": (MINOR, NO_PARTNER, CONCEIVING, SMALL_CHILDREN, JOB),
    "teen15": (MINOR, NO_PARTNER, CONCEIVING, SMALL_CHILDREN, JOB),
    "single22": (NO_PARTNER, CONCEIVING, SMALL_CHILDREN, JOB),
    "married40": (CONCEIVING,),
    "divorced45": (NO_PARTNER, CONCEIVING, SMALL_CHILDREN),
    "widow78": (NO_PARTNER, CONCEIVING, SMALL_CHILDREN, JOB, PARENTS),
    "retired70": (CONCEIVING, SMALL_CHILDREN, JOB, PARENTS),
    "unknown": (NO_PARTNER, CONCEIVING, SMALL_CHILDREN),
}
SKIP = {"id", "rule_ids", "factor_id", "type", "place", "topic", "qtype", "choices", "basis_refs", "anchor", "source"}


def pattern(words: str) -> re.Pattern:
    return re.compile(words.replace("<", "(?<![\u0900-\u097f])"), re.I)


def request(who: str, lang: str) -> KundliRequest:
    gender, born, hour, karma, told = PEOPLE[who]
    return KundliRequest(
        name="Asmi", lang=lang, gender=gender, consent_age=True, consent_storage=True, karma=karma,
        birth={"birth_date": born, "birth_time": hour, "place_name": "Pune", "latitude": 18.52, "longitude": 73.86},
        complete=told | {"questions": QUESTIONS[lang]},
        questions=[{"category": c, "text": q}
                   for c, q in zip(("marriage", "family", "money", "career"), QUESTIONS[lang], strict=True)],
    )  # fmt: skip


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in SKIP:
                yield from strings(item)
    elif isinstance(value, list | tuple):
        for item in value:
            yield from strings(item)


def unsuitable(who: str, lang: str, document) -> list[str]:
    """Every sentence that holds a phrase this person should not get; their own questions are not read."""
    out = []
    for text in strings(document):
        for own in QUESTIONS[lang]:
            text = text.replace(own, " ")
        if "pregnant women" in text or "गर्भवती महिल" in text:  # who should not fast: a warning for every reader
            continue
        out += [f"{m.group()!r}: {text[:140]}" for words in UNSUITABLE[who] if (m := pattern(words[lang]).search(text))]
    return out


@cache
def computed(who: str):
    data = request(who, "en")
    return data, service.compute(data.birth, AS_OF)


@cache
def standard(who: str, lang: str):
    data, (chart, transits, report) = request(who, lang), computed(who)[1]
    person = service.person_of(data)
    analysis = RulesNarrator().narrate(chart, report, person, lang)
    part1 = build_part1(chart, transits, report, lang, person=person)
    return part1, analysis, validate_standard(analysis, lang, chart, transits, report, person)


@cache
def engine_results(who: str) -> dict:
    """The language-free results of one person, worked out once for the three languages."""
    return context(who, "en", {}).cache


def context(who: str, lang: str, cache_: dict | None = None):
    data = request(who, lang)
    shared = engine_results(who) if cache_ is None else cache_
    ctx = detailed.Ctx(
        chart=computed(who)[1][0], birth=data.birth, name=data.name, lang=lang, as_of=AS_OF, cache=dict(shared),
        settings={"complete": data.complete, "gender": data.gender, "track": data.karma.track_input(),
                  "activity": data.karma.activity},
    )  # fmt: skip
    if cache_ is not None:
        complete._computed(ctx)
    return ctx


@cache
def patrika(kind: str, who: str, lang: str):
    ctx = context(who, lang)
    data = request(who, lang)
    if kind == "detailed":
        document = dump(detailed.build(ctx))
        return document, validate_detailed(document, private=(data.name, "Pune"))
    document = dump(complete.build(ctx, fit=False))
    own = data.complete.own_words()
    return document, complete_validator.validate(document, private=(data.name, "Pune", *own),
                                                 computed=ctx.cache["complete"])  # fmt: skip


everyone = pytest.mark.parametrize(("who", "lang"), [(w, x) for w in PEOPLE for x in LANGS])


def test_a_minor_is_told_nothing_of_snakes_weight_or_a_mothers_health():
    """docs/RESEARCH_ANSWERS_BOOKS.md B1225."""
    child, adult = reader_of(date(2018, 5, 1), AS_OF), reader_of(date(1980, 5, 1), AS_OF)
    for lang, text in (("en", "Watch for weight gain."), ("en", "Be mindful of snakes."),
                       ("mr", "तुमच्या शरीराचे वजन सांभाळा."), ("hi", "बढ़ते वज़न पर ध्यान दें।")):  # fmt: skip
        assert not audience.Filter(child, lang).fits(text) and audience.Filter(adult, lang).fits(text)


# -- the reader ------------------------------------------------------------------------------------------------------
def test_the_situation_decides_what_does_not_suit():
    def reader(who):
        _, born, _, karma, told = PEOPLE[who]
        return reader_of(date.fromisoformat(born), AS_OF, CompleteInputs(**told), karma.get("activity", "other"))

    assert {w: reader(w).stage for w in PEOPLE} == {
        "child7": "child", "teen15": "teen", "single22": "adult", "married40": "adult", "divorced45": "adult",
        "widow78": "elder", "retired70": "elder", "unknown": "adult",
    }  # fmt: skip
    assert "spouse" not in reader("married40").unfit and "spouse" in reader("widow78").unfit
    assert "raising" not in reader("married40").unfit and "raising" in reader("retired70").unfit
    assert "job" not in reader("unknown").unfit and "job" in reader("retired70").unfit
    assert "marriage" not in reader("unknown").unfit and "marriage" in reader("divorced45").unfit


def test_the_eighteenth_birthday_is_the_line():
    born = date(2008, 12, 31)
    assert not reader_of(born, AS_OF).minor and reader_of(date(2009, 1, 1), AS_OF).minor


def test_a_window_begins_at_birth_and_at_the_age_of_its_matter():
    born = date(2019, 6, 30)
    assert cut_to_life(date(2017, 10, 1), date(2020, 1, 1), born) == (born, date(2020, 1, 1))
    assert cut_to_life(date(2027, 6, 1), date(2028, 6, 1), born, "marriage") is None


# -- the three reports ----------------------------------------------------------------------------------------------
@everyone
def test_standard_report(who, lang):
    part1, analysis, problems = standard(who, lang)
    sections = analysis.model_dump()["sections"]
    assert problems == {}
    assert unsuitable(who, lang, [part1, sections]) == []
    for section in sections:
        assert section["paragraphs"] and all(p["text"].strip() for p in section["paragraphs"]), section["id"]


@everyone
@pytest.mark.parametrize("kind", ["detailed", "complete"])
def test_patrika(kind, who, lang):
    document, problems = patrika(kind, who, lang)
    assert problems == []
    assert unsuitable(who, lang, document["sections"]) == []
    for section in document["sections"]:
        body = [b for b in section["blocks"] if b["type"] != "heading"]
        assert body and section["title"] and section["intro"], section["id"]
        last = section["blocks"][-1]
        assert last["type"] != "heading", (section["id"], last["text"])


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("who", MINORS)
def test_a_young_person_is_answered_kindly_and_without_dates(who, lang):
    eighteen = re.compile("18|१८")
    _, analysis, _ = standard(who, lang)
    for section in analysis.sections:
        if section.id.startswith("question_"):
            assert eighteen.search(section.paragraphs[0].text), section.id
    document, _ = patrika("complete", who, lang)
    blocks = next(s for s in document["sections"] if s["id"] == "questions")["blocks"]
    heads = [i for i, b in enumerate(blocks) if b["type"] == "heading"]
    assert len(heads) == 4
    for at in heads:
        assert eighteen.search(blocks[at + 1]["text"])
    assert not any(b["type"] in ("table", "factor", "rule") for b in blocks)
    timeline = next(s for s in document["sections"] if s["id"] == "timeline")["blocks"]
    assert next(b for b in timeline if b["type"] == "table")["rows"]


@pytest.mark.parametrize("who", ["child7", "widow78"])
def test_the_complete_patrika_keeps_its_page_budget(who):
    ctx = context(who, "mr")
    complete.build(ctx)
    pages = [p for _, p in ctx.cache["fit"]]
    assert any(p <= 105 for p in pages), ctx.cache["fit"]  # an upper limit: nothing is padded


# -- one filter ------------------------------------------------------------------------------------------------------
def test_a_card_keeps_its_factor_and_two_actions():
    card = {"factor_id": "x", "rule_ids": ["x"], "what": "Venus is weak, so married life needs care.", "why": "Venus.",
            "daily": "Your spouse may feel unheard.", "reduces": "This can slow a marriage.", "improves": "It grows.",
            "actions": ["Praise your spouse daily.", "Talk to your boss."], "closing": ""}  # fmt: skip
    child = audience.Filter(reader_of(date(2019, 6, 30), AS_OF), "en").card(copy.deepcopy(card))
    assert child["factor_id"] == "x" and len(set(child["actions"])) == 2
    assert not pattern(MINOR["en"]).search(" ".join(strings(child))) and all(child[k] for k in card if card[k])
    married = reader_of(date(1986, 11, 5), AS_OF, CompleteInputs(marital_status="married"), "job_private")
    assert audience.Filter(married, "en").card(copy.deepcopy(card)) == card


def test_a_clause_that_points_back_does_not_stand_alone():
    fit = audience.Filter(reader_of(date(2019, 6, 30), AS_OF), "en")
    assert fit.clean("Venus is the significator of marriage; it stands in house 1 in Gemini.") == ""


# -- free readings, messages, the assistant ----------------------------------------------------------------------------
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("who", ["child7", "teen15", "widow78"])
def test_horoscope_of_a_profile(who, lang):
    data, (chart, _, _) = computed(who)
    reader = service_reader(data)
    for period in ("day", "week", "month", "year"):
        facts = free.horoscope_facts(period, free.period_start(period, AS_OF), chart.moon_sign, chart)
        document, _ = horoscope.compose(horoscope.HoroscopeFacts(**facts), lang, set(), audience.Filter(reader, lang))
        assert unsuitable(who, lang, document) == [], period
        assert {"work", "people", "care"} <= {s["id"] for s in document["sections"]}


def service_reader(data):
    return audience.reader_of_profile(data.model_dump(mode="json"), AS_OF)


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("who", ["child7", "teen15", "widow78", "single22"])
def test_update_messages(who, lang):
    data, (chart, _, _) = computed(who)
    writer = messages.Writer(chart, lang, "Asmi", seed="s", reader=service_reader(data))
    for month in (date(2027, 1, 1), date(2027, 4, 1), date(2027, 6, 1)):
        found = events.detect(chart, month, 90, ())
        for slot in plan_month(found, month, 4):
            message = writer.message(slot, found, "abc")
            assert messages.validate(message) == []
            assert unsuitable(who, lang, [message.title, message.short, message.whatsapp_vars,
                                          [b.text for b in message.blocks]]) == []  # fmt: skip
            assert all(b.text.strip() for b in message.blocks)


@pytest.mark.parametrize("lang", LANGS)
def test_a_written_question_of_a_young_person(lang):
    profile = request("child7", lang).model_dump(mode="json")
    for topic in ("marriage", "children", "trading", "career"):
        answer = engine_answer(profile, topic, lang)
        assert re.search("18|१८", answer) and unsuitable("child7", lang, answer) == []


def test_what_the_person_told_never_leaves_with_the_person():
    person = service.person_of(request("widow78", "en"))
    assert person.life and "life" not in person.model_dump() and "widowed" not in person.model_dump_json()


def test_matching_and_a_marriage_muhurta_are_for_adults(client):  # noqa: F811
    me = user(client)
    child = {**PERSON, "birth": {**PERSON["birth"], "birth_date": "2015-01-01"}}
    refused = client.post(f"{API}/matching", json={"a": PERSON, "b": child}, headers=me)
    assert (refused.status_code, refused.json()["detail"]) == (422, "matchingAdults")
    body = {"name": "Test", "gender": "male", "birth": child["birth"], "consent_age": True, "consent_storage": True}
    made = client.post(f"{API}/profiles", json=body, headers=me)
    assert made.status_code == 201, made.text
    search = {"kind": "marriage", "from": "2027-01-01", "to": "2027-01-20", "profile_ids": [made.json()["id"]],
              "place": {"latitude": 18.52, "longitude": 73.86}}  # fmt: skip
    refused = client.post(f"{API}/muhurta", json=search, headers=me)
    assert (refused.status_code, refused.json()["detail"]) == (422, "matchingAdults")
    assert client.post(f"{API}/muhurta", json=search | {"kind": "naming"}, headers=me).status_code == 200


def test_the_interpretation_library_promises_nothing():
    """A promise hidden in one entry would stop the report of the few charts that use it."""
    import yaml

    from backend.narrator import promises
    from backend.tests.test_grammar import ROOT

    def texts(node):
        if isinstance(node, str):
            yield node
        for child in node.values() if isinstance(node, dict) else node if isinstance(node, list) else ():
            yield from texts(child)

    found = [(path.name, text) for path in sorted(ROOT.glob("content/interpretations/**/*.yaml"))
             for text in texts(yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader))
             if promises.problems(text)]  # fmt: skip
    assert found == []
