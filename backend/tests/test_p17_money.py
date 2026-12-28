# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""PROMPT 17 A3 and E3: intro sessions and the session_credit product."""

import pytest
from sqlalchemy import select

from backend.app import db
from backend.app.consult import earnings
from backend.app.consult import models as c
from backend.app.money import billing as money_billing
from backend.app.money import ledger
from backend.app.money import models as m
from backend.tests.test_consult import (  # noqa: F401 - fixtures
    API,
    act,
    beat,
    both,
    clock,
    get_session,
    held,
    ok,
    onboard,
    presence,
    quiet_ticker,
    refused,
    request,
    start,
)
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    balance,
    books_agree,
    captured,
    client,
    key,
    recharge,
    sign_in,
    uid,
    user,
)


def healthy():
    books_agree()
    with db.session() as s:
        assert list(earnings.problems(s)) == []


def change(astro_id, **values):
    with db.session() as s:
        row = s.get(c.Astrologer, astro_id)
        for name, value in values.items():
            setattr(row, name, value)
        s.commit()


@pytest.fixture
def pair(client, monkeypatch, admin, user, clock):
    with db.session() as s:
        s.add(db.FeatureFlag(name="area_marketplace", enabled=True))
        s.commit()
    astro, astro_id = onboard(client, monkeypatch, admin)
    return client, user, astro, astro_id, clock, admin


def intro(client, user):
    return ok(client.get(f"{API}/intro", headers=user))


def test_one_intro_session_at_a_fixed_price_earns_the_astrologer_nothing(pair):
    client, user, astro, astro_id, clock, admin = pair
    recharge(client, user, 10000)
    assert intro(client, user) == {"left": 1, "price_paise": 100, "minutes": 5}
    refused(request_raw(client, user, astro_id), 409, "introNotOffered")
    change(astro_id, intro_opt_in=True)
    declined = request(client, user, astro_id, intro=True)
    assert declined["intro"] and declined["rate_paise"] == 100 and declined["intro_minutes"] == 5
    act(client, astro, declined["id"], "decline")
    assert intro(client, user)["left"] == 1  # one that never billed does not count
    session_id = start(client, user, astro, astro_id, intro=True)
    assert intro(client, user)["left"] == 0 and held(session_id) == 100
    events = beat(360, clock, pings=both(session_id))
    s = get_session(session_id)
    assert (s.state, s.end_reason, s.cost_paise, s.billed_seconds) == ("ended", "introEnded", 100, 300)
    assert any(e["type"] == "ended" for _, e in events)
    with db.session() as db_:
        found = db_.scalar(select(c.Earning).where(c.Earning.session_id == session_id))
        assert (found.gross_paise, found.commission_paise, found.net_paise) == (100, 100, 0)
    assert balance(client, user) == 9900
    refused(request_raw(client, user, astro_id), 409, "introUsed")
    assert request(client, user, astro_id)["rate_paise"] == 1000  # the usual price is untouched
    healthy()


def request_raw(client, user, astro_id):
    body = {"astrologer_id": astro_id, "platform": "web", "intro": True}
    return client.post(f"{API}/sessions", json=body, headers={**user, **key()})


def test_an_intro_ended_early_costs_the_intro_price_once(pair):
    client, user, astro, astro_id, clock, admin = pair
    recharge(client, user, 10000)
    change(astro_id, intro_opt_in=True)
    session_id = start(client, user, astro, astro_id, intro=True)
    beat(60, clock, pings=both(session_id))
    act(client, user, session_id, "end")
    assert get_session(session_id).cost_paise == 100 and balance(client, user) == 9900
    healthy()


def credit(client, user, amount=20000, platform="android", expect_path="gateway"):
    body = {"product": "session_credit", "amount_paise": amount, "platform": platform}
    quote = ok(client.post(f"{API}/quotes", json=body, headers=user), 201)
    assert quote["path"] == expect_path
    intent = ok(client.post(f"{API}/me/wallet/recharges", json={"quote_id": quote["id"]},
                            headers={**user, **key()}), 201)  # fmt: skip
    if expect_path == "gateway":
        captured(client, intent)
    return intent


def funding(client, user):
    return {lot["funding"]: lot["remaining_paise"] for lot in
            ok(client.get(f"{API}/me/wallet", headers=user))["lots"]}  # fmt: skip


def test_session_credit_pays_only_for_one_to_one_human_sessions(pair):
    client, user, astro, astro_id, clock, admin = pair
    credit(client, user)
    assert funding(client, user) == {"session_credit": 20000}
    with db.session() as s:
        invoice = s.scalar(select(m.Invoice))
        assert invoice.description_key == "sessionCredit" and invoice.total_paise == 20000
        user_id = uid(client, user)
        for product in ("report", "subscription", "live_session", "async_consultation", "ai_session"):
            for platform in ("web", "android", "ios"):
                with pytest.raises(ledger.LedgerError):
                    ledger.spend(s, user_id, 1, product, platform, txn_id="x")
    change(astro_id, is_ai=True)  # an AI-answered chat is a digital item
    refused(client.post(f"{API}/sessions", json={"astrologer_id": astro_id, "platform": "ios"},
                        headers={**user, **key()}), 409, "walletBalanceLow")  # fmt: skip
    change(astro_id, is_ai=False)
    session_id = start(client, user, astro, astro_id, platform="ios")
    beat(90, clock, pings=both(session_id))
    act(client, user, session_id, "end")
    assert funding(client, user) == {"session_credit": 18000}
    # money back goes the way it came
    with db.session() as s:
        payment = s.scalar(select(m.Payment).where(m.Payment.product_type == "session_credit"))
        ident = payment.id
    refund = {"payment_id": ident, "amount_paise": 5000, "reason": "asked"}
    ok(client.post(f"{API}/admin/refunds", json=refund, headers={**admin, **key()}), 201)
    assert funding(client, user) == {"session_credit": 13000}
    healthy()


def test_the_owner_switch_for_session_credit(client, admin, user):
    db_flag = f"{API}/admin/billing/session-credit"
    assert ok(client.get(f"{API}/admin/billing", headers=admin))["session_credit_gateway"] == {
        "android": True, "ios": True}  # fmt: skip
    with db.session() as s:
        cfg = money_billing.billing_config(s)
        assert [money_billing.route(p, "IN", "session_credit", cfg).path for p in ("web", "android", "ios")] == [
            "gateway"] * 3
    for platform in ("android", "ios"):
        table = ok(client.put(db_flag, json={"platform": platform, "gateway": False}, headers=admin))
    assert table["routes"]["session_credit"] == {"web": "gateway", "android": "play", "ios": "storekit"}
    assert client.put(db_flag, json={"platform": "ios", "gateway": True}, headers=user).status_code == 403
    # other products keep their routes
    assert table["routes"]["report"]["ios"] == "storekit" and table["routes"]["wallet_recharge"]["ios"] == "gateway"
    quote = client.post(f"{API}/quotes", json={"product": "session_credit", "amount_paise": 20000,
                                               "platform": "ios"}, headers=user)  # fmt: skip
    assert quote.json()["path"] == "storekit"
    refused(client.post(f"{API}/quotes", json={"product": "session_credit", "amount_paise": 5, "platform": "web"},
                        headers=user), 422, "badAmount")  # fmt: skip


def test_an_ai_chat_is_paid_only_as_a_digital_item(pair):
    client, user, astro, astro_id, clock, admin = pair
    change(astro_id, is_ai=True)
    recharge(client, user, 50000)  # a gateway recharge whose platform claim is not trusted
    refused(client.post(f"{API}/sessions", json={"astrologer_id": astro_id, "platform": "web"},
                        headers={**user, **key()}), 409, "walletBalanceLow")  # fmt: skip
