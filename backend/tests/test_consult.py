# ruff: noqa: F811 - fixtures imported from test_money are parameter names here
"""M4: astrologer onboarding, discovery, chat sessions and their money, disputes, payouts, moderation and the
WebSocket. Shares the database and helpers of test_money.py; concurrency tests need PostgreSQL."""

import asyncio
import io
import json
import threading
import zipfile
from datetime import datetime, timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import select, update
from starlette.websockets import WebSocketDisconnect

from backend.app import config, db, privacy, security, worker
from backend.app.consult import billing, earnings, moderation, preview, retention
from backend.app.consult import models as c
from backend.app.main import create_app
from backend.app.money import gateway, ledger, reconcile
from backend.app.money import models as m
from backend.app.security import new_id
from backend.realtime import bus, ticker, ws
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    alerts,
    balance,
    books_agree,
    client,
    count,
    key,
    needs_pg,
    profile,
    recharge,
    sign_in,
    uid,
    user,
)
from backend.tools import gen_openapi

RATE = 1000  # paise per minute
API = "/api/v1"


class Clock:
    def __init__(self):
        self.at = datetime(2026, 12, 23, 9, 0, 0)

    def __call__(self):
        return self.at

    def pass_(self, seconds):
        self.at += timedelta(seconds=seconds)


@pytest.fixture(autouse=True)
def quiet_ticker(monkeypatch):
    monkeypatch.setenv("CONSULT_TICK_SECONDS", "0")
    monkeypatch.setenv("PHOTO_HOSTS", "cdn.example, example.com")


@pytest.fixture
def clock(monkeypatch):
    fake = Clock()
    monkeypatch.setattr(billing, "clock", fake)
    return fake


def ok(reply, status=200):
    assert reply.status_code == status, reply.text
    return reply.json() if reply.content else None


def refused(reply, status, code):
    assert (reply.status_code, reply.json()["detail"]) == (status, code), reply.text


APPLICATION = {"display_name": "आचार्य जोशी", "experience_years": 12, "systems": ["parashari"],
               "languages": ["mr", "hi"], "skills": ["vedic", "kp"],
               "sample_work": "शनी दशेचे साधे विश्लेषण " * 3}  # fmt: skip
CHARTS = ("1989-03-23_pune", "1974-05-18_jaipur", "1956-10-14_nagpur")
SCORES = {"accuracy": 4, "reasoning": 4, "clarity": 4, "ethics": 5}


def answers(ids=CHARTS):
    return {"answers": [{"chart_id": i, "text": "हा कालखंड संयमाने घ्यावा, असे दिसते."} for i in ids]}


def apply(client, headers, **changes):
    return client.post(f"{API}/astrologer/application", json=APPLICATION | changes, headers=headers)


def onboard(client, monkeypatch, admin, address="astro@example.com", rate=RATE, online=True, **changes):
    headers = sign_in(client, monkeypatch, address)
    astro = ok(apply(client, headers, **changes), 201)
    ok(client.post(f"{API}/astrologer/test", json=answers(), headers=headers))
    path = f"{API}/admin/astrologers/{astro['id']}"
    ok(client.post(f"{path}/test-review", json={"scores": SCORES}, headers=admin))
    ok(client.post(f"{path}/interview", json={"at": "2027-01-05T10:00:00Z"}, headers=admin))
    ok(client.post(f"{API}/astrologer/agreement", json={"version": "1", "accept": True}, headers=headers))
    ok(client.post(f"{path}/decision", json={"action": "approve", "reason": "good"}, headers=admin))
    ok(client.post(f"{API}/astrologer/payout-account", json={"email": address, "phone": "9800000000"},
                   headers=headers))  # fmt: skip
    ok(client.put(f"{API}/astrologer/rates", json={"chat": rate}, headers=headers))
    ok(client.put(f"{API}/astrologer/status", json={"online": online}, headers=headers))
    return headers, astro["id"]


def request(client, person, astrologer_id, expect=201, **body):
    body = {"astrologer_id": astrologer_id, "platform": "web", **body}
    reply = client.post(f"{API}/sessions", json=body, headers={**person, **key()})
    return ok(reply, expect)


def act(client, person, session_id, action, expect=200):
    return ok(client.post(f"{API}/sessions/{session_id}/{action}", headers=person), expect)


def detail(client, person, session_id):
    return ok(client.get(f"{API}/sessions/{session_id}", headers=person))


def run(fn):
    with db.session() as s:
        result = fn(s)
        s.commit()
        events = billing.take_events(s)
    return result, events


def presence(session_id, side, present=True):
    def fn(s):
        billing.presence(s, billing.locked(s, session_id), side, present, billing.clock())

    return run(fn)[1]


def beat(seconds, clock, step=20, pings=()):
    """The server clock runs; the named sides keep answering."""
    events = []
    while seconds > 0:
        part = min(step, seconds)
        clock.pass_(part)
        seconds -= part
        for session_id, side in pings:
            events += presence(session_id, side)
        with db.session() as s:
            events += billing.run_due(s)
    return events


def both(session_id):
    return [(session_id, "user"), (session_id, "astrologer")]


def start(client, person, astro, astro_id, **body):
    session_id = request(client, person, astro_id, **body)["id"]
    presence(session_id, "user")  # asked while waiting: nothing starts yet
    presence(session_id, "astrologer")
    act(client, astro, session_id, "accept")
    presence(session_id, "user")
    presence(session_id, "astrologer")
    return session_id


def types(events):
    return [e["type"] for _, e in events]


def held(session_id) -> int:
    """Credit still set aside for a session."""
    entry = m.LedgerEntry
    mine = (entry.txn_id == session_id) | ((entry.ref == session_id) & (entry.kind == "session_settle"))
    with db.session() as s:
        return sum(s.scalars(select(entry.amount_paise).where(entry.account_id == "session_hold", mine)))


def account(kind) -> int:
    with db.session() as s:
        return sum(s.scalars(select(m.LedgerEntry.amount_paise).where(m.LedgerEntry.account_id == kind)))


def get_session(session_id):
    with db.session() as s:
        return s.get(c.ConsultSession, session_id)


@pytest.fixture
def pair(client, monkeypatch, admin, user, clock):
    astro, astro_id = onboard(client, monkeypatch, admin)
    recharge(client, user, 50000)
    return client, user, astro, astro_id, clock, admin


# -- onboarding -----------------------------------------------------------------------------------------------


def test_onboarding_statuses_rubric_agreement_and_kyc(client, monkeypatch, admin):
    me = sign_in(client, monkeypatch, "new@example.com")
    refused(client.get(f"{API}/astrologer/status", headers=me), 404, "notAstrologer")
    refused(apply(client, me, display_name="Call 9876543210"), 422, "contentNotAllowed")
    refused(apply(client, me, skills=["x y"]), 422, "badSkill")
    refused(apply(client, sign_in(client, monkeypatch, "kid@example.com", adult=False)), 403, "ageNeeded")
    astro = ok(apply(client, me), 201)
    assert astro["status"] == "applied"
    refused(apply(client, me), 409, "alreadyApplied")
    assert len(ok(client.get(f"{API}/astrologer/test", headers=me))["charts"]) == 3
    refused(client.put(f"{API}/astrologer/status", json={"online": True}, headers=me), 409, "notApproved")
    refused(client.post(f"{API}/astrologer/test", json=answers(("a", "b", "c")), headers=me), 422, "badTest")
    assert ok(client.post(f"{API}/astrologer/test", json=answers(), headers=me))["status"] == "test"
    refused(client.post(f"{API}/astrologer/test", json=answers(), headers=me), 409, "wrongStatus")
    path = f"{API}/admin/astrologers/{astro['id']}"
    assert ok(client.get(path, headers=admin))["application"]["answers"]
    assert client.get(path, headers=me).status_code == 403
    refused(client.post(f"{path}/test-review", json={"scores": {"accuracy": 1}}, headers=admin), 422, "badScores")
    low = {k: 1 for k in SCORES}
    assert ok(client.post(f"{path}/test-review", json={"scores": low}, headers=admin))["status"] == "rejected"
    ok(apply(client, me), 201)  # a rejected applicant may try again
    ok(client.post(f"{API}/astrologer/test", json=answers(), headers=me))
    ok(client.post(f"{path}/test-review", json={"scores": SCORES}, headers=admin))
    approve = {"action": "approve", "reason": "fine"}
    refused(client.post(f"{path}/decision", json=approve, headers=admin), 409, "approvalIncomplete")
    ok(client.post(f"{path}/interview", json={"at": "2027-01-05T10:00:00Z"}, headers=admin))
    refused(client.post(f"{path}/interview", json={"at": "2027-01-05T10:00:00Z"}, headers=me), 403, "forbidden")
    refused(client.post(f"{API}/astrologer/agreement", json={"version": "0", "accept": True}, headers=me),
            409, "agreementNeeded")  # fmt: skip
    ok(client.post(f"{API}/astrologer/agreement", json={"version": "1", "accept": True}, headers=me))
    assert ok(client.post(f"{path}/decision", json=approve, headers=admin))["status"] == "approved"
    refused(client.put(f"{API}/astrologer/status", json={"online": True}, headers=me), 409, "notApproved")  # no KYC
    account_body = {"email": "new@example.com", "phone": "9800000000"}
    linked = ok(client.post(f"{API}/astrologer/payout-account", json=account_body, headers=me))
    assert linked["kyc_status"] == "verified"
    refused(client.put(f"{API}/astrologer/rates", json={"chat": 1}, headers=me), 422, "rateOutOfRange")
    ok(client.put(f"{API}/astrologer/rates", json={"chat": 900}, headers=me))
    ok(client.put(f"{API}/astrologer/rates", json={"chat": 1200}, headers=me))
    assert ok(client.put(f"{API}/astrologer/status", json={"online": True}, headers=me))["online"]
    refused(client.put(f"{API}/astrologer/profile", json={"bio": {"mr": "नक्की होणारच, हमी"}}, headers=me),
            422, "contentNotAllowed")  # fmt: skip
    body = {"bio": {"mr": "वैदिक ज्योतिष अभ्यासक", "en": "Vedic"}, "photo_url": "https://example.com/a.jpg",
            "languages": ["mr"], "skills": ["vedic"], "experience_years": 20}  # fmt: skip
    body["display_name"] = "जोशी गुरुजी"
    body["photo_url"] = "https://cdn.example/a"
    ok(client.put(f"{API}/astrologer/profile", json=body, headers=me))
    bad = {"slots": [{"weekday": 0, "start": "10:00", "end": "09:00"}]}
    refused(client.post(f"{API}/astrologer/availability", json=bad, headers=me), 422, "badSlot")
    good = {"slots": [{"weekday": 0, "start": "10:00", "end": "12:00"}]}
    ok(client.post(f"{API}/astrologer/availability", json=good, headers=me))
    assert ok(client.get(f"{API}/astrologer/summary-templates", headers=me))["template_keys"]
    # suspension and return
    suspend = {"action": "suspend", "reason": "complaints"}
    assert ok(client.post(f"{path}/decision", json=suspend, headers=admin))["status"] == "suspended"
    refused(client.post(f"{path}/decision", json=suspend, headers=admin), 409, "wrongStatus")
    refused(client.post(f"{path}/decision", json={"action": "reject", "reason": "no reason"}, headers=admin),
            409, "wrongStatus")  # fmt: skip
    ok(client.post(f"{path}/decision", json={"action": "reinstate", "reason": "resolved"}, headers=admin))
    assert ok(client.get(f"{API}/admin/astrologers?status=approved", headers=admin))["items"]
    assert ok(client.put(f"{path}/commission", json={"commission_bps": 2000}, headers=admin))["commission_bps"] == 2000
    assert client.get(f"{API}/admin/astrologers/none", headers=admin).status_code == 404


def test_payout_account_needs_the_gateway(client, monkeypatch, admin):
    me = sign_in(client, monkeypatch, "new@example.com")
    ok(apply(client, me), 201)
    body = {"email": "new@example.com", "phone": "9800000000"}

    def down(*a):
        raise OSError("down")

    monkeypatch.setattr(gateway.Razorpay, "create_linked_account", down)
    refused(client.post(f"{API}/astrologer/payout-account", json=body, headers=me), 503, "paymentsUnavailable")
    monkeypatch.setenv("PAYMENT_GATEWAY", "")
    from backend.app import config

    config.get_settings.cache_clear()
    refused(client.post(f"{API}/astrologer/payout-account", json=body, headers=me), 503, "paymentsUnavailable")


def test_discovery_filters_sort_favourites_and_blocks(client, monkeypatch, admin, user):
    first, a = onboard(client, monkeypatch, admin, "a@example.com", rate=2000)
    _, b = onboard(client, monkeypatch, admin, "b@example.com", rate=900, online=False, display_name="पाटील",
                   languages=["en"], skills=["tarot"], experience_years=2)  # fmt: skip

    def ids(query=""):
        return [x["id"] for x in ok(client.get(f"{API}/astrologers{query}", headers=user))["items"]]

    assert set(ids()) == {a, b}
    assert ids("?language=en") == [b] and ids("?skill=kp") == [a] and ids("?max_rate=1000") == [b]
    assert ids("?online=true") == [a] and ids("?min_rating=1") == [] and ids("?q=%E0%A4%AA%E0%A4%BE%E0%A4%9F") == [b]
    assert ids("?sort=price_low") == [b, a] and ids("?sort=price_high") == [a, b] and ids("?sort=experience") == [a, b]
    page = ok(client.get(f"{API}/astrologers?limit=1", headers=user))
    assert page["next_cursor"] == 1
    assert client.put(f"{API}/favourites/{b}", headers=user).status_code == 204
    assert client.put(f"{API}/favourites/{b}", headers=user).status_code == 204
    assert ids("?favourites=true") == [b]
    assert [x["id"] for x in ok(client.get(f"{API}/favourites", headers=user))["items"]] == [b]
    one = ok(client.get(f"{API}/astrologers/{a}", headers=user))
    assert one["status"] == "online" and one["verified"] and one["rates"]["chat"] == 2000
    assert client.delete(f"{API}/favourites/{b}", headers=user).status_code == 204
    assert client.delete(f"{API}/favourites/{b}", headers=user).status_code == 204
    ok(client.post(f"{API}/blocks", json={"astrologer_id": a}, headers=user), 201)
    ok(client.post(f"{API}/blocks", json={"astrologer_id": a}, headers=user), 201)
    assert ids() == [b] and client.get(f"{API}/astrologers/{a}", headers=user).status_code == 404
    request(client, user, a, expect=404)
    refused(client.post(f"{API}/blocks", json={"astrologer_id": a}, headers=first), 409, "notYourself")
    assert client.post(f"{API}/blocks", json={}, headers=user).status_code == 404
    assert client.delete(f"{API}/blocks?astrologer_id={a}", headers=user).status_code == 204
    assert client.delete(f"{API}/blocks?astrologer_id={a}", headers=user).status_code == 204
    assert set(ids()) == {a, b}
    with db.session() as s:
        s.merge(db.FeatureFlag(name="consult_chat", enabled=False))
        s.commit()
    refused(client.get(f"{API}/astrologers", headers=user), 404, "featureOff")


# -- the state table ------------------------------------------------------------------------------------------


def test_request_checks(pair):
    client, user, astro, astro_id, clock, admin = pair
    body = {"astrologer_id": astro_id, "platform": "web"}
    refused(client.post(f"{API}/sessions", json=body, headers=user), 400, "idempotencyKeyNeeded")
    reply = request(client, user, astro_id)
    assert reply["state"] == "requested" and held(reply["id"]) == 0
    refused(client.post(f"{API}/sessions", json=body, headers={**user, **key()}), 409, "sessionBusy")
    assert ok(client.get(f"{API}/astrologers/{astro_id}", headers=user))["status"] == "busy"
    assert request(client, user, "missing", expect=404)
    assert ok(client.get(f"{API}/astrologer/sessions", headers=astro))["items"][0]["id"] == reply["id"]
    assert ok(client.get(f"{API}/sessions", headers=astro))["items"][0]["as"] == "astrologer"
    assert client.get(f"{API}/sessions/{reply['id']}", headers=admin).status_code == 404
    refused(client.post(f"{API}/sessions/{reply['id']}/accept", headers=user), 403, "forbidden")


def test_a_person_needs_the_minimum_balance_and_a_free_astrologer(client, monkeypatch, admin, user, clock):
    astro, astro_id = onboard(client, monkeypatch, admin)
    recharge(client, user, 10000)
    ok(client.put(f"{API}/astrologer/rates", json={"chat": 5000}, headers=astro))
    refused(client.post(f"{API}/sessions", json={"astrologer_id": astro_id, "platform": "web"},
                        headers={**user, **key()}), 409, "walletBalanceLow")  # fmt: skip
    ok(client.put(f"{API}/astrologer/status", json={"online": False}, headers=astro))
    refused(client.post(f"{API}/sessions", json={"astrologer_id": astro_id, "platform": "web"},
                        headers={**user, **key()}), 409, "astrologerOffline")  # fmt: skip


def test_requested_to_declined_expired_and_cancelled(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = request(client, user, astro_id)["id"]
    assert act(client, astro, one, "decline")["state"] == "declined"
    assert act(client, astro, one, "decline")["state"] == "declined"
    refused(client.post(f"{API}/sessions/{one}/accept", headers=astro), 409, "sessionNotRequested")
    two = request(client, user, astro_id)["id"]
    events = beat(100, clock, step=100)
    assert detail(client, user, two)["state"] == "expired" and detail(client, user, two)["end_reason"] == "noAnswer"
    assert "state" in types(events)
    three = request(client, user, astro_id)["id"]
    clock.pass_(100)  # the ticker has not looked yet
    refused(client.post(f"{API}/sessions/{three}/accept", headers=astro), 409, "sessionNotRequested")
    assert act(client, user, three, "end")["state"] == "expired"
    assert act(client, user, three, "end")["state"] == "expired"
    refused(client.post(f"{API}/sessions/{three}/decline", headers=astro), 409, "sessionNotRequested")
    assert balance(client, user) == 50000
    books_agree()


def test_accept_holds_the_minimum_and_waits_for_both(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = request(client, user, astro_id)["id"]
    assert act(client, astro, one, "accept")["state"] == "accepted"
    assert act(client, astro, one, "accept")["state"] == "accepted"
    assert (held(one), balance(client, user)) == (5 * RATE, 45000)
    books_agree()
    beat(100, clock)
    assert detail(client, user, one)["state"] == "accepted"
    beat(40, clock)  # past the grace window: nobody came
    ended = detail(client, user, one)
    assert (ended["state"], ended["cost_paise"], ended["end_reason"]) == ("ended", 0, "graceExpired")
    assert (held(one), balance(client, user)) == (0, 50000)
    two = request(client, user, astro_id)["id"]
    act(client, astro, two, "accept")
    assert act(client, user, two, "end")["cost_paise"] == 0
    assert balance(client, user) == 50000 and count(c.Earning) == 0
    books_agree()


def test_started_minutes_are_billed_and_the_rest_released(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    assert detail(client, user, one)["state"] == "active"
    events = beat(61, clock, pings=both(one))
    ticks = [e for _, e in events if e["type"] == "tick"]
    assert ticks[-1] == {"type": "tick", "billed_seconds": 120, "cost_paise": 2 * RATE}
    assert detail(client, astro, one)["cost_paise"] == 2 * RATE
    ended = act(client, astro, one, "end")
    assert (ended["billed_seconds"], ended["cost_paise"], ended["end_reason"]) == (120, 2000, "astrologerEnded")
    assert act(client, user, one, "end")["cost_paise"] == 2000
    assert balance(client, user) == 48000 and held(one) == 0
    assert (account("astro_payable"), account("revenue"), account("session_hold")) == (1400, 600, 0)
    with db.session() as s:
        row = s.scalars(select(c.Earning)).one()
        assert (row.gross_paise, row.commission_paise, row.net_paise) == (2000, 600, 1400)
    books_agree()


def test_per_second_billing(pair):
    client, user, astro, astro_id, clock, admin = pair
    ok(client.put(f"{API}/admin/consult/settings", json={"key": "billing_unit", "value": "second"}, headers=admin))
    one = start(client, user, astro, astro_id)
    beat(61, clock, pings=both(one))
    ended = act(client, user, one, "end")
    assert (ended["billing_unit"], ended["billed_seconds"], ended["cost_paise"]) == ("second", 61, 1017)
    books_agree()


def test_hold_grows_then_balance_runs_out(client, monkeypatch, admin, user, clock):
    astro, astro_id = onboard(client, monkeypatch, admin)
    recharge(client, user, 10000)
    one = start(client, user, astro, astro_id)
    events = beat(7 * 60, clock, pings=both(one))
    assert detail(client, user, one)["hold_paise"] > 5000
    assert "low_balance" not in types(events)[:1]
    events += beat(5 * 60, clock, pings=both(one))
    ended = detail(client, user, one)
    assert (ended["state"], ended["end_reason"]) == ("ended", "balanceExhausted")
    assert (ended["cost_paise"], ended["billed_seconds"]) == (10000, 600)
    assert types(events).count("low_balance") == 1 and "ended" in types(events)
    assert balance(client, user) == 0 and held(one) == 0
    books_agree()


def test_top_up_keeps_the_session_going(client, monkeypatch, admin, user, clock):
    astro, astro_id = onboard(client, monkeypatch, admin)
    recharge(client, user, 10000)
    one = start(client, user, astro, astro_id)
    events = beat(9 * 60, clock, pings=both(one))
    assert "low_balance" in types(events)
    recharge(client, user, 10000)
    events = beat(5 * 60, clock, pings=both(one))
    assert detail(client, user, one)["state"] == "active" and not get_session(one).low_warned
    ended = act(client, user, one, "end")
    assert ended["cost_paise"] == 14000 and balance(client, user) == 6000
    books_agree()


def test_disconnect_pauses_billing_and_grace_ends_it(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    beat(50, clock, pings=both(one))
    presence(one, "user", False)
    presence(one, "user", False)
    assert detail(client, user, one)["state"] == "paused"
    refused(client.post(f"{API}/sessions/{one}/messages", json={"client_id": "a", "text": "hi"}, headers=astro),
            409, "sessionNotActive")  # fmt: skip
    beat(60, clock, pings=[(one, "astrologer")])
    presence(one, "user")
    assert detail(client, user, one)["state"] == "active"
    beat(5, clock, pings=both(one))
    presence(one, "astrologer", False)
    beat(130, clock, pings=[(one, "user")])
    ended = detail(client, user, one)
    assert (ended["state"], ended["end_reason"], ended["billed_seconds"]) == ("ended", "graceExpired", 60)
    assert ended["cost_paise"] == RATE
    presence(one, "user")  # a late socket changes nothing
    assert detail(client, user, one)["state"] == "ended"
    books_agree()


def test_a_silent_side_is_paused_from_when_it_was_last_seen(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    beat(30, clock, pings=both(one))
    beat(60, clock, pings=[(one, "astrologer")])
    row = get_session(one)
    assert row.state == "paused" and row.active_ms == 30_000 and not row.user_present
    assert detail(client, user, one)["cost_paise"] == RATE
    books_agree()


def test_silence_on_both_sides_while_accepted(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = request(client, user, astro_id)["id"]
    act(client, astro, one, "accept")
    presence(one, "user")
    beat(60, clock)
    assert not get_session(one).user_present and get_session(one).state == "accepted"


def test_after_a_crash_the_session_ends_at_its_last_heartbeat(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    beat(70, clock, pings=both(one))
    clock.pass_(3600)  # the server was down
    with db.session() as s:
        events = billing.run_due(s)
    ended = detail(client, user, one)
    assert (ended["end_reason"], ended["billed_seconds"], ended["cost_paise"]) == ("recovered", 120, 2000)
    assert "ended" in types(events) and held(one) == 0
    books_agree()


def test_a_failing_session_does_not_stop_the_clock(pair, monkeypatch, caplog):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)

    def boom(*a):
        raise RuntimeError("broken")

    monkeypatch.setattr(billing, "tick", boom)
    clock.pass_(3600)
    with db.session() as s:
        assert billing.run_due(s) == []
    assert detail(client, user, one)["state"] == "active"
    # a session that ended meanwhile is left alone
    monkeypatch.undo()
    monkeypatch.setattr(billing, "clock", clock)
    original = billing.locked

    def ended_meanwhile(s, session_id):
        row = original(s, session_id)
        billing.end(s, row, "userEnded", clock())
        return row

    monkeypatch.setattr(billing, "locked", ended_meanwhile)
    with db.session() as s:
        billing.run_due(s)
    assert detail(client, user, one)["state"] == "ended"


def test_tick_of_a_waiting_request_does_nothing_yet(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = request(client, user, astro_id)["id"]
    run(lambda s: billing.tick(s, billing.locked(s, one), clock()))
    assert get_session(one).state == "requested"


def test_accept_without_credit_left(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = request(client, user, astro_id)["id"]
    with db.session() as s:
        person = get_session(one).user_id
        ledger.spend(s, person, 47000, "realtime_session", "web", txn_id=new_id())
        s.commit()
    refused(client.post(f"{API}/sessions/{one}/accept", headers=astro), 409, "walletBalanceLow")
    assert detail(client, user, one)["state"] == "requested" and held(one) == 0


def test_blocking_or_suspension_ends_a_running_session(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    clock.pass_(10)
    ok(client.post(f"{API}/blocks", json={"session_id": one}, headers=astro), 201)
    assert detail(client, user, one)["end_reason"] == "blocked"
    assert client.delete(f"{API}/blocks?session_id={one}", headers=astro).status_code == 204
    two = start(client, user, astro, astro_id)
    clock.pass_(10)
    body = {"action": "suspend", "reason": "complaint"}
    ok(client.post(f"{API}/admin/astrologers/{astro_id}/decision", json=body, headers=admin))
    assert detail(client, user, two)["end_reason"] == "suspended"
    books_agree()


# -- chat, workspace, summary, review, report -----------------------------------------------------------------


def test_messages_flags_and_moderation(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)

    def send(person, client_id, text, expect=201):
        reply = client.post(f"{API}/sessions/{one}/messages", json={"client_id": client_id, "text": text},
                            headers=person)  # fmt: skip
        return ok(reply, expect)

    assert send(user, "u1", "नमस्कार")["seq"] == 1
    assert send(user, "u1", "नमस्कार")["seq"] == 1
    send(astro, "a1", "माझा नंबर ९८७६५४३२१० आहे, मोठा धोका आहे, हमी देतो")
    send(astro, "a2", "stop your medicine; pay abc@okaxis or see www.pay.example.com, mail a@b.com")
    send(user, "  ", "   ", expect=422)
    items = ok(client.get(f"{API}/sessions/{one}/messages?limit=2", headers=user))
    assert [x["seq"] for x in items["items"]] == [1, 2] and items["next_cursor"] == 2
    queue = ok(client.get(f"{API}/admin/moderation", headers=admin))["items"]
    assert {"phone", "fear", "guarantee"} <= set(queue[0]["categories"])
    assert {"medical", "payment", "link", "email"} <= set(queue[1]["categories"])
    flag = queue[0]["id"]
    assert ok(client.post(f"{API}/admin/moderation/{flag}", json={"action": "strike"}, headers=admin))["strikes"] == 1
    ok(client.post(f"{API}/admin/moderation/{flag}", json={"action": "strike"}, headers=admin))
    refused(client.post(f"{API}/admin/moderation/{flag}", json={"action": "dismiss"}, headers=admin),
            409, "alreadyProcessed")  # fmt: skip
    ok(client.post(f"{API}/admin/moderation/{queue[1]['id']}", json={"action": "strike"}, headers=admin))
    ok(client.post(f"{API}/sessions/{one}/report", json={"reason": "rude words"}, headers=user), 201)
    ok(client.post(f"{API}/sessions/{one}/report", json={"reason": "also rude"}, headers=astro), 201)
    third = ok(client.get(f"{API}/admin/moderation", headers=admin))["items"]
    for item in third:
        ok(client.post(f"{API}/admin/moderation/{item['id']}", json={"action": "strike"}, headers=admin))
    assert detail(client, user, one)["end_reason"] == "suspended"  # the third strike
    assert client.post(f"{API}/admin/moderation/x", json={"action": "dismiss"}, headers=admin).status_code == 404
    with db.session() as s:
        assert "नमस्कार" not in s.scalar(select(c.Message.body_enc).limit(1))


def test_chart_sharing_needs_consent_and_ends_with_it(pair):
    client, user, astro, astro_id, clock, admin = pair
    mine = profile(client, user)
    request(client, user, astro_id, profile_id=mine, expect=422)
    request(client, user, astro_id, profile_id="nothing", share_consent=True, expect=404)
    one = start(client, user, astro, astro_id, profile_id=mine, share_consent=True,
                questions=[{"text": "नोकरी कधी बदलावी?", "category": "career"}])  # fmt: skip
    path = f"{API}/sessions/{one}"
    shared = ok(client.get(f"{path}/workspace?lang=mr", headers=astro))
    assert shared["shared"] and shared["chart"] and shared["findings"] and shared["questions"]
    refused(client.get(f"{path}/workspace", headers=user), 403, "forbidden")
    ok(client.put(f"{path}/notes", json={"text": "private"}, headers=astro))
    ok(client.put(f"{path}/notes", json={"text": "private 2"}, headers=astro))
    assert ok(client.get(f"{path}/notes", headers=astro))["text"] == "private 2"
    refused(client.get(f"{path}/notes", headers=user), 403, "forbidden")
    refused(client.put(f"{path}/notes", json={"text": "x"}, headers=user), 403, "forbidden")
    refused(client.post(f"{path}/summary", json={"text": "early"}, headers=astro), 409, "summaryNotAllowed")
    assert client.delete(f"{path}/consent", headers=astro).status_code == 404
    assert client.delete(f"{path}/consent", headers=user).status_code == 204
    assert ok(client.get(f"{path}/workspace", headers=astro))["shared"] is False
    clock.pass_(30)
    act(client, user, one, "end")
    ok(client.post(f"{path}/summary", json={"text": "थोडक्यात: संयम ठेवा."}, headers=astro), 201)
    ok(client.post(f"{path}/summary", json={"text": "थोडक्यात."}, headers=astro), 201)
    refused(client.post(f"{path}/summary", json={"text": "x"}, headers=user), 403, "forbidden")
    assert detail(client, user, one)["summary"] == "थोडक्यात."
    clock.pass_(2 * 86400)
    refused(client.get(f"{path}/workspace", headers=astro), 403, "forbidden")
    refused(client.post(f"{path}/summary", json={"text": "late"}, headers=astro), 409, "summaryNotAllowed")
    two = request(client, user, astro_id)["id"]
    refused(client.get(f"{API}/sessions/{two}/workspace", headers=astro), 403, "forbidden")


def test_workspace_of_a_deleted_profile(pair):
    client, user, astro, astro_id, clock, admin = pair
    mine = profile(client, user)
    one = start(client, user, astro, astro_id, profile_id=mine, share_consent=True)
    assert client.delete(f"{API}/profiles/{mine}", headers=user).status_code in (200, 204)
    assert ok(client.get(f"{API}/sessions/{one}/workspace", headers=astro))["shared"] is False


def waiting(client, user, astro_id, **body):
    return f"{API}/sessions/{request(client, user, astro_id, **body)['id']}"


def test_preview_before_accept_needs_consent_and_hides_identity(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    mine = profile(client, user)
    with db.session() as s:
        data = security.decrypt(s.get(db.Profile, mine).data_enc)
    name, place = data["name"], data["birth"].get("place_name", "")
    asked = [{"text": f"{name} 9800000000 a@b.com 15/08/1990 ०५:३० नोकरी कधी बदलावी?", "category": "career"}]
    share = {"profile_id": mine, "share_consent": True, "questions": asked}
    refused(client.post(f"{API}/sessions", json={"astrologer_id": astro_id, "platform": "web",
            "preview_consent": "1"}, headers={**user, **key()}), 422, "previewNoticeOutdated")  # fmt: skip

    path = waiting(client, user, astro_id, **share)  # no preview consent: nothing is shown
    assert ok(client.get(f"{path}/preview", headers=astro)) == {"shared": False, "questions": [], "summary": None}
    refused(client.get(f"{path}/workspace", headers=astro), 403, "forbidden")
    ok(client.post(f"{path}/end", headers=user))

    path = waiting(client, user, astro_id, preview_consent="2", **share)
    seen = ok(client.get(f"{path}/preview", headers=astro))
    assert set(seen) == {"shared", "questions", "summary"}
    assert set(seen["summary"]) == {"lagna_sign", "moon_sign", "nakshatra", "pada", "dasha", "near_border",
                                    "time_unknown"}  # fmt: skip
    assert "नोकरी कधी बदलावी?" in seen["questions"][0]["text"]
    text = json.dumps(seen, ensure_ascii=False)
    for secret in (name.split()[0], "9800000000", "a@b.com", "1990", "०५:३०", place.split(",")[0] or "9800000000"):
        assert secret not in text
    assert detail(client, user, path.rsplit("/", 1)[1])["preview_shared"] is True
    with db.session() as s:
        row = s.get(c.SessionPreviewConsent, path.rsplit("/", 1)[1])
        assert (row.version, row.given_at, row.withdrawn_at) == ("2", clock.at, None)

    refused(client.get(f"{path}/preview", headers=user), 403, "forbidden")
    other, _ = onboard(client, monkeypatch, admin, "other@example.com")
    assert client.get(f"{path}/preview", headers=other).status_code == 404
    assert client.delete(f"{path}/preview-consent", headers=astro).status_code == 404
    assert client.delete(f"{path}/preview-consent", headers=user).status_code == 204
    assert ok(client.get(f"{path}/preview", headers=astro))["questions"] == []
    assert detail(client, user, path.rsplit("/", 1)[1])["preview_shared"] is False


@pytest.mark.parametrize("secret", [
    "23 March 1989", "२३ मार्च १९८९", "23 मार्च", "March 23rd, 1989", "7.45 am", "७.४५", "07:45", "7 वाजता", "7 बजे",
    "1989", "१९८९", "@sneha_p", "x@y.co", "9800000000", "23-03-89",
])  # fmt: skip
def test_mask_hides_dates_times_years_and_handles(secret):
    masked = preview.mask(f"ask {secret} now")
    assert "•••" in masked and secret not in masked, masked


@pytest.mark.parametrize("text", ["मेरी शादी कब होगी?", "नौकरी में बदलाव", "When may I marry?", "मेहनत का फल"])
def test_mask_leaves_ordinary_words_that_look_like_months(text):
    assert preview.mask(text) == text


@pytest.mark.parametrize("secret", ["15 मे", "3 May 1990", "मई 1990"])
def test_mask_still_hides_ambiguous_months_next_to_a_day_or_year(secret):
    masked = preview.mask(f"ask {secret} now")
    assert "•••" in masked and secret not in masked, masked


@pytest.mark.parametrize("text", ["my name is Rahul Deshmukh", "माझे नाव स्नेहा पाटील", "मेरा नाम राहुल", "I am Sneha"])
def test_an_introduction_shows_only_the_category(text):
    assert preview.question(text, "career", ())["text"] is None


def test_mask_short_names_on_word_boundaries_only():
    assert preview.mask("Om asked about home", ("Om",)) == "••• asked about home"
    assert preview.mask("ओम। नोकरी", ("ओम",)) == "•••। नोकरी"
    assert preview.mask("अनिताला नोकरी", ("अनिता",)) == "•••ला नोकरी"  # long names are hidden inside words too


@pytest.mark.parametrize("text", ["मी साडेसात वाजता जन्मलो, नोकरी?", "I was born at seven thirty. Job?",
                                  "सकाळी पावणे आठ, काय होईल?", "Is flat 42 lucky?"])  # fmt: skip
def test_a_doubtful_question_shows_only_its_category(text):
    assert preview.question(text, "career", ()) == {"category": "career", "text": None}


def test_preview_hides_every_profile_name_without_chart_consent(pair):
    client, user, astro, astro_id, clock, admin = pair
    profile(client, user)
    with db.session() as s:
        data = security.decrypt(s.scalar(select(db.Profile)).data_enc)
    first, place = data["name"].split()[0], data["birth"]["place_name"].split(",")[0]
    asked = [{"text": f"{first} from {place}: job?", "category": "career"}]
    path = waiting(client, user, astro_id, preview_consent="2", questions=asked)  # no chart shared
    shown = ok(client.get(f"{path}/preview", headers=astro))["questions"][0]["text"]
    assert shown and first not in shown and place not in shown
    assert count(m.AuditLog, m.AuditLog.action == "preview_read") == 1


def test_preview_question_only_and_chart_consent_withdrawn(pair):
    client, user, astro, astro_id, clock, admin = pair
    asked = [{"text": "Should I change jobs?", "category": "career"}]
    path = waiting(client, user, astro_id, preview_consent="2", questions=asked)
    seen = ok(client.get(f"{path}/preview", headers=astro))
    assert (seen["questions"], seen["summary"]) == ([{"category": "career", "text": "Should I change jobs?"}], None)
    ok(client.post(f"{path}/end", headers=user))
    path = waiting(client, user, astro_id, preview_consent="2", profile_id=profile(client, user),
                   share_consent=True)  # fmt: skip
    assert client.delete(f"{path}/consent", headers=user).status_code == 204
    assert ok(client.get(f"{path}/preview", headers=astro))["summary"] is None


@pytest.mark.parametrize("how", ["accept", "decline", "cancel", "expiry", "late", "block", "suspension"])
def test_preview_access_ends(pair, how):
    client, user, astro, astro_id, clock, admin = pair
    path = waiting(client, user, astro_id, preview_consent="2",
                   questions=[{"text": "Should I change jobs?", "category": "career"}])  # fmt: skip
    session_id = path.rsplit("/", 1)[1]
    assert ok(client.get(f"{path}/preview", headers=astro))["shared"]
    if how in ("accept", "decline"):
        act(client, astro, session_id, how)
    elif how == "cancel":
        act(client, user, session_id, "end")
    elif how in ("expiry", "late"):
        clock.pass_(3600)
        if how == "expiry":
            run(lambda s: billing.run_due(s))
    elif how == "block":
        ok(client.post(f"{API}/blocks", json={"session_id": session_id}, headers=user), 201)
    else:
        ok(client.post(f"{API}/admin/astrologers/{astro_id}/decision",
                       json={"action": "suspend", "reason": "complaints"}, headers=admin))  # fmt: skip
    assert client.get(f"{path}/preview", headers=astro).status_code == 403
    if how in ("block", "suspension"):
        with db.session() as s:
            assert s.get(c.SessionPreviewConsent, session_id).withdrawn_at is not None


def test_preview_consent_is_exported_and_deleted(pair):
    client, user, astro, astro_id, clock, admin = pair
    path = waiting(client, user, astro_id, preview_consent="2")
    ok(client.post(f"{path}/end", headers=user))
    with db.session() as s:
        row = s.get(c.SessionPreviewConsent, path.rsplit("/", 1)[1])
        archive = zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, row.user_id)))
        exported = json.loads(archive.read("data.json"))["session_preview_consents"]
        assert exported[0]["version"] == "2" and exported[0]["given_at"]
        privacy.delete_account(s, s.get(db.User, row.user_id))
        kept = s.scalars(select(c.SessionPreviewConsent)).one()  # the proof stays for the retention period
        assert kept.profile_id is None and kept.withdrawn_at is not None


def test_reviews_once_after_a_paid_session_moderated_one_reply(pair):
    client, user, astro, astro_id, clock, admin = pair
    free = request(client, user, astro_id)["id"]
    act(client, user, free, "end")
    refused(client.post(f"{API}/sessions/{free}/review", json={"stars": 5}, headers=user), 409, "reviewNotAllowed")
    one = start(client, user, astro, astro_id)
    clock.pass_(10)
    act(client, user, one, "end")
    path = f"{API}/sessions/{one}/review"
    refused(client.post(path, json={"stars": 5}, headers=astro), 409, "reviewNotAllowed")
    made = ok(client.post(path, json={"stars": 4, "text": "छान मार्गदर्शन"}, headers=user), 201)
    refused(client.post(path, json={"stars": 1}, headers=user), 409, "alreadyReviewed")
    reply = f"{API}/reviews/{made['id']}/reply"
    assert client.post(reply, json={"text": "धन्यवाद"}, headers=astro).status_code == 404
    assert ok(client.get(f"{API}/admin/reviews", headers=admin))["items"][0]["stars"] == 4
    target = f"{API}/admin/reviews/{made['id']}"
    ok(client.post(target, json={"action": "publish"}, headers=admin))
    ok(client.post(target, json={"action": "publish"}, headers=admin))
    card = ok(client.get(f"{API}/astrologers/{astro_id}", headers=user))
    assert (card["rating"], card["rating_count"], card["reviews"][0]["stars"]) == (4.0, 1, 4)
    refused(client.post(reply, json={"text": "call me on whatsapp"}, headers=astro), 422, "contentNotAllowed")
    ok(client.post(reply, json={"text": "धन्यवाद"}, headers=astro))
    refused(client.post(reply, json={"text": "धन्यवाद"}, headers=astro), 409, "alreadyReplied")
    ok(client.post(target, json={"action": "reject"}, headers=admin))
    assert ok(client.get(f"{API}/astrologers/{astro_id}", headers=user))["rating"] is None
    assert client.post(f"{API}/admin/reviews/x", json={"action": "reject"}, headers=admin).status_code == 404


# -- disputes and payouts -------------------------------------------------------------------------------------


def paid_session(client, user, astro, astro_id, clock, seconds=150):
    one = start(client, user, astro, astro_id)
    beat(seconds, clock, pings=both(one))
    act(client, user, one, "end")
    return one


def dispute(client, user, session_id, expect=201):
    reply = client.post(f"{API}/sessions/{session_id}/dispute", json={"reason": "no answers"}, headers=user)
    return ok(reply, expect)


def resolve(client, staff, dispute_id, amount, expect=200, headers=None):
    reply = client.post(f"{API}/admin/disputes/{dispute_id}/resolve", json={"refund_paise": amount, "note": "checked"},
                        headers={**staff, **(headers or key())})  # fmt: skip
    return ok(reply, expect)


def test_dispute_refunds_to_the_wallet_and_reverses_earnings(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    one = paid_session(client, user, astro, astro_id, clock)  # 3 minutes
    made = dispute(client, user, one)
    assert dispute(client, user, one)["id"] == made["id"]
    assert detail(client, user, one)["state"] == "disputed"
    assert ok(client.get(f"{API}/admin/disputes", headers=admin))["items"][0]["reason"] == "no answers"
    transcript = ok(client.get(f"{API}/admin/disputes/{made['id']}/transcript", headers=admin))
    assert transcript["cost_paise"] == 3000
    assert client.get(f"{API}/admin/disputes/x/transcript", headers=admin).status_code == 404
    support = sign_in(client, monkeypatch, "help@example.com")
    with db.session() as s:
        s.add(db.UserRole(user_id=uid(client, support), role="support"))
        s.commit()
    support = sign_in(client, monkeypatch, "help@example.com")
    resolve(client, support, made["id"], 100, expect=403)
    resolve(client, admin, made["id"], 3001, expect=409)
    assert resolve(client, admin, made["id"], 1000, headers={"Idempotency-Key": "once-only"})["status"] == "refunded"
    resolve(client, admin, made["id"], 1000, headers={"Idempotency-Key": "once-only"})
    resolve(client, admin, made["id"], 1000, expect=409)
    after = detail(client, user, one)
    assert (after["state"], after["refunded_paise"]) == ("resolved", 1000)
    assert balance(client, user) == 48000
    assert (account("astro_payable"), account("revenue"), account("session_hold")) == (1400, 600, 0)
    books_agree()
    two = paid_session(client, user, astro, astro_id, clock, seconds=10)
    other = dispute(client, user, two)
    assert resolve(client, support, other["id"], 0)["status"] == "rejected"
    dispute(client, user, two)  # the same, already decided
    books_agree()


def test_dispute_window_and_who_may_not(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = paid_session(client, user, astro, astro_id, clock, seconds=10)
    assert client.post(f"{API}/sessions/{one}/dispute", json={"reason": "why"}, headers=astro).status_code == 403
    free = request(client, user, astro_id)["id"]
    act(client, user, free, "end")
    dispute(client, user, free, expect=409)
    clock.pass_(4 * 86400)
    dispute(client, user, one, expect=409)
    two = paid_session(client, user, astro, astro_id, clock, seconds=10)
    made = dispute(client, user, two)
    with db.session() as s:
        row = s.get(c.ConsultSession, two)
        d = s.get(c.Dispute, made["id"])
        for actor in (row.user_id, s.get(c.Astrologer, astro_id).user_id):
            with pytest.raises(HTTPException, match="notYourself"):
                earnings.resolve_dispute(s, row, d, 10, actor, clock())
        # a client who is gone is not notified
        row.user_id = new_id()
        earnings.resolve_dispute(s, row, d, 0, "someone", clock())
        s.rollback()
    assert client.post(f"{API}/admin/disputes/x/resolve", json={"refund_paise": 0, "note": "none"},
                       headers={**admin, **key()}).status_code == 404  # fmt: skip


def test_commission_by_category_and_default(pair):
    client, user, astro, astro_id, clock, admin = pair
    body = {"key": "commission_by_skill_bps", "value": {"kp": 1000}}
    ok(client.put(f"{API}/admin/consult/settings", json=body, headers=admin))
    paid_session(client, user, astro, astro_id, clock, seconds=10)
    ok(client.put(f"{API}/admin/astrologers/{astro_id}/commission", json={"commission_bps": 0}, headers=admin))
    paid_session(client, user, astro, astro_id, clock, seconds=10)
    with db.session() as s:
        assert [e.commission_paise for e in s.scalars(select(c.Earning).order_by(c.Earning.created_at))] == [100, 0]
    books_agree()
    for bad in ({"key": "billing_unit", "value": "hour"}, {"key": "min_minutes", "value": "5"},
                {"key": "payout", "value": {}}, {"key": "min_minutes", "value": -1}):  # fmt: skip
        refused(client.put(f"{API}/admin/consult/settings", json=bad, headers=admin), 422, "badSetting")


def settings(client, admin, **payout):
    value = {"every_days": 7, "min_paise": 100, "auto_release": False, "tds_bps": 100, "tcs_bps": 0} | payout
    ok(client.put(f"{API}/admin/consult/settings", json={"key": "payout", "value": value}, headers=admin))


def make_payouts(client, admin):
    return ok(client.post(f"{API}/admin/payouts/run", headers={**admin, **key()}), 201)["payout_ids"]


def payout_action(client, staff, payout_id, action, expect=200):
    reply = client.post(f"{API}/admin/payouts/{payout_id}/{action}", headers={**staff, **key()})
    return ok(reply, expect)


def test_payout_after_the_window_with_tax_release_and_reversal(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin)
    paid_session(client, user, astro, astro_id, clock)  # 2100 to the astrologer
    assert make_payouts(client, admin) == []  # still inside the dispute window
    disputed = paid_session(client, user, astro, astro_id, clock, seconds=10)
    dispute(client, user, disputed)
    clock.pass_(4 * 86400)
    (payout_id,) = make_payouts(client, admin)
    assert make_payouts(client, admin) == []
    view = ok(client.get(f"{API}/admin/payouts?status=pending", headers=admin))["items"][0]
    assert (view["amount_paise"], view["tds_paise"]) == (2100, 21)
    sent = payout_action(client, admin, payout_id, "release")
    assert sent["status"] == "paid" and payout_action(client, admin, payout_id, "release")["status"] == "paid"
    assert account("tax_withheld") == 21 and account("astro_payable") == 700
    month = ok(client.get(f"{API}/astrologer/statements?month=2026-12", headers=astro))
    assert month["totals"]["net_paise"] == 2800
    mine = ok(client.get(f"{API}/astrologer/earnings?limit=1", headers=astro))
    assert mine["payouts"][0]["status"] == "paid" and mine["next_cursor"]
    assert ok(client.get(f"{API}/astrologer/earnings?limit=1&cursor={mine['next_cursor']}", headers=astro))["items"]
    books_agree()
    assert payout_action(client, admin, payout_id, "reverse")["status"] == "reversed"
    assert payout_action(client, admin, payout_id, "reverse")["status"] == "reversed"
    payout_action(client, admin, payout_id, "release", expect=409)
    assert account("tax_withheld") == 0 and account("astro_payable") == 2800
    books_agree()
    (again,) = make_payouts(client, admin)
    assert payout_action(client, admin, again, "reverse")["status"] == "reversed"  # never sent: only cancelled
    books_agree()
    payout_action(client, admin, "nothing", "release", expect=404)
    with db.session() as s, pytest.raises(HTTPException, match="not found"):
        earnings.release_payout(s, "nothing")


def test_payout_failures(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin)
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    (first,) = make_payouts(client, admin)

    def fail(error):
        def transfer(*a):
            raise error

        monkeypatch.setattr(gateway.Razorpay, "transfer", transfer)

    fail(OSError("lost"))
    assert payout_action(client, admin, first, "release")["status"] == "processing"
    payout_action(client, admin, first, "reverse", expect=409)
    with db.session() as s:
        assert "payoutStuck" not in [code for code, _ in earnings.problems(s, billing.clock())]
    with db.session() as s:
        s.execute(update(c.Payout).values(created_at=db.now() - timedelta(days=2)))
        s.commit()
        assert "payoutStuck" in [code for code, _ in earnings.problems(s)]
    fail(gateway.Rejected("400"))
    later = db.now() + timedelta(minutes=6)
    monkeypatch.setattr(earnings, "now", lambda: later)
    assert payout_action(client, admin, first, "release")["status"] == "failed"
    books_agree()
    monkeypatch.undo()
    monkeypatch.setattr(billing, "clock", clock)
    (second,) = make_payouts(client, admin)

    def not_back(*a):
        raise OSError("down")

    payout_action(client, admin, second, "release")
    monkeypatch.setattr(gateway.Razorpay, "reverse_transfer", not_back)
    payout_action(client, admin, second, "reverse", expect=503)
    books_agree()


def test_payout_answers_that_arrive_after_someone_else_decided(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin)
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    (first,) = make_payouts(client, admin)

    def meanwhile(result):
        def transfer(*a):
            with db.session() as s:
                s.get(c.Payout, first).status = "paid"
                s.commit()
            if result:
                raise result
            return "trf_x", "processed"

        monkeypatch.setattr(gateway.Razorpay, "transfer", transfer)

    for result in (gateway.Rejected("400"), None):
        meanwhile(result)
        with db.session() as s:
            s.get(c.Payout, first).status = "processing"
            s.commit()
        assert payout_action(client, admin, first, "release")["status"] == "paid"
    assert account("gateway") == -50000


def test_payout_needs_approval_gateway_and_is_not_for_oneself(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, min_paise=100_000)
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    assert make_payouts(client, admin) == []  # below the minimum
    settings(client, admin)
    (first,) = make_payouts(client, admin)
    with db.session() as s:
        s.get(c.Astrologer, astro_id).status = "suspended"
        s.commit()
    payout_action(client, admin, first, "release", expect=409)
    with db.session() as s:
        s.get(c.Astrologer, astro_id).status = "approved"
        s.commit()
    monkeypatch.setenv("PAYMENT_GATEWAY", "")
    from backend.app import config

    config.get_settings.cache_clear()
    payout_action(client, admin, first, "release", expect=503)
    with db.session() as s:
        s.get(c.Payout, first).user_id = uid(client, admin)
        s.commit()
    refused(client.post(f"{API}/admin/payouts/{first}/release", headers={**admin, **key()}), 403, "notYourself")


def test_scheduled_payouts(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin)
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    with db.session() as s:
        earnings.scheduled(s, clock())
        earnings.scheduled(s, clock())  # not before the next period
    assert count(c.Payout, c.Payout.status == "pending") == 1
    settings(client, admin, auto_release=True)
    with db.session() as s:
        s.get(c.Astrologer, astro_id).status = "suspended"
        s.commit()
        earnings.scheduled(s, clock())  # refused, logged, left pending
    assert count(c.Payout, c.Payout.status == "pending") == 1
    with db.session() as s:
        s.get(c.Astrologer, astro_id).status = "approved"
        s.commit()
        earnings.scheduled(s, clock())
    assert count(c.Payout, c.Payout.status == "paid") == 1
    books_agree()


def test_reconciliation_reports_a_session_that_does_not_add_up(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = paid_session(client, user, astro, astro_id, clock, seconds=10)
    running = start(client, user, astro, astro_id)
    books_agree()
    with db.session() as s:
        s.execute(update(c.ConsultSession).where(c.ConsultSession.id == running).values(hold_paise=1))
        s.execute(update(c.ConsultSession).where(c.ConsultSession.id == one).values(cost_paise=999))
        s.execute(update(c.Earning).values(reversed_paise=5))
        ledger.post(s, [(ledger.system_account(s, "session_hold"), 5), (ledger.system_account(s, "revenue"), -5)],
                    "hold", txn_id=new_id())  # fmt: skip
        s.commit()
        codes = [code for code, _ in reconcile._problems(s, db.now())]
    assert codes.count("sessionHoldMismatch") == 2
    assert {"sessionEarningMismatch", "earningsMismatch"} <= set(codes)


# -- retention and deletion -----------------------------------------------------------------------------------


def test_transcripts_are_deleted_after_retention_but_not_in_a_dispute(pair):
    client, user, astro, astro_id, clock, admin = pair
    sessions = []
    for _ in range(2):
        one = start(client, user, astro, astro_id)
        ok(client.post(f"{API}/sessions/{one}/messages", json={"client_id": "a", "text": "hi"}, headers=user), 201)
        clock.pass_(10)
        act(client, user, one, "end")
        sessions.append(one)
    dispute(client, user, sessions[1])
    with db.session() as s:
        retention.purge(s, clock() + timedelta(days=100))
    assert count(c.Message, c.Message.session_id == sessions[0]) == 0
    assert count(c.Message, c.Message.session_id == sessions[1]) == 1


def test_account_deletion_waits_and_anonymises(pair):
    client, user, astro, astro_id, clock, admin = pair
    mine, theirs = uid(client, user), uid(client, astro)

    def blocker(person):
        with db.session() as s:
            return privacy.blocker(s, s.get(db.User, person))

    one = start(client, user, astro, astro_id)
    assert (blocker(mine), blocker(theirs)) == ("walletBalance", "sessionOpen")
    ok(client.put(f"{API}/sessions/{one}/notes", json={"text": "n"}, headers=astro))
    ok(client.post(f"{API}/sessions/{one}/messages", json={"client_id": "a", "text": "hi"}, headers=user), 201)
    clock.pass_(10)
    act(client, user, one, "end")
    made = dispute(client, user, one)
    assert blocker(theirs) == "disputeOpen"
    resolve(client, admin, made["id"], 0)
    assert blocker(theirs) == "earningsPending"
    ok(client.post(f"{API}/blocks", json={"astrologer_id": astro_id}, headers=user), 201)
    with db.session() as s:
        privacy.build_zip(s, mine)
        privacy.build_zip(s, theirs)
        privacy.delete_account(s, s.get(db.User, mine))
    assert count(c.ConsultSession, c.ConsultSession.user_id == mine) == 0
    assert count(c.AstrologerNote) == 0 and count(c.Block) == 0 and count(c.Message) == 1
    with db.session() as s:
        s.execute(update(c.Earning).values(paid_paise=c.Earning.net_paise))
        s.commit()
        privacy.delete_account(s, s.get(db.User, theirs))
        row = s.get(c.Astrologer, astro_id)
        assert (row.status, row.display_name, row.linked_account_id) == ("suspended", "", None)


def test_the_worker_runs_the_clock(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    one = request(client, user, astro_id)["id"]
    clock.pass_(3600)
    stop = threading.Event()
    monkeypatch.setattr(stop, "wait", lambda seconds: stop.set())
    worker.run_forever(stop, 0)
    assert get_session(one).state == "expired"
    ticker.once()


# -- the WebSocket --------------------------------------------------------------------------------------------


def token(headers):
    return headers["Authorization"].removeprefix("Bearer ")


SOCKETS = []


@pytest.fixture
def sockets(pair):
    yield
    while SOCKETS:
        SOCKETS.pop().__exit__(None, None, None)


def open_socket(client, headers, session_id, last_seq=0):
    socket = client.websocket_connect(f"{API}/realtime/sessions/{session_id}").__enter__()
    SOCKETS.append(socket)
    socket.send_json({"type": "auth", "token": token(headers), "last_seq": last_seq})
    return socket


def read(socket, kind):
    for _ in range(50):
        message = socket.receive_json()
        if message["type"] == kind:
            return message
    raise AssertionError(kind)  # pragma: no cover


def test_websocket_auth_messages_receipts_and_resume(pair, sockets):
    client, user, astro, astro_id, clock, admin = pair
    one = request(client, user, astro_id)["id"]
    for first, code in (({"token": "nonsense"}, 4401), ({"nothing": 1}, 4400), ({"token": token(admin)}, 4404)):
        with client.websocket_connect(f"{API}/realtime/sessions/{one}") as socket:
            socket.send_json(first)
            with pytest.raises(WebSocketDisconnect) as closed:
                socket.receive_json()
            assert closed.value.code == code
    mine = open_socket(client, user, one)
    assert read(mine, "state")["state"] == "requested"
    theirs = open_socket(client, astro, one)
    read(theirs, "state")
    act(client, astro, one, "accept")
    assert read(mine, "state")["state"] == "accepted" and read(mine, "state")["state"] == "active"
    mine.send_json({"type": "message", "client_id": "c1", "text": "प्रश्न आहे"})
    assert read(mine, "ack")["seq"] == 1
    assert read(theirs, "message")["text"] == "प्रश्न आहे"
    theirs.send_json({"type": "delivered", "seq": 1})
    assert read(mine, "delivered")["seq"] == 1
    theirs.send_json({"type": "read", "seq": 1})
    assert read(mine, "read")["seq"] == 1
    theirs.send_json({"type": "typing"})
    assert read(mine, "typing")["from"] == "astrologer"
    mine.send_json({"type": "ping"})
    read(mine, "pong")
    for bad in ('{"type":"message"}', '{"type":"read","seq":"x"}', '{"type":"other"}', "[1]", "not json"):
        mine.send_text(bad)
        assert read(mine, "error")["code"] == "badMessage"
    second = open_socket(client, user, one)  # two devices: closing one keeps the session running
    read(second, "state")
    second.close()
    mine.close()
    assert read(theirs, "state")["state"] == "paused"
    theirs.send_json({"type": "ping"})
    read(theirs, "pong")
    again = open_socket(client, user, one, last_seq=0)
    assert read(again, "state")["state"] == "active"
    assert read(again, "message")["seq"] == 1
    clock.pass_(5)
    ticker.once()
    assert read(again, "tick")["cost_paise"] == RATE
    again.send_text("x" * 20000)
    with pytest.raises(WebSocketDisconnect):
        while True:
            again.receive_json()
    third = open_socket(client, user, one)
    read(third, "state")
    act(client, user, one, "end")
    assert read(third, "ended")["cost_paise"] == RATE
    assert close_code(third) == close_code(theirs) == 1000
    late = open_socket(client, user, one)  # a finished session: its state and history, then closed
    assert read(late, "state")["state"] == "ended" and close_code(late) == 1000


def close_code(socket):
    with pytest.raises(WebSocketDisconnect) as closed:
        while True:
            socket.receive_json()
    return closed.value.code


def test_websocket_closed_before_auth(pair):
    client, user, astro, astro_id, clock, admin = pair
    with client.websocket_connect(f"{API}/realtime/sessions/x") as socket:
        socket.close()


def test_bus_in_process_and_redis(caplog):
    local, seen = bus.InProcessBus(), []

    def boom(message):
        raise RuntimeError("gone")

    leave_boom = local.subscribe("a", boom)
    leave = local.subscribe("a", seen.append)
    local.publish("a", {"n": 1})
    leave_boom()
    leave()
    leave()
    local.publish("a", {"n": 2})
    assert seen == [{"n": 1}]
    local.close()

    class Thread:
        stopped = False

        def stop(self):
            self.stopped = True

    class PubSub:
        def psubscribe(self, **handlers):
            self.handler = handlers["consult:*"]

        def run_in_thread(self, **kwargs):
            return Thread()

        def close(self):
            pass

    class Redis:
        def pubsub(self, **kwargs):
            self.ps = PubSub()
            return self.ps

        def publish(self, channel, data):
            self.ps.handler({"channel": channel.encode(), "data": data})

    shared, seen = bus.RedisBus(Redis()), []
    shared.subscribe("a", seen.append)
    shared.publish("a", {"n": 3})
    shared._receive({"channel": "consult:a", "data": json.dumps({"n": 4})})
    shared.close()
    assert seen == [{"n": 3}, {"n": 4}]


def test_moderation_lists_leave_ordinary_words_alone():
    assert moderation.flags("आज शनी तुमच्या दशम स्थानात आहे, संयम ठेवा. 12 मार्च 2027") == []
    assert moderation.flags("माझा नंबर ९८७६-५४३-२१०") == ["contact", "phone"]


# -- concurrency (PostgreSQL) ---------------------------------------------------------------------------------


def together(count_, work):
    results, barrier = [None] * count_, threading.Barrier(count_)

    def one(i):
        barrier.wait()
        try:
            results[i] = work(i)
        except Exception as error:
            results[i] = error

    threads = [threading.Thread(target=one, args=(i,)) for i in range(count_)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(30)
    return results


@needs_pg
def test_concurrent_requests_accepts_and_ends(pair):
    client, user, astro, astro_id, clock, admin = pair
    same = {**user, **key()}
    body = {"astrologer_id": astro_id, "platform": "web"}
    replies = together(4, lambda i: client.post(f"{API}/sessions", json=body, headers=same))
    assert {r.status_code for r in replies} == {201} and count(c.ConsultSession) == 1
    one = replies[0].json()["id"]
    replies = together(4, lambda i: client.post(f"{API}/sessions", json=body, headers={**user, **key()}))
    assert {r.status_code for r in replies} == {409}
    replies = together(4, lambda i: client.post(f"{API}/sessions/{one}/accept", headers=astro))
    assert {r.status_code for r in replies} == {200} and held(one) == 5 * RATE
    together(2, lambda i: presence(one, ("user", "astrologer")[i]))
    assert get_session(one).state == "active"
    texts = together(6, lambda i: client.post(f"{API}/sessions/{one}/messages",
                                              json={"client_id": f"m{i % 3}", "text": "hi"}, headers=user))  # fmt: skip
    assert sorted({r.json()["seq"] for r in texts}) == [1, 2, 3]
    clock.pass_(15)
    together(6, lambda i: client.post(f"{API}/sessions/{one}/end", headers=(user, astro)[i % 2]))
    assert balance(client, user) == 49000 and count(c.Earning) == 1
    books_agree()


@needs_pg
def test_concurrent_disputes_resolution_and_payout_release(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin)
    one = paid_session(client, user, astro, astro_id, clock)
    made = together(4, lambda i: client.post(f"{API}/sessions/{one}/dispute", json={"reason": "why"}, headers=user))
    assert {r.status_code for r in made} == {201} and count(c.Dispute) == 1
    dispute_id = made[0].json()["id"]
    replies = together(4, lambda i: client.post(f"{API}/admin/disputes/{dispute_id}/resolve",
                                                json={"refund_paise": 1000, "note": "fine"},
                                                headers={**admin, **key()}))  # fmt: skip
    assert sorted(r.status_code for r in replies) == [200, 409, 409, 409]
    assert balance(client, user) == 48000
    clock.pass_(4 * 86400)
    together(4, lambda i: client.post(f"{API}/admin/payouts/run", headers={**admin, **key()}))
    assert count(c.Payout) == 1
    with db.session() as s:
        payout_id = s.scalar(select(c.Payout.id))
    together(4, lambda i: client.post(f"{API}/admin/payouts/{payout_id}/release", headers={**admin, **key()}))
    assert account("astro_payable") == 0
    books_agree()


@needs_pg
def test_many_sessions_at_once_keep_the_books(client, monkeypatch, admin, clock):
    people, pairs = [], []
    for i in range(8):
        security.limiter.clear()
        astro, astro_id = onboard(client, monkeypatch, admin, f"a{i}@example.com")
        person = sign_in(client, monkeypatch, f"u{i}@example.com")
        recharge(client, person, 10000)
        pairs.append(start(client, person, astro, astro_id))
        people.append(person)
    beat(200, clock, pings=[p for one in pairs for p in both(one)])
    together(8, lambda i: client.post(f"{API}/sessions/{pairs[i]}/end", headers=people[i]))
    assert account("session_hold") == 0 and account("astro_payable") + account("revenue") == 8 * 4000
    books_agree()
    assert alerts() == set()


def test_openapi_of_module_e_is_current():
    saved = (gen_openapi.PATH_E).read_text(encoding="utf-8")
    assert saved == gen_openapi.document_e(), "run python -m backend.tools.gen_openapi"


def test_the_clock_is_the_servers():
    assert abs(billing.clock() - db.now()) < timedelta(seconds=5)


def test_refund_goes_back_to_the_lot_used_last(pair):
    client, user, astro, astro_id, clock, admin = pair
    body = {"user_id": uid(client, user), "amount_paise": 1000, "reason": "goodwill"}
    ok(client.post(f"{API}/admin/adjustments", json=body, headers={**admin, **key()}), 201)
    one = paid_session(client, user, astro, astro_id, clock)  # 1000 promo credit and 2000 paid
    made = dispute(client, user, one)
    resolve(client, admin, made["id"], 500)
    with db.session() as s:
        left = {lot.promo: lot.remaining_paise for lot in s.scalars(select(m.CreditLot))}
    assert left == {True: 0, False: 48500}
    books_agree()


def test_reconciliation_ignores_a_hold_that_nets_to_nothing(client):
    with db.session() as s:
        ref = new_id()
        for sign in (1, -1):
            ledger.post(s, [(ledger.system_account(s, "session_hold"), 5 * sign),
                            (ledger.system_account(s, "revenue"), -5 * sign)], "hold", txn_id=ref)  # fmt: skip
        assert list(earnings.problems(s)) == []


# -- regressions from the independent review ------------------------------------------------------------------


def say(client, person, session_id, client_id, expect=201):
    reply = client.post(f"{API}/sessions/{session_id}/messages", json={"client_id": client_id, "text": "बोला"},
                        headers=person)  # fmt: skip
    return ok(reply, expect)


def test_messages_count_as_life_and_are_never_given_free(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    for n in range(6):  # neither side pings; both only write
        beat(20, clock, step=10)
        say(client, user, one, f"u{n}")
        say(client, astro, one, f"a{n}")
    assert detail(client, user, one)["state"] == "active"
    ended = act(client, user, one, "end")
    assert ended["billed_seconds"] == 120


@pytest.mark.parametrize("noticed_by", ["clock", "alone", "frame"])
def test_going_quiet_again_and_again_ends_the_session(pair, noticed_by):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    for n in range(3):
        presence(one, "user")  # one sign of life, then silence while the astrologer writes
        presence(one, "astrologer")
        beat(25, clock, step=5, pings=[(one, "astrologer")])
        say(client, astro, one, f"a{n}")
        if noticed_by == "clock":
            beat(30, clock, step=10, pings=[(one, "astrologer")])
        elif noticed_by == "alone":  # the clock finds it, with no frame just before
            clock.pass_(20)
            with db.session() as s:
                s.execute(update(c.ConsultSession).values(astrologer_seen_at=clock(), heartbeat_at=clock()))
                s.commit()
                billing.run_due(s)
        else:
            clock.pass_(30)
            with db.session() as s:
                s.execute(update(c.ConsultSession).values(astrologer_seen_at=clock(), heartbeat_at=clock()))
                s.commit()
            presence(one, "astrologer")
        assert detail(client, user, one)["state"] == ("paused" if n < 2 else "ended")
    assert detail(client, user, one)["end_reason"] == "graceExpired"
    assert detail(client, user, one)["cost_paise"] == 0  # nothing is charged for time a side was away
    say(client, astro, one, "more", expect=409)
    books_agree()


@pytest.mark.parametrize("who", ["end", "disconnect", "tick"])
def test_end_disconnect_and_tick_bill_to_the_same_instant(pair, who):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    beat(30, clock, pings=both(one))
    clock.pass_(45)  # the user is silent; the clock has not looked yet
    with db.session() as s:
        s.execute(update(c.ConsultSession).values(astrologer_seen_at=clock(), heartbeat_at=clock()))
        s.commit()
    if who == "end":
        act(client, astro, one, "end")
    elif who == "disconnect":
        presence(one, "astrologer", False)
    else:
        with db.session() as s:
            billing.run_due(s)
    assert get_session(one).active_ms == 30_000


def test_a_frame_after_a_silence_or_an_outage_does_not_hide_it(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    beat(10, clock, pings=both(one))
    clock.pass_(100)
    with db.session() as s:
        s.execute(update(c.ConsultSession).values(astrologer_seen_at=clock(), heartbeat_at=clock()))
        s.commit()
    presence(one, "user")
    row = get_session(one)
    assert (row.state, row.active_ms) == ("active", 10_000)
    clock.pass_(3600)  # now the server was away
    say(client, user, one, "late", expect=409)
    presence(one, "user")
    ended = detail(client, user, one)
    assert (ended["end_reason"], ended["billed_seconds"]) == ("recovered", 60)
    books_agree()


def released(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin)
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    return make_payouts(client, admin)[0]


def test_a_lost_answer_is_looked_up_before_any_retry(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    first = released(pair)
    sent = []

    def lost(*a):
        sent.append(a)
        raise OSError("lost")

    monkeypatch.setattr(gateway.Razorpay, "transfer", lost)
    assert payout_action(client, admin, first, "release")["status"] == "processing"

    monkeypatch.setattr(gateway.Razorpay, "find_transfer", lambda *a: pytest.fail("looked up too soon"))
    monkeypatch.setattr(gateway.Razorpay, "transfer", lambda *a: pytest.fail("sent too soon"))
    assert payout_action(client, admin, first, "release")["status"] == "processing"
    later = db.now() + timedelta(minutes=6)
    monkeypatch.setattr(earnings, "now", lambda: later)

    def rejected(*a):
        raise gateway.Rejected("400")

    def unknown(*a):
        raise OSError("down")

    monkeypatch.setattr(gateway.Razorpay, "transfer", rejected)
    monkeypatch.setattr(gateway.Razorpay, "find_transfer", unknown)  # nothing is given back on no answer
    assert payout_action(client, admin, first, "release")["status"] == "processing"
    answers_ = iter([None, ("trf_found", "processed")])  # not there before the retry, there after its rejection
    monkeypatch.setattr(gateway.Razorpay, "find_transfer", lambda *a: next(answers_))
    assert payout_action(client, admin, first, "release")["status"] == "paid"
    assert len(sent) == 1 and account("astro_payable") == 0
    books_agree()


def test_a_found_transfer_is_not_sent_again_and_a_late_one_is_booked(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    first = released(pair)
    with db.session() as s:
        s.get(c.Payout, first).status = "processing"
        s.commit()
    monkeypatch.setattr(gateway.Razorpay, "find_transfer", lambda *a: ("trf_old", "processed"))
    monkeypatch.setattr(gateway.Razorpay, "transfer", lambda *a: pytest.fail("sent again"))
    assert payout_action(client, admin, first, "release")["status"] == "paid"
    books_agree()
    with db.session() as s:  # another attempt had given the earnings back, then the gateway says it did send
        row = s.get(c.Payout, first)
        row.status = "failed"
        earnings._give_back(s, row)
        ledger.post(s, earnings_lines(s, row), "payout_reversal")
        s.commit()
    with db.session() as s:
        assert earnings._sent(s, first, "trf_late", "processed").status == "paid"
    books_agree()


def earnings_lines(s, row):
    return [(ledger.system_account(s, a), amount) for a, amount in earnings._lines(row, -1) if amount]


def test_live_payouts_are_off_until_verified(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    first = released(pair)
    monkeypatch.setenv("PAYMENT_GATEWAY", "razorpay")
    config.get_settings.cache_clear()
    with db.session() as s, pytest.raises(HTTPException) as refusal:
        earnings.release_payout(s, first)
    assert refusal.value.status_code == 503


def test_transfer_calls_use_their_own_idempotency_header_and_search_by_note(monkeypatch):
    seen = []

    class Reply:
        def __enter__(self):
            return io.BytesIO(b"{}")

        def __exit__(self, *a):
            return None

    monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout: seen.append(request) or Reply())
    gateway._https("k", "s", "POST", "/transfers", {}, "one")
    gateway._https("k", "s", "POST", "/payments/p/refund", {}, "two")
    assert seen[0].get_header("X-transfer-idempotency") == "one" and not seen[0].get_header("X-refund-idempotency")
    assert seen[1].get_header("X-refund-idempotency") == "two"
    pages = [[{"id": "x", "notes": []}] * 100, [{"id": "trf_1", "notes": {"payout": "p1"}}]]
    found = gateway.Razorpay("k", "s", "w", lambda *a: {"items": pages[int("skip=100" in a[3])]})
    assert found.find_transfer("p1", db.now()) == ("trf_1", "") and found.find_transfer("p2", db.now()) is None
    endless = gateway.Razorpay("k", "s", "w", lambda *a: {"items": [{"id": "x"}] * 100})
    with pytest.raises(RuntimeError):
        endless.find_transfer("p1", db.now())


def test_finance_settles_or_holds_so_that_an_astrologer_can_leave(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    theirs = uid(client, astro)
    path = f"{API}/admin/astrologers/{astro_id}/settlement"

    def settle_(action, expect=201):
        body = {"action": action, "reason": "leaving"}
        return ok(client.post(path, json=body, headers={**admin, **key()}), expect)

    settle_("pay", expect=409)  # nothing owed
    running = start(client, user, astro, astro_id)
    settle_("pay", expect=409)
    clock.pass_(10)
    act(client, user, running, "end")
    made = dispute(client, user, running)
    settle_("hold", expect=409)
    resolve(client, admin, made["id"], 0)
    with db.session() as s:
        s.get(c.Astrologer, astro_id).kyc_status = "pending"
        s.commit()
    settle_("pay", expect=409)
    held_ = settle_("hold")
    assert held_["status"] == "held" and account("astro_held") == 700 and account("astro_payable") == 0
    with db.session() as s:
        assert privacy.blocker(s, s.get(db.User, theirs)) is None
    books_agree()
    assert payout_action(client, admin, held_["id"], "reverse")["status"] == "reversed"
    assert account("astro_held") == 0
    with db.session() as s:
        row = s.get(c.Astrologer, astro_id)
        row.kyc_status, row.status = "verified", "suspended"
        s.commit()
    assert settle_("pay", expect=409)["detail"] == "disputeWindowOpen"
    clock.pass_(4 * 86400)
    final = settle_("pay")  # below the minimum, suspended: finance closes the account
    assert payout_action(client, admin, final["id"], "release")["status"] == "paid"
    books_agree()
    with db.session() as s:
        s.get(c.Astrologer, astro_id).user_id = uid(client, admin)
        s.commit()
    refused(client.post(path, json={"action": "pay", "reason": "mine"}, headers={**admin, **key()}), 403,
            "notYourself")  # fmt: skip


def test_no_chart_after_a_block_or_suspension(pair):
    client, user, astro, astro_id, clock, admin = pair
    mine = profile(client, user)
    for how in ("block", "suspend"):
        one = start(client, user, astro, astro_id, profile_id=mine, share_consent=True)
        path = f"{API}/sessions/{one}/workspace"
        assert ok(client.get(path, headers=astro))["shared"]
        if how == "block":
            ok(client.post(f"{API}/blocks", json={"session_id": one}, headers=user), 201)
            refused(client.get(path, headers=astro), 403, "forbidden")
            client.delete(f"{API}/blocks?session_id={one}", headers=user)
            assert ok(client.get(path, headers=astro))["shared"] is False
        else:
            url = f"{API}/admin/astrologers/{astro_id}/decision"
            ok(client.post(url, json={"action": "suspend", "reason": "complaint"}, headers=admin))
            refused(client.get(path, headers=astro), 403, "forbidden")
            ok(client.post(url, json={"action": "reinstate", "reason": "cleared"}, headers=admin))
            assert ok(client.get(path, headers=astro))["shared"] is False


def test_public_text_and_photo_hosts(pair):
    client, user, astro, astro_id, clock, admin = pair
    for url in ("https://evil.test/a.png", "https://user@cdn.example/a", "https://cdn.example.evil.test/a"):
        refused(client.put(f"{API}/astrologer/profile", json={"photo_url": url}, headers=astro), 422,
                "contentNotAllowed")  # fmt: skip
    ok(client.put(f"{API}/astrologer/profile", json={"photo_url": "https://cdn.example/a.png"}, headers=astro))
    one = paid_session(client, user, astro, astro_id, clock, seconds=10)
    made = ok(client.post(f"{API}/sessions/{one}/review", json={"stars": 5}, headers=user), 201)
    ok(client.post(f"{API}/admin/reviews/{made['id']}", json={"action": "publish"}, headers=admin))
    for text in ("mail me at a@b.com", "यश नक्की होणारच, हमी", "see www.example.com"):
        refused(client.post(f"{API}/reviews/{made['id']}/reply", json={"text": text}, headers=astro), 422,
                "contentNotAllowed")  # fmt: skip


def test_an_export_holds_only_what_the_person_wrote(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    ok(client.post(f"{API}/sessions/{one}/report", json={"reason": "user complains"}, headers=user), 201)
    ok(client.post(f"{API}/sessions/{one}/report", json={"reason": "astrologer complains"}, headers=astro), 201)
    say(client, user, one, "u")
    body = {"client_id": "a", "text": "हमी देतो"}
    ok(client.post(f"{API}/sessions/{one}/messages", json=body, headers=astro), 201)

    def flags_of(headers):
        with db.session() as s:
            archive = zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, uid(client, headers))))
            return {f["text"] for f in json.loads(archive.read("data.json"))["reports_flags"]}

    assert flags_of(user) == {"user complains"}
    assert flags_of(astro) == {"astrologer complains", "हमी देतो"}


def test_admin_settings_are_typed_and_in_range(pair):
    client, user, astro, astro_id, clock, admin = pair
    payout = {"every_days": 7, "min_paise": 100, "auto_release": False, "tds_bps": 100, "tcs_bps": 0}
    bad = [("commission_bps", 9001), ("commission_by_skill_bps", {"kp": 9001}), ("min_minutes", 0),
           ("grace_seconds", "60"), ("payout", payout | {"tds_bps": 6000, "tcs_bps": 4001}),
           ("payout", payout | {"min_paise": 0}), ("payout", payout | {"auto_release": "no"}),
           ("rates_paise_per_minute", {"chat": {"min": 10, "max": 5}}),
           ("rates_paise_per_minute", {"chat": {"min": 0, "max": 5}}), ("billing_unit", "hour")]  # fmt: skip
    for name, value in bad:
        reply = client.put(f"{API}/admin/consult/settings", json={"key": name, "value": value}, headers=admin)
        refused(reply, 422, "badSetting")
    for name, value in (("payout", payout), ("rates_paise_per_minute", {"chat": {"min": 5, "max": 10}})):
        ok(client.put(f"{API}/admin/consult/settings", json={"key": name, "value": value}, headers=admin))


def test_old_flags_alert_and_old_questions_are_cleared(pair):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id, questions=[{"text": "नोकरी कधी?", "category": "career"}])
    ok(client.post(f"{API}/sessions/{one}/report", json={"reason": "rude"}, headers=user), 201)
    clock.pass_(10)
    act(client, user, one, "end")
    with db.session() as s:
        assert "flagOverdue" not in [code for code, _ in reconcile._problems(s, db.now())]
        later = db.now() + timedelta(days=15)
        assert "flagOverdue" in [code for code, _ in reconcile._problems(s, later)]
        retention.purge(s, clock() + timedelta(days=1))
        assert s.scalar(select(c.ConsultSession.questions_enc)) is not None
        # the flag is stamped with the real time, the session with the test's clock: count from the later one
        base = max(clock(), db.now())
        retention.purge(s, base + timedelta(days=91))
        assert s.scalar(select(c.ReportFlag.text_enc)) is not None  # still open
        retention.purge(s, base + timedelta(days=181))
        assert s.scalar(select(c.ReportFlag.text_enc)) is None
    assert get_session(one).questions_enc is None


def test_socket_limits_and_revoked_tokens(pair, sockets, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    path = f"{API}/realtime/sessions/{one}"
    with client.websocket_connect(path) as socket:
        socket.send_text(json.dumps({"token": "x" * 2000}))
        assert close_code(socket) == 4400
    held_ = [open_socket(client, user, one) for _ in range(3)]
    for socket in held_:
        read(socket, "state")
    assert close_code(open_socket(client, user, one)) == 4429
    monkeypatch.setenv("WS_MAX_SOCKETS", "3")
    config.get_settings.cache_clear()
    with client.websocket_connect(path) as socket:
        assert close_code(socket) == 4429
    while SOCKETS:
        SOCKETS.pop().__exit__(None, None, None)
    monkeypatch.setattr(ws, "RECHECK_SECONDS", 0.05)
    monkeypatch.delenv("WS_MAX_SOCKETS")
    config.get_settings.cache_clear()
    mine = open_socket(client, user, one)
    read(mine, "state")
    with db.session() as s:
        s.get(db.User, uid_of_session(one)).token_version += 1
        s.commit()
    assert close_code(mine) == 4401
    theirs = open_socket(client, astro, one)
    read(theirs, "state")
    with db.session() as s:  # ended by another process: no event reaches this socket
        s.get(c.ConsultSession, one).state = "ended"
        s.commit()
    assert close_code(theirs) == 1000


def uid_of_session(session_id):
    return get_session(session_id).user_id


def test_slow_and_oversized_bodies_hold_no_place_and_ending_never_waits(client, monkeypatch):
    monkeypatch.setenv("BODY_TIMEOUT_SECONDS", "0.1")
    monkeypatch.setenv("DB_POOL_SIZE", "0")  # no places at all: anything queued would wait for ever
    config.get_settings.cache_clear()
    app = create_app()

    async def call(path, body_chunks, stall=False):
        sent, chunks = [], list(body_chunks)

        async def receive():
            if chunks:
                return {"type": "http.request", "body": chunks.pop(0), "more_body": bool(chunks) or stall}
            await asyncio.sleep(5)

        async def send(message):
            sent.append(message)

        scope = {"type": "http", "method": "POST", "path": path, "raw_path": path.encode(), "headers": [],
                 "query_string": b"", "client": ("test", 1), "server": ("test", 80), "scheme": "http",
                 "http_version": "1.1", "root_path": ""}  # fmt: skip
        await asyncio.wait_for(app(scope, receive, send), 3)
        return sent[0]["status"]

    async def go():
        assert await call("/api/v1/sessions/x/end", [b""]) == 401  # served although no place is free
        assert await call("/api/v1/sessions/x/end", [b"{"], stall=True) == 408
        assert await call("/api/v1/sessions", [b"x" * 20_000] * 3) == 413

    asyncio.run(go())


@pytest.mark.parametrize("who", ["end", "disconnect"])
def test_after_an_outage_end_and_disconnect_bill_to_the_last_heartbeat(pair, who):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    beat(30, clock, pings=both(one))
    clock.pass_(3600)  # nothing ran meanwhile
    if who == "end":
        act(client, user, one, "end")
    else:
        presence(one, "user", False)
    assert get_session(one).active_ms == 30_000


@pytest.mark.parametrize("closer", ["user", "astrologer"])
def test_closing_after_a_silence_counts_it(pair, closer):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    for n in range(3):
        presence(one, "user")
        presence(one, "astrologer")
        clock.pass_(40.5)  # nothing heard, and the clock did not look
        with db.session() as s:
            s.execute(update(c.ConsultSession).values(heartbeat_at=clock()))
            s.commit()
        presence(one, closer, False)
        assert detail(client, user, one)["state"] == ("paused" if n < 2 else "ended")
    assert get_session(one).end_reason == "graceExpired" and get_session(one).cost_paise == 0
    books_agree()


@pytest.mark.parametrize("ender", ["user", "astrologer", "block"])
@pytest.mark.parametrize(("quiet", "billed_ms"), [(19, 49_000), (22, 30_000)])
def test_ending_bills_a_quiet_other_side_to_its_last_sign(pair, ender, quiet, billed_ms):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    beat(30, clock, step=10, pings=both(one))
    mine = "astrologer" if ender == "astrologer" else "user"
    beat(quiet, clock, step=1, pings=[(one, mine)])
    if ender == "block":
        ok(client.post(f"{API}/blocks", json={"session_id": one}, headers=user), 201)
    else:
        act(client, astro if ender == "astrologer" else user, one, "end")
    assert get_session(one).active_ms == billed_ms


@pytest.mark.parametrize("text", [
    "call ９８７６５４３２１０",  # full-width digits
    "call 98765\u200b43210", "mail a\u00ad@b.com", "w\u2060ww.example.com", "ｗｗｗ.example.com",
])  # fmt: skip
def test_invisible_and_compatibility_characters_hide_nothing(text):
    assert moderation.flags(text)


def test_sec03_no_moderation_or_interview_of_oneself(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    one = start(client, user, astro, astro_id)
    ok(client.post(f"{API}/sessions/{one}/report", json={"reason": "rude words"}, headers=user), 201)
    clock.pass_(10)
    act(client, user, one, "end")
    review = ok(client.post(f"{API}/sessions/{one}/review", json={"stars": 1}, headers=user), 201)
    with db.session() as s:
        s.add(db.UserRole(user_id=uid(client, astro), role="moderator"))
        s.commit()
    mine = sign_in(client, monkeypatch, "astro@example.com")
    flag = ok(client.get(f"{API}/admin/moderation", headers=mine))["items"][0]["id"]
    for action in ("dismiss", "strike"):
        refused(client.post(f"{API}/admin/moderation/{flag}", json={"action": action}, headers=mine),
                403, "notYourself")  # fmt: skip
    for action in ("publish", "reject"):
        refused(client.post(f"{API}/admin/reviews/{review['id']}", json={"action": action}, headers=mine),
                403, "notYourself")  # fmt: skip
    path = f"{API}/admin/astrologers/{astro_id}"
    refused(client.post(f"{path}/interview", json={"at": "2027-01-05T10:00:00Z"}, headers=mine), 403, "notYourself")
    refused(client.post(f"{path}/test-review", json={"scores": SCORES}, headers=mine), 403, "notYourself")
    ok(client.post(f"{API}/admin/moderation/{flag}", json={"action": "dismiss"}, headers=admin))
