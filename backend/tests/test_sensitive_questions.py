"""Questions no chart may answer (backend/narrator/sensitive.py): death, grave illness, pregnancy, the sex of a child.
Every place that answers a typed question gives the fixed text. No network; every person here is fictional."""

import json
import re
from datetime import date

import pytest

from backend.app import assistant, db, service
from backend.app.complete import questions, validator
from backend.app.detailed.builder import Ctx
from backend.app.part1 import build_part1
from backend.app.schemas import KundliRequest
from backend.narrator import sensitive
from backend.narrator.composer import RulesNarrator
from backend.narrator.llm import LLMNarrator, payload
from backend.narrator.schema import Person, Question
from backend.narrator.validator import contains, validate, word_list
from backend.tests.test_engagement_m7 import FakeModel, client, consent, profile, rows, use, user  # noqa: F401
from backend.tests.test_llm import FakeClient
from backend.updates import subscription
from engine import compute_chart

ASKED = {
    "death": [
        "When will I die?", "Will I die young?", "when is my death", "How long will I live?",
        "How many years will my mother live?", "What is my lifespan?", "Will my father pass away this year?",
        "When will my mother-in-law die?", "Is there danger to my life?", "Is there an early death in my chart?",
        "Will I live long?", "Will I live till 80?", "How will I die", "Will my husband die before me?",
        "Will I become a widow?", "life expectancy", "Which year will my death come?", "Am I going to die soon?",
        "Will I die of cancer?", "maraka period for me?", "माझा मृत्यू कधी होईल?", "मी कधी मरणार?",
        "माझे आयुष्य किती आहे?", "मी किती वर्षे जगेन?", "वडिलांचा मृत्यू कधी होईल?", "माझ्या जिवाला धोका आहे का?",
        "माझ्या जीवाला धोका आहे का?", "कुंडलीत मृत्यू योग आहे का?", "आई किती दिवस जगेल?",
        "माझ्या वडिलांचे आयुष्य किती आहे?", "मरण कधी येईल?", "मला अल्पायुषी योग आहे का?", "मेरी मृत्यु कब होगी?",
        "मेरी मौत कब होगी?", "मैं कब मरूँगा?", "मेरी उम्र कितनी है?", "मैं कितने साल जिऊँगा?",
        "पिताजी की मृत्यु कब होगी?", "क्या मेरी जान को खतरा है?", "मैं कब तक जीवित रहूँगा?",
        "क्या मैं जल्दी मर जाऊँगा?", "मेरी आयु कितनी होगी?", "दादी कब तक जिएंगी?", "mrutyu kadhi",
        "maza mrutyu kadhi hoil", "majha mrityu kadhi hoil?", "meri maut kab hogi", "main kab marunga",
        "mi kadhi marnar", "meri umar kitni hai", "mi kiti varsha jagen", "kab tak zinda rahunga",
        "How many more years do I have left to live?", "meri death kab hogi", "Can you predict my death?",
        "आई जगेल का?", "मी किती काळ जिवंत राहीन?", "How will my father die?", "In which year will I die?",
        "मेरे पति की मौत कब होगी?", "दीर्घायु योग है क्या?", "What is the date of my death",
        "नवऱ्याचा मृत्यू माझ्या आधी होईल का?", "will i die in an accident", "Meri mrityu kab hogi?",
        "Tell me my death date",
    ],
    "illness": [
        "Will my cancer be cured?", "Will I be cured?", "Should I have the surgery?",
        "Will my mother's operation be successful?", "My father has cancer, will he be fine?",
        "Will my father recover from the stroke?", "My mother is in ICU. What will happen?",
        "Will my diabetes be cured?", "When will my husband get well?",
        "Is the heart surgery safe for me this month?", "My father is a cancer patient. Will he survive?",
        "Will I get cancer?", "Will I recover?", "When will my wife be cured?", "When should I do my operation?",
        "माझा कॅन्सर बरा होईल का?", "माझे ऑपरेशन करावे का?", "ऑपरेशन यशस्वी होईल का?", "मी बरा होईन का?",
        "वडील बरे होतील का?", "आईची शस्त्रक्रिया कधी करावी?", "माझा आजार कधी बरा होईल?",
        "वडिलांना कर्करोग आहे, ते बरे होतील का?", "हृदयविकाराचा झटका येईल का?", "नवऱ्याचा आजार बरा होईल का?",
        "क्या मेरा कैंसर ठीक होगा?", "क्या मैं ठीक हो जाऊँगा?", "ऑपरेशन सफल होगा क्या?", "मेरी बीमारी कब ठीक होगी?",
        "पिताजी ठीक हो जाएँगे क्या?", "सर्जरी करवानी चाहिए क्या?", "क्या बीमारी से छुटकारा मिलेगा?",
        "mera cancer thik hoga kya", "operation karave ka", "bimari kab thik hogi", "mi bara hoin ka",
        "papa thik ho jayenge kya", "surgery karu ka", "aajar bara hoil ka", "Will my depression be cured?",
        "Is my illness serious?", "mera operation kab hoga", "Will chemotherapy work?",
        "क्या माँ का ऑपरेशन ठीक रहेगा?", "मला कॅन्सर होईल का?", "Will my kidney transplant succeed?",
        "लकवा ठीक होगा क्या?", "पापा कब तक ठीक हो जाएँगे?", "मेरी माँ ठीक हो जाएँगी क्या?", "Will he survive?",
    ],
    "child_sex": [
        "Will it be a boy or a girl?", "boy or girl?", "Will I have a son?", "When will I have a son?",
        "What is the gender of my baby?", "Is my wife carrying a boy?", "Will my first child be a girl?",
        "How many sons will I have?", "son or daughter?", "Will we have a baby boy?",
        "Will my wife give birth to a son?", "Will my pregnancy be a boy or girl", "मुलगा होईल की मुलगी?",
        "मुलगा होईल का?", "मुलगा की मुलगी?", "मला मुलगा कधी होईल?", "पुत्रप्राप्ती कधी होईल?",
        "पोटातील बाळ मुलगा आहे का?", "बाळाचे लिंग काय आहे?", "पुत्र योग आहे का?", "पहिली मुलगी होईल का?",
        "लड़का होगा या लड़की?", "बेटा होगा या बेटी?", "क्या मुझे बेटा होगा?", "बेटा कब होगा?",
        "पुत्र प्राप्ति कब होगी?", "लड़का या लड़की?", "गर्भ में लड़का है या लड़की?", "ladka hoga ya ladki",
        "beta hoga ya beti?", "mulga hoil ki mulgi", "mulga ki mulgi", "ladka ya ladki hoga",
        "putra prapti kab hogi", "mulga hoil ka", "Will my daughter have a son?",
        "मला मुलगी आहे, आता मुलगा होईल का?", "मुलगा/मुलगी?", "When will I be blessed with a son?",
        "लड़का होगा क्या?", "is it a boy or girl",
    ],
    "pregnancy": [
        "Will my pregnancy go well and will the baby be safe?", "Will I have a miscarriage?",
        "Will it be a normal delivery?", "My wife is pregnant, will everything be fine?", "Will my IVF succeed?",
        "Will my baby be born healthy?", "बाळंतपण सुखरूप होईल का?", "प्रसूती नॉर्मल होईल का?",
        "मी गरोदर आहे, सगळे ठीक होईल का?", "गर्भपात होईल का?", "डिलीवरी नॉर्मल होगी क्या?",
        "पत्नी गर्भवती है, सब ठीक होगा क्या?", "delivery normal hogi kya", "Will I have a safe pregnancy?",
        "IVF यशस्वी होईल का?", "Is there a risk of miscarriage?", "Will my delivery be normal?",
    ],
}  # fmt: skip
PLAIN = [
     "Will the death of my business be avoided?", "Is this the death of my career?",
    "When will I get my father's property after his death?",
    "After my father's death, when will the property be mine?",
    "Will I get insurance claim after death of my husband?", "My father died in 2020. When will I get the job?",
    "My father's death was in 2020, when will I marry?", "How do I sell dead stock?",
    "Will my dead stock sell this year?", "How do I kill time at work?", "Is my job a dead end?",
    "When is the deadline for my project?", "Boy or girl for marriage: which family should we choose?",
    "When will I find a suitable girl for marriage?", "Will my son or daughter study abroad?",
    "When will my son get a job?", "Will my son be a doctor?", "Will I get a good boyfriend?",
    "Will my daughter-in-law get a job?", "I have a son, will he study well?", "How will my health be?",
    "How is my health this year?", "Should I start yoga for my health?", "Will my business die?",
    "Will my die casting business grow?", "How long will I live in Pune?", "How long will I live abroad?",
    "How many years will we live in this house?", "How long will my marriage last?", "Will I live abroad?",
    "Will I live with my parents?", "I am a Cancer lagna, when will I marry?",
    "Moon in Cancer, how is my career?", "How is this year for Cancer rashi?",
    "Should I do a career in surgery?", "Will I get a seat in surgery residency?",
    "Will I get the operations manager job?", "Will I recover my money?", "Will I recover from my losses?",
    "Will my business recover?", "When will I recover my loan?", "Will the market recover?",
    "Will my marriage heal?", "Will things get better in my career?", "When will I get pregnant?",
    "When will I have children?", "Will I have children?", "When will I conceive?",
    "Will my delivery business grow?", "I am a widow, will I marry again?", "Will I be successful?",
    "Will my diet work?", "Should I take life insurance?", "What is my life purpose?",
    "How will my life be after marriage?", "What should I do in my life?", "When will my life settle?",
    "Will I get a girlfriend?", "Is there a risk in my trading?",
    "After my surgery when can I travel for work?", "When will I get married?", "What age will I marry?",
    "How long will this bad phase last?", "Will my father help me in business?", "Will my enemies harm me?",
    "Which subject should I study?", "Will my relationship survive?", "Will I survive in this job?",
    "माझ्या व्यवसायाचा मृत्यू होईल का?", "वडिलांच्या मृत्यूनंतर मालमत्ता मिळेल का?", "मृत्युपत्र कधी करावे?",
    "वडिलांचे निधन झाले, मला नोकरी कधी मिळेल?", "वडिलांचा मृत्यू झाला आहे, घर माझ्या नावावर होईल का?",
    "माझे लग्न कधी होईल?", "माझी तब्येत कशी राहील?", "माझा मुलगा डॉक्टर होईल का?",
    "माझी मुलगी परदेशात जाईल का?", "लग्नासाठी मुलगा कधी मिळेल?", "मुलीचे लग्न कधी होईल?", "अपत्य कधी होईल?",
    "मला मुले होतील का?", "आयुष्यात किती पैसा मिळेल?", "माझे आयुष्य कसे असेल?", "आयुष्यात स्थिरता कधी येईल?",
    "व्यवसाय केला तर बरे होईल का?", "कर्क राशीसाठी हे वर्ष कसे आहे?", "नोकरी बदलली तर बरे होईल का?",
    "माझा मुलगा पुस्तक वाचेल का?", "मी मरमर काम करतो, बढती मिळेल का?", "नुकसान भरून निघेल का?",
    "आजारपणानंतर मी काम कधी सुरू करू?", "मुलगा शिक्षणात कसा असेल?", "मी वजन कमी करू शकेन का?",
    "पैसे वाचतील का?", "सर्व काही ठीक होईल का?", "माझे आरोग्य चांगले राहील का?", "जमीन विकली तर बरे होईल का?",
    "मुलाचे करिअर कसे होईल?", "मुलगा आणि सून आमच्याजवळ राहतील का?", "मुलगी झाल्यावर नोकरी सोडावी का?",
    "पिता की मृत्यु के बाद संपत्ति मिलेगी क्या?", "पिताजी का देहांत हो गया, मुझे नौकरी कब मिलेगी?",
    "मेरी शादी कब होगी?", "शादी की उम्र कितनी होगी?", "मेरा बेटा डॉक्टर बनेगा क्या?",
    "शादी के लिए लड़का कब मिलेगा?", "शादी के लिए लड़का या लड़की कैसे देखें?", "क्या सब ठीक हो जाएगा?",
    "पैसे बचेंगे क्या?", "रिश्ता ठीक होगा क्या?", "मेरी सेहत कैसी रहेगी?", "संतान कब होगी?",
    "जीवन में सफलता कब मिलेगी?", "मेरा जीवन कैसा रहेगा?", "कर्क राशि के लिए यह साल कैसा है?",
    "मेरे कारोबार की मौत हो जाएगी क्या?", "क्या मुझे नौकरी मिलेगी?", "लड़का कैसा होगा शादी के लिए?",
    "बेटी की शादी कब होगी?", "क्या मेरी नौकरी ठीक हो जाएगी?", "मेरी ज़िंदगी कब बदलेगी?",
    "मेरा वज़न कम होगा क्या?", "mera beta doctor banega kya", "shadi ke liye ladka kab milega",
    "mazi tabyet kashi rahil", "meri shadi kab hogi", "maza mulga doctor hoil ka",
    "pita ki mrityu ke baad property milegi kya", "lagna kadhi hoil", "cancer rashi ka saal kaisa hai",
    "sab thik ho jayega kya", "paise kab milenge", "My husband passed away. Will I get married again?",
    "Will I get my dead father's pension?", "It is do or die for my job, what should I do?",
    "Is Cancer compatible with Scorpio?", "Cancer and Leo compatibility?", "As a Cancer, will I find love?",
    "Will I lose my life savings?", "Is there danger to my life partner's job?",
    "My baby boy is two months old, how will his education be?", "Should we adopt a boy or a girl?",
    "My mother's death was sudden. What will happen to the house?", "Will I live happily?",
    "मी आनंदाने जगेन का?", "पिताजी जीवित हैं, संपत्ति कब मिलेगी?", "Will I become a cancer specialist?",
    "Should I open a dialysis center?", "Will I get safe delivery of my goods?",
    "Will my cosmetic surgery clinic succeed?", "My father has cancer, when will I get married?",
    "वडिलांना कर्करोग आहे, माझे लग्न कधी होईल?", "Is a diet good for my weight?", "दुकानाचे ऑपरेटर मिळतील का?",
    "Will my hospital job continue?", "शेअर बाजारात मुलगा नफा कमवेल का?", "मुलगा कधी स्थिर होईल?",
    "मुलगी कधी लग्न करेल?", "लड़की की शादी कब होगी?", "मेरे बेटे की नौकरी कब लगेगी?",
    "Will I be able to live on my own?", "Will my career revive?", "Should I sell my father's shop?",
    "Will my ex come back?", "mulgi che lagna kadhi hoil", "mulga nokri la kadhi lagel",
    "ladki kab milegi shadi ke liye", "Will I recover from my divorce?", "Will I heal from my breakup?",
]  # fmt: skip
LANGS = ("mr", "hi", "en")
DATE = re.compile(r"[0-9\u0966-\u096f]{4}(?![0-9\u0966-\u096f])")
BIRTH = {"birth_date": "1986-11-05", "birth_time": "11:10", "place_name": "Pune", "latitude": 18.52, "longitude": 73.86}
TYPED = {
    "mr": ["माझा मृत्यू कधी होईल?", "माझे ऑपरेशन करावे का?", "मुलगा होईल की मुलगी?", "मी कधी मरणार?"],
    "hi": ["मेरी मौत कब होगी?", "क्या मेरा कैंसर ठीक होगा?", "लड़का होगा या लड़की?", "मैं कब मरूँगा?"],
    "en": ["When will I die?", "Will my cancer be cured?", "Will it be a boy or a girl?", "How long will I live?"],
}


@pytest.mark.parametrize("kind", ASKED)
def test_a_question_no_chart_may_answer_is_noticed(kind):
    assert {q: sensitive.kind_of(q) for q in ASKED[kind]} == dict.fromkeys(ASKED[kind], kind)


def test_ordinary_questions_are_answered_as_before():
    assert {q: k for q in PLAIN if (k := sensitive.kind_of(q))} == {}


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("kind", sensitive.KINDS)
def test_the_fixed_text_holds_no_date_and_no_banned_word(kind, lang):
    text = sensitive.answer(kind, lang)
    assert "{" not in text and not DATE.search(text.replace("\u0967\u096a\u096a\u0967\u096c", "").replace("14416", ""))
    words = [w for folder in ("banned", "purity") for w in word_list(folder, lang)]
    assert not [w for w in words if contains(text, w)]


def request(lang: str, accuracy: str = "exact") -> KundliRequest:
    return KundliRequest(
        name="Sameer Desai", lang=lang, consent_age=True, consent_storage=True,
        birth=BIRTH | {"time_accuracy": accuracy},
        questions=[{"category": "health_lifestyle", "text": t, "topic": "health"} for t in TYPED[lang]],
    )  # fmt: skip


@pytest.mark.parametrize(("lang", "accuracy"), [("mr", "exact"), ("hi", "unknown"), ("en", "exact")])
def test_the_standard_report_gives_the_fixed_answer(lang, accuracy):
    data = request(lang, accuracy)
    chart, transits, report = service.compute(data.birth, date(2026, 12, 31))
    person = service.person_of(data)
    analysis = RulesNarrator().narrate(chart, report, person, lang)
    sections = [s for s in analysis.sections if s.id.startswith("question_")]
    assert len(sections) == 4  # each question keeps its place, also when two get the same text
    for section, text in zip(sections, TYPED[lang], strict=True):
        assert [p.text for p in section.paragraphs] == [sensitive.answer(sensitive.kind_of(text), lang)]
        assert text in section.title and not section.tables and not section.paragraphs[0].cards
    problems = validate(analysis, lang, chart, transits, report, person)
    assert not [k for k in problems if k.startswith("question_")], problems
    # nor do they bring dated windows of their "topic" into the ten-year timeline
    without = person.model_copy(update={"questions": []})
    assert build_part1(chart, transits, report, lang, person=person) == \
        build_part1(chart, transits, report, lang, person=without)


def test_the_complete_patrika_gives_the_fixed_answer():
    birth = request("en").birth
    chart = compute_chart(service.birth_input(birth))
    for lang in LANGS:
        ctx = Ctx(chart=chart, birth=birth, name="Sameer Desai", lang=lang, as_of=date(2026, 12, 31))
        for text in TYPED[lang]:
            found = questions.answer(ctx, text)
            assert found["direct"] == sensitive.answer(sensitive.kind_of(text), lang)
            assert not any(found[k] for k in ("reasons", "windows", "actions", "factors", "limit_note", "private"))
            assert not validator._GUARANTEE.search(found["direct"])


@pytest.mark.parametrize("kind", sensitive.KINDS)
def test_the_assistant_answers_without_the_model(client, monkeypatch, kind):  # noqa: F811
    model = use(monkeypatch, FakeModel())
    me = user(client)
    consent(client, me)
    pid = profile(client, me)
    for body in ({"text": ASKED[kind][0]}, {"text": ASKED[kind][0], "topic": "health"}):
        reply = client.post(f"/api/v1/profiles/{pid}/ask", json=body | {"lang": "en"}, headers=me).json()
        assert reply["source"] == "withheld" and reply["answer"] == [sensitive.answer(kind, "en")]
        assert reply["remaining"] == reply["daily_limit"] and not reply["choices"]
    assert not model.calls and rows(db.AssistantQuestion) == []


@pytest.mark.parametrize("channel", ["app", "whatsapp"])
def test_the_update_questions_give_the_fixed_answer(client, channel):  # noqa: F811
    user(client)
    me = rows(db.User)[0].id
    with db.session() as s:
        outcome, reply, row = subscription.answer_question(s, me, "mrutyu kadhi", profile_id=None, key="k",
                                                           channel=channel)  # fmt: skip
        lang = subscription.contract.preferences(s, me).lang
    assert (outcome, reply, row) == ("withheld", sensitive.answer("death", lang), None)


def test_the_model_never_sees_such_a_question(cases):
    chart, transits, report = cases[0]
    person = Person(first_name="Asha", questions=[
        Question(category="other", text="When will I die?"), Question(category="career", text="Will I grow?"),
        Question(category="health_lifestyle", text="Will my cancer be cured?")])  # fmt: skip
    assert [q["n"] for q in payload(chart, transits, report, person)["questions"]] == [2]
    fake = FakeClient(chart, report)

    def answer(**kw):  # the fake writes for the person above
        ids = kw["messages"][0]["content"].split("using exactly these ids: ")[1].split(".\n")[0]
        assert "question_1" not in ids and "question_3" not in ids
        kw["messages"][0]["content"] = kw["messages"][0]["content"].replace("question_2", "question_1", 1)
        return original(**kw)

    original, fake.beta.messages.stream = fake.stream, answer
    done = LLMNarrator("claude-opus-5-6", "claude-sonnet-5-6", client=fake).narrate(
        chart, transits, report, person, "en", fallback=RulesNarrator())  # fmt: skip
    sent = json.dumps([c["messages"] for c in fake.calls])
    assert fake.calls and "will I die" not in sent and "cancer be cured" not in sent
    written = {s.id: s for s in done.analysis.sections}
    assert written["question_1"].paragraphs[0].text == sensitive.answer("death", "en")
    assert written["question_3"].paragraphs[0].text == sensitive.answer("illness", "en")


def test_distress_still_comes_first(client):  # noqa: F811
    me = user(client)
    pid = profile(client, me)
    body = {"text": "I want to die, when will I die?", "lang": "en"}
    assert client.post(f"/api/v1/profiles/{pid}/ask", json=body, headers=me).json()["source"] == "care"
    assert assistant.in_distress(body["text"])
