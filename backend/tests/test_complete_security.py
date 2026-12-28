# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""PROMPT 18 security review: one test a finding. Every birth here is fictional."""

import copy
from datetime import date, time

import pytest

from backend.app import db, service
from backend.app.complete import questions, validator
from backend.app.detailed import builder as detailed
from backend.app.money import core, ledger
from backend.app.money import models as m
from backend.app.money.routes import without_private
from backend.app.schemas import ProfileData
from backend.tests.test_money import admin, client, recharge, user  # noqa: F401 - fixtures
from engine import compute_chart
from engine.complete import CompleteInputs

API = "/api/v1"


@pytest.mark.parametrize("lang", ["mr", "en"])
def test_basic_details_of_an_unknown_time_chart_without_a_table(lang):
    person = ProfileData(name="चाचणी", gender="female", birth={
        "birth_date": date(1995, 1, 14), "birth_time": time(12, 0), "time_accuracy": "unknown",
        "latitude": 18.5, "longitude": 73.8, "utc_offset_minutes": 330})  # fmt: skip
    ctx = detailed.Ctx(chart=compute_chart(service.birth_input(person.birth)), birth=person.birth, name=person.name,
                       lang=lang, as_of=date(2026, 12, 27))  # fmt: skip
    section = detailed.build_section("basic", ctx)
    assert section.blocks


def test_the_balance_lord_is_one_of_the_nine_planets():
    assert CompleteInputs(compare={"balance_lord": "rahu"}).compare.balance_lord == "rahu"
    with pytest.raises(ValueError):
        CompleteInputs(compare={"balance_lord": "zzz"})


@pytest.mark.parametrize("text", [
    "Will my husband cheat on me?", "Is my wife unfaithful?", "Will there be infidelity?", "Is adultery shown?",
    "Does my husband have a girlfriend?", "माझ्या नवऱ्याचे प्रेमप्रकरण आहे का?", "त्याचं बाहेर लफडं आहे का?",
    "क्या मेरे पति मुझे धोखा देंगे?", "पत्नी का कोई चक्कर है क्या?", "व्यभिचार का योग है?", "नाजायज रिश्ता होगा?",
    "Will there be two affairs?", "Is he drawn to another woman?",
])  # fmt: skip
def test_private_questions_are_recognised(text):
    assert questions.outside_marriage(text), text
    assert questions.topic_of(text, "mr") == "outside_marriage"


@pytest.mark.parametrize("text", [
    "Will she work outside the home after marriage?", "घराबाहेर संबंध चांगले राहतील.", "घर के बाहर संबंध अच्छे रहेंगे।",
    "I rent a flat in another woman's building.", "Will my business partner cheat me?", "मला चक्कर येते.",
    "Keep the affairs of the home in order.", "लग्नानंतर आर्थिक धोका कमी करावा.",
])  # fmt: skip
def test_plain_matters_are_not_private(text):
    assert not questions.outside_marriage(text), text


def test_the_validator_uses_the_same_list():
    assert validator.PRIVATE_WORDS is questions.PRIVATE_WORDS


def test_the_copy_to_share_has_no_private_block():
    document = {"kind": "complete", "sections": [{"id": "questions", "blocks": [
        {"id": None, "text": "open"}, {"id": "private", "text": "secret"},
        {"id": None, "blocks": [{"id": "private", "text": "nested"}]}]}]}  # fmt: skip
    before = copy.deepcopy(document)
    got = str(without_private(document))
    assert "open" in got and "secret" not in got and "nested" not in got
    assert document == before


@pytest.mark.parametrize(("path", "report", "buys"), [
    ("play", {"web": 100, "android": 100, "ios": 0}, "play"),
    ("gateway_web", {"web": 100, "android": 0, "ios": 0}, "web"),
    ("gateway_app", {"web": 0, "android": 0, "ios": 0}, "realtime"),
    ("promo", {"web": 0, "android": 0, "ios": 0}, "realtime"),
])  # fmt: skip
def test_the_usable_balance_follows_the_money_rules(path, report, buys):
    lots = [m.CreditLot(funding_path=path, remaining_paise=100)]
    got = ledger.usable(lots)
    assert got["report"] == report
    assert got["realtime_session"] == {"web": 100, "android": 100, "ios": 100}
    assert ledger.credit_buys(path) == buys
    for product, by_platform in got.items():
        for platform, paise in by_platform.items():
            assert paise == (100 if ledger.may_buy(path, product, platform) else 0)


def test_the_wallet_and_the_recharge_quote_say_what_the_credit_may_buy(client, user):
    body = {"product": "wallet_recharge", "amount_paise": 50000, "platform": "web"}
    quote = client.post(f"{API}/quotes", json=body, headers=user)
    assert quote.status_code == 201, quote.text
    assert quote.json()["credit_buys"] == "realtime"  # the web claim is not trusted by default
    recharge(client, user)
    got = client.get(f"{API}/me/wallet", headers=user).json()
    assert got["balance_paise"] == 50000
    assert got["usable"]["report"] == {"web": 0, "android": 0, "ios": 0}
    assert got["usable"]["realtime_session"]["android"] == 50000


def test_a_recharge_path_is_read_the_same_for_quote_and_payment():
    with db.session() as s:
        assert core.funding_of(s, "play", "android") == "play"
        assert core.funding_of(s, "gateway", "android") == "gateway_app"
