"""Change order 16, S4-S6: free month, renewal notices, skip, receipts, written questions, settings, family,
deletion. No live gateway: the fake one, or a stand-in for its HTTP call."""

# ruff: noqa: F811 - pytest fixtures imported from test_money

import json
import threading
from datetime import datetime, timedelta

import pytest
from sqlalchemy import select

from backend.app import config, db, deps, privacy
from backend.app.consult.models import Astrologer
from backend.app.money import gateway, reconcile
from backend.app.money import models as m
from backend.app.security import decrypt, encrypt, keyed_hash, new_id
from backend.tests.test_money import (  # noqa: F401 - fixtures
    BIRTH,
    HAS_PG,
    admin,
    client,
    count,
    hook,
    key,
    needs_pg,
    profile,
    sign_in,
    uid,
    use_files,
    user,
)
from backend.updates import contract, delivery, email_providers, subscription, whatsapp
from backend.updates.models import (
    ChannelState,
    DeletionRequest,
    FreeSample,
    ProfileMember,
    RenewalCycle,
    UpdateMessage,
    UpdateSend,
    UpdateSettings,
    UpdateState,
    UpdateTemplate,
    WhatsAppContact,
    WrittenQuestion,
)

PRICES = {"seva_yearly": 49900, "seva_monthly": 4900, "seva_plus_yearly": 99900, "seva_plus_monthly": 9900,
          "family_yearly": 179900, "family_monthly": 17900}  # fmt: skip
API = "/api/v1/updates"
CHILD = {**BIRTH, "birth_date": "2015-06-01"}


@pytest.fixture
def notices(monkeypatch):
    sent = []

    def record(db_, user_id, code, params=None, category="account"):
        sent.append((user_id, code, params))

    monkeypatch.setattr(contract, "service_notice", record)
    return sent


@pytest.fixture
def plans(client, monkeypatch, tmp_path):
    def patch(data):
        for name, price in PRICES.items():
            data["plans"][name].update(
                gateway_plan_id=f"plan_{price}", play_product_id=f"p.{name}", play_base_plan_id="base"
            )

    use_files(monkeypatch, tmp_path, patch)


@pytest.fixture
def buyer(client, monkeypatch, plans):
    headers = sign_in(client, monkeypatch)
    profile(client, headers)
    return headers


def codes(sent) -> list[str]:
    return [c for _, c, _ in sent]


def step(at=None) -> bool:
    with db.session() as s:
        return subscription.run_one(s, at)


def drain(at=None) -> int:
    n = 0
    while step(at):
        n += 1
        assert n < 50
    return n


def row(model, *where):
    with db.session() as s:
        return s.scalars(select(model).where(*where)).first()


def buy(client, headers, plan="seva_plus_monthly", days=30, pay=True) -> str:
    reply = client.post("/api/v1/subscriptions", json={"plan_id": plan, "platform": "web"},
                        headers={**headers, **key()})  # fmt: skip
    assert reply.status_code == 201, reply.text
    data = reply.json()
    if pay:
        charge(client, data["payment"]["gateway"]["subscription_id"], PRICES[plan], days)
    return data["subscription_id"]


def charge(client, ref, amount, days, payment_id=None):
    end = int((db.now() + timedelta(days=days) - datetime(1970, 1, 1)).total_seconds())
    pid = payment_id or f"pay_{new_id()[:10]}"
    hook(client, "subscription.charged", {"subscription": {"id": ref, "current_end": end},
                                          "payment": {"id": pid, "amount": amount, "currency": "INR"}})  # fmt: skip
    return pid


def sub_row(sub_id) -> m.Subscription:
    return row(m.Subscription, m.Subscription.id == sub_id)


def calls(monkeypatch, fail: dict | None = None, status="active") -> list[str]:
    """Stands in for the gateway's HTTP call. `fail`: {path suffix: exception}."""
    seen = []

    def call(key_id, secret, method, path, body, idempotency):
        seen.append(f"{method} {path.rsplit('/', 1)[-1]}")
        for suffix, error in (fail or {}).items():
            if path.endswith(suffix):
                raise error
        if path.startswith("/plans/"):
            return {"item": {"amount": int(path.rsplit("_", 1)[-1])}}
        if method == "GET":
            return {"status": status}
        return {"id": "sub_" + new_id()[:14]} if path == "/subscriptions" else {}

    monkeypatch.setattr(gateway, "_fake_call", call)
    return seen


def view(client, headers) -> dict:
    reply = client.get(f"{API}/subscription", headers=headers)
    assert reply.status_code == 200, reply.text
    return reply.json()


def ask(client, headers, text="Will my job improve this year?", k=None, expect=200, **body):
    head = {**headers, **({"Idempotency-Key": k} if k else key())}
    reply = client.post(f"{API}/questions", json={"text": text, **body}, headers=head)
    assert reply.status_code == expect, reply.text
    return reply.json()


# -- free month --------------------------------------------------------------------------------------------


def test_free_month_is_granted_once_and_asks_before_it_ends(client, buyer, notices):
    before = view(client, buyer)
    assert before["status"] == "none" and before["sample"] == {"available": True, "ends_at": None}
    first = client.post(f"{API}/sample", headers=buyer)
    assert first.status_code == 201
    body = first.json()
    assert body["status"] == "sample" and body["plan_id"] == "seva_monthly" and "updates" in body["grants"]
    assert body["next_debit"] is None and body["questions"] == {"quota": 0, "used": 0}
    assert count(m.Payment) == 0 and count(m.Subscription) == 0  # no payment method, nothing to convert
    again = client.post(f"{API}/sample", headers=buyer)
    assert again.status_code == 201 and again.json()["sample"]["ends_at"] == body["sample"]["ends_at"]
    assert count(m.Entitlement) == 3
    assert not step()
    ends = row(FreeSample).ends_at
    assert drain(ends - timedelta(days=2)) == 1 and drain(ends) == 0
    assert codes(notices) == ["sampleEnding"]
    assert count(m.Subscription) == 0
    with db.session() as s:
        s.get(FreeSample, uid(client, buyer)).ends_at = db.now() - timedelta(seconds=1)
        s.commit()
    assert client.post(f"{API}/sample", headers=buyer).status_code == 409


def test_free_month_is_not_offered_to_a_subscriber_and_no_one_is_asked_after_buying(client, buyer, notices):
    buy(client, buyer)
    assert client.post(f"{API}/sample", headers=buyer).json()["detail"] == "activeSubscription"
    other = buyer
    with db.session() as s:
        s.add(FreeSample(user_id=uid(client, other), id=new_id(), ends_at=db.now() + timedelta(days=1)))
        s.commit()
    drain()
    assert "sampleEnding" not in codes(notices) and row(FreeSample).asked_at


def test_free_month_and_plans_need_an_adult_account(client, monkeypatch, plans):
    guest = {"Authorization": f"Bearer {client.post('/api/v1/auth/guest').json()['token']}"}
    assert client.post(f"{API}/sample", headers=guest).json()["detail"] == "signInFirst"
    assert client.post(f"{API}/delete-data", headers=guest).json()["detail"] == "signInFirst"
    unconfirmed = sign_in(client, monkeypatch, "young@example.com", adult=False)
    assert client.post(f"{API}/sample", headers=unconfirmed).json()["detail"] == "ageNeeded"
    child = sign_in(client, monkeypatch, "kid@example.com")
    client.post("/api/v1/me/consents", json={"purpose": "storage", "version": "1"}, headers=child)
    assert client.post("/api/v1/profiles", json={"name": "मुलगा", "birth": CHILD}, headers=child).status_code == 201
    assert client.post(f"{API}/sample", headers=child).json()["detail"] == "ageNeeded"
    reply = client.post("/api/v1/subscriptions", json={"plan_id": "seva_yearly", "platform": "web"},
                        headers={**child, **key()})  # fmt: skip
    assert reply.status_code == 403 and count(m.Subscription) == 0


def test_plans_show_the_yearly_one_first_with_gst(client):
    with db.session() as s:
        s.merge(m.MoneySetting(key="plan_price:seva_plus_yearly", value="99900", updated_by="t"))
        s.commit()
    items = client.get("/api/v1/plans").json()["items"]
    ids = [i["id"] for i in items if i["tier"]]
    assert ids[:2] == ["seva_yearly", "seva_monthly"]
    plus = next(i for i in items if i["id"] == "seva_plus_yearly")
    assert plus["total_paise"] == 99900 and plus["questions_per_year"] == 6
    assert next(i for i in items if i["id"] == "monthly")["total_paise"] is None


# -- renewals ----------------------------------------------------------------------------------------------


def test_pre_debit_notice_goes_once_in_time(client, buyer, notices):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()  # the first receipt
    assert codes(notices) == ["paymentReceipt"]
    notices.clear()
    assert drain(end - timedelta(hours=49)) == 0
    assert drain(end - timedelta(hours=47)) == 1 and drain(end - timedelta(hours=30)) == 0
    ((_, code, params),) = notices
    assert code == "preDebitNotice" and params["amount_paise"] == 9900 and params["plan"] == "planSevaPlus"
    assert params["at"].startswith(end.isoformat()[:19])
    assert not row(m.ReconciliationAlert, m.ReconciliationAlert.code == "latePreDebitNotice")
    shown = view(client, buyer)
    assert shown["next_debit"] == {"at": end.isoformat() + "Z", "amount_paise": 9900, "skip_requested": False}
    assert shown["tier"] == "seva_plus" and shown["status"] == "active"


def test_a_late_notice_is_sent_and_reported(client, buyer, notices):
    end = sub_row(buy(client, buyer)).period_end
    drain(end - timedelta(hours=2))
    assert "preDebitNotice" in codes(notices)
    assert row(m.ReconciliationAlert, m.ReconciliationAlert.code == "latePreDebitNotice")


def test_no_notice_without_a_coming_debit(client, buyer, notices):
    sub = buy(client, buyer)
    assert client.post("/api/v1/me/subscription/cancel", headers=buyer).status_code == 200
    drain(sub_row(sub).period_end - timedelta(hours=30))
    assert "preDebitNotice" not in codes(notices)
    assert view(client, buyer)["next_debit"] is None and view(client, buyer)["cancel_at_period_end"]


def test_yearly_plans_are_reminded_seven_days_before_the_end(client, buyer, notices):
    sub = buy(client, buyer, "seva_yearly", days=365)
    end = sub_row(sub).period_end
    drain()
    notices.clear()
    assert drain(end - timedelta(days=8)) == 0
    assert drain(end - timedelta(days=6)) == 1 and drain(end - timedelta(days=5)) == 0
    assert codes(notices) == ["renewalReminder"] and notices[0][2]["renews"] is True
    drain(end - timedelta(hours=40))  # the same row then carries the pre-debit notice
    assert codes(notices) == ["renewalReminder", "preDebitNotice"]
    assert count(RenewalCycle, RenewalCycle.reminder_at.is_not(None), RenewalCycle.notice_at.is_not(None)) == 1


def test_the_receipt_follows_each_debit_once(client, buyer, notices):
    sub = buy(client, buyer, days=1)
    drain()
    assert sorted(codes(notices)) == ["paymentReceipt", "preDebitNotice"]
    notices.clear()
    charge(client, sub_row(sub).provider_ref, 9900, 31)  # the announced debit
    charge(client, sub_row(sub).provider_ref, 9900, 31, payment_id="pay_dup")
    charge(client, sub_row(sub).provider_ref, 9900, 31, payment_id="pay_dup")  # a repeated event
    drain()
    receipts = [p for _, c, p in notices if c == "paymentReceipt"]
    assert len(receipts) == 2 and receipts[0]["invoice_number"].startswith("KM/")
    assert receipts[0]["payment_id"] != receipts[1]["payment_id"]
    assert count(RenewalCycle, RenewalCycle.payment_id.is_not(None)) == 3
    assert drain() == 0


def test_the_receipt_replaces_the_plain_payment_notice(client, buyer):
    buy(client, buyer)
    drain()
    with db.session() as s:
        inbox = [decrypt(r.payload_enc)["code"] for r in s.scalars(select(db.Notification))]
    assert inbox.count("paymentReceipt") == 1 and "paymentReceived" not in inbox


def test_a_lower_renewal_price_is_the_one_announced(client, buyer):
    sub = buy(client, buyer)
    charge(client, sub_row(sub).provider_ref, 9900, 60)
    with db.session() as s:
        s.execute(m.Payment.__table__.update().values(amount_paise=8900))
        assert subscription.debit_amount(s, s.get(m.Subscription, sub)) == 8900


# -- skip --------------------------------------------------------------------------------------------------


def skip(client, headers, expect=200):
    reply = client.post(f"{API}/renewal/skip", headers=headers)
    assert reply.status_code == expect, reply.text
    return reply.json()


def test_skip_pauses_once_and_resumes_after_the_date(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()
    seen = calls(monkeypatch)
    notices.clear()
    first = skip(client, buyer)
    assert first["confirmed"] and first["at"] == end.isoformat() + "Z"
    assert skip(client, buyer) == first  # repeated: no second call, no second notice
    assert seen == ["POST pause"] and codes(notices) == ["renewalSkipped"]
    assert view(client, buyer)["next_debit"]["skip_requested"]
    drain(end - timedelta(hours=30))
    assert "preDebitNotice" not in codes(notices)
    assert drain(end + timedelta(hours=1)) == 0
    assert drain(end + timedelta(days=1, hours=1)) == 1 and drain(end + timedelta(days=2)) == 0
    assert seen == ["POST pause", "POST resume"]
    assert row(RenewalCycle, RenewalCycle.skip_requested_at.is_not(None)).receipt_at
    assert sub_row(sub).mandate_live and sub_row(sub).period_end == end  # the paid period is as it was


def test_a_later_skip_keeps_the_mandate_paused(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()
    seen = calls(monkeypatch)
    skip(client, buyer)
    with db.session() as s:
        first = s.scalars(select(RenewalCycle).where(RenewalCycle.skip_requested_at.is_not(None))).one()
        s.add(RenewalCycle(id=new_id(), subscription_id=sub, user_id=first.user_id, plan_id=first.plan_id,
                           debit_at=end + timedelta(days=31), amount_paise=first.amount_paise,
                           skip_requested_at=db.now(), skipped_at=db.now()))  # fmt: skip
        s.commit()
    assert step(end + timedelta(days=2))  # the first date has passed
    assert seen == ["POST pause"]  # not resumed: the later skip does that itself
    assert row(RenewalCycle, RenewalCycle.debit_at == end).receipt_at


def test_no_next_debit_is_stored_when_the_date_was_charged_all_the_same(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()
    calls(monkeypatch)
    skip(client, buyer)
    with db.session() as s:
        s.get(m.Subscription, sub).period_end = end + timedelta(days=31)
        s.commit()
    assert step(end + timedelta(days=2))
    with db.session() as s:
        assert [c.debit_at for c in s.scalars(select(RenewalCycle).where(RenewalCycle.debit_at > end))] == []


def test_skip_is_refused_where_it_cannot_be_done(client, buyer, notices, monkeypatch):
    skip(client, buyer, 404)
    sub = buy(client, buyer)
    with db.session() as s:
        s.get(m.Subscription, sub).path = "play"
        s.commit()
    assert skip(client, buyer, 409)["detail"] == "skipInStore"
    with db.session() as s:
        s.get(m.Subscription, sub).path = "gateway"
        s.get(m.Subscription, sub).cancel_at_period_end = True
        s.commit()
    assert skip(client, buyer, 409)["detail"] == "nothingToSkip"
    with db.session() as s:
        s.get(m.Subscription, sub).cancel_at_period_end = False
        s.commit()
    calls(monkeypatch, {"/pause": gateway.Rejected("400")})
    assert skip(client, buyer, 409)["detail"] == "skipRefused"
    assert row(RenewalCycle, RenewalCycle.skip_requested_at.is_not(None)) is None
    calls(monkeypatch, {"/pause": gateway.Rejected("400")}, status="paused")  # paused already: a lost reply
    assert skip(client, buyer)["confirmed"]


def test_skip_without_an_answer_is_retried_by_the_worker(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()
    calls(monkeypatch, {"/pause": OSError("down")})
    assert skip(client, buyer) == {"at": end.isoformat() + "Z", "skip_requested": True, "confirmed": False}
    notices.clear()
    assert drain() == 0  # waits before the next try
    later = db.now() + timedelta(hours=2)
    assert step(later) and not step(later)  # failed again, and waits again
    seen = calls(monkeypatch)
    assert drain(db.now() + timedelta(hours=4)) == 1
    assert seen == ["POST pause"] and codes(notices) == ["renewalSkipped"]


def test_an_unconfirmed_skip_is_resumed_if_the_gateway_did_pause(client, buyer, notices, monkeypatch):
    end = sub_row(buy(client, buyer)).period_end
    drain()
    calls(monkeypatch, {"/pause": OSError("down")})
    skip(client, buyer)
    calls(monkeypatch, {"/resume": gateway.Rejected("400")}, status="paused")
    after = end + timedelta(days=2)
    assert step(after)
    assert row(RenewalCycle, RenewalCycle.skip_requested_at.is_not(None)).receipt_at is None
    seen = calls(monkeypatch, {"/resume": gateway.Rejected("400")}, status="active")  # never paused: done
    assert drain(after + timedelta(hours=2)) >= 1
    assert "POST resume" in seen
    assert row(RenewalCycle, RenewalCycle.skip_requested_at.is_not(None)).receipt_at


def test_cancel_after_a_skip_ends_the_mandate_at_once(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()
    calls(monkeypatch)
    skip(client, buyer)
    bodies = []
    original = gateway.Razorpay.cancel_subscription
    monkeypatch.setattr(
        gateway.Razorpay,
        "cancel_subscription",
        lambda self, ref, cycle=True: (bodies.append(cycle), original(self, ref, cycle)),
    )
    assert client.post("/api/v1/me/subscription/cancel", headers=buyer).status_code == 200
    assert bodies == [False] and not sub_row(sub).mandate_live and sub_row(sub).period_end == end
    seen = calls(monkeypatch)
    assert drain(end + timedelta(days=2)) == 1 and seen == []  # nothing left to resume


@needs_pg
def test_two_workers_send_one_notice(client, buyer, notices):
    end = sub_row(buy(client, buyer)).period_end
    drain()
    notices.clear()
    at = end - timedelta(hours=40)
    threads = [threading.Thread(target=step, args=(at,)) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    drain(at)
    assert codes(notices) == ["preDebitNotice"]


# -- written questions -------------------------------------------------------------------------------------


def test_questions_count_against_the_plan_year(client, buyer, notices):
    assert ask(client, buyer, expect=403)["detail"] == "noPlan"
    buy(client, buyer, "seva_monthly")
    ask(client, buyer, expect=403)
    with db.session() as s:
        s.execute(m.Subscription.__table__.update().values(status="cancelled", mandate_live=False))
        s.execute(m.Entitlement.__table__.update().values(revoked_at=db.now()))
        s.commit()
    buy(client, buyer, "seva_plus_monthly")
    notices.clear()
    assert client.put(f"{API}/settings", json={"lang": "en"}, headers=buyer).status_code == 200
    first = ask(client, buyer, k="one")
    assert first["status"] == "answered" and first["answered_by"] == "engine" and first["used"] == 1
    assert "engine" in first["reply"] and "guidance" in first["reply"].lower() and first["answer"]
    assert codes(notices) == ["questionAnswered"]
    assert ask(client, buyer, k="one")["reply"] == first["reply"]  # a repeat counts once
    assert ask(client, buyer, "x" + "?" * 5, k="one")["id"] == first["id"]
    assert view(client, buyer)["questions"] == {"quota": 6, "used": 1}
    unclear = ask(client, buyer, "zzz qqq?")
    assert unclear["status"] == "unclear" and unclear["id"] is None and unclear["used"] == 1
    care = ask(client, buyer, "I want to kill myself")
    assert care["status"] == "care" and care["used"] == 1
    for i in range(5):
        ask(client, buyer, k=f"k{i}" + "x" * 50)
    assert ask(client, buyer, expect=429)["detail"] == "questionQuota"
    assert ask(client, buyer, k="one")["id"] == first["id"]  # still shown when the quota is used up
    listed = client.get(f"{API}/questions", headers=buyer).json()
    assert listed["quota"] == 6 and listed["used"] == 6 and len(listed["items"]) == 6
    assert client.post(f"{API}/questions", json={"text": "job?"}, headers=buyer).status_code == 400
    # a new plan year brings a new quota; cancelling and buying again does not
    with db.session() as s:
        s.execute(m.Payment.__table__.update().values(created_at=db.now() - timedelta(days=366)))
        s.commit()
    assert view(client, buyer)["questions"]["used"] == 0
    assert ask(client, buyer)["used"] == 1


def test_questions_need_consent_and_a_profile(client, buyer, monkeypatch, notices):
    buy(client, buyer)
    ask(client, buyer, profile_id="f" * 32, expect=404)
    client.delete("/api/v1/me/consents/storage", headers=buyer)
    assert ask(client, buyer, expect=422)["detail"] == "needConsent"
    with db.session() as s:
        me = s.get(db.User, uid(client, buyer))
        me.delete_after = db.now()
        s.commit()
        assert "सेवा प्लस" in subscription.ask_question(s, me.id, "job?", key="w1", channel="whatsapp")
        assert "सेवा प्लस" in subscription.ask_question(s, "nobody", "job?", key="w1", channel="whatsapp")
    assert count(WrittenQuestion) == 0


def test_whatsapp_answers_in_the_reply_and_erasure_keeps_the_count(client, buyer, notices):
    buy(client, buyer)
    me = uid(client, buyer)
    notices.clear()
    with db.session() as s:
        reply = contract.ask_question(s, me, "How will my money be?", key="wamid." + "A" * 60, channel="whatsapp")
    assert "/#/updates/questions" in reply and len(reply) < 200 and not notices
    assert row(WrittenQuestion).source_channel == "whatsapp" and len(row(WrittenQuestion).idempotency_key) <= 80
    mine = row(m.Entitlement)
    assert mine and client.delete("/api/v1/me/consents/storage?erase=true", headers=buyer).status_code == 204
    kept = row(WrittenQuestion)
    assert kept and kept.data_enc is None and kept.profile_id is None
    assert view(client, buyer)["questions"]["used"] == 1
    with db.session() as s:
        again = contract.ask_question(s, me, "How will my money be?", key="wamid." + "A" * 60, channel="whatsapp")
    assert again == contract.text("subscription", "q_noProfile", "mr")


def test_deleting_a_profile_removes_the_words_of_its_questions(client, buyer, notices):
    buy(client, buyer)
    ask(client, buyer)
    client.delete(f"/api/v1/profiles/{row(db.Profile).id}", headers=buyer)
    assert row(WrittenQuestion).data_enc is None
    assert ask(client, buyer, expect=404)["detail"] == "not found"


@needs_pg
def test_one_key_sent_twice_at_once_is_answered_once(client, buyer, notices):
    buy(client, buyer)
    me, replies = uid(client, buyer), []

    def go():
        with db.session() as s:
            replies.append(contract.ask_question(s, me, "Will my job improve?", key="dup", channel="app"))

    threads = [threading.Thread(target=go) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(set(replies)) == 1 and count(WrittenQuestion) == 1 and codes(notices).count("questionAnswered") == 1


def test_an_assigned_astrologer_reviews_the_answer(client, buyer, admin, monkeypatch, notices):
    buy(client, buyer)
    client.put(f"{API}/settings", json={"lang": "en"}, headers=buyer)
    pro = sign_in(client, monkeypatch, "pro@example.com")
    with db.session() as s:
        astrologer = Astrologer(id=new_id(), user_id=uid(client, pro), status="approved", display_name="A",
                                languages=",mr,", skills=",vedic,")  # fmt: skip
        s.add_all([astrologer, db.UserRole(user_id=astrologer.user_id, role="astrologer")])
        s.commit()
        aid = astrologer.id
    put = lambda body, expect: client.put("/api/v1/admin/updates/reviewer", json=body, headers=admin)  # noqa: E731
    assert put({"astrologer_id": "no"}, 404).status_code == 404
    assert put({"astrologer_id": aid}, 200).status_code == 200
    item = ask(client, buyer)
    assert item["status"] == "queued_review" and "astrologer will review" in item["reply"]
    queue = client.get("/api/v1/astrologer/updates/questions", headers=pro).json()["items"]
    assert [q["id"] for q in queue] == [item["id"]] and "user_id" not in json.dumps(queue)
    url = f"/api/v1/astrologer/updates/questions/{item['id']}"
    assert client.post(url, json={"answer": "   "}, headers=pro).status_code == 422
    other = f"/api/v1/astrologer/updates/questions/{new_id()}"
    assert client.post(other, json={"answer": "ok then"}, headers=pro).status_code == 404
    notices.clear()
    done = client.post(url, json={"answer": "Keep learning one skill."}, headers=pro)
    assert done.status_code == 200 and done.json()["answered_by"] == "astrologer"
    assert client.post(url, json={"answer": "Keep learning one skill."}, headers=pro).status_code == 200
    assert client.post(url, json={"answer": "Something else."}, headers=pro).status_code == 409
    assert codes(notices) == ["questionAnswered"]
    listed = client.get(f"{API}/questions", headers=buyer).json()["items"][0]
    assert listed["status"] == "reviewed" and listed["answer"] == "Keep learning one skill."
    with db.session() as s:
        s.get(Astrologer, aid).status = "suspended"
        s.commit()
        assert subscription.assigned_reviewer(s) is None
    assert client.get("/api/v1/astrologer/updates/questions", headers=pro).status_code == 403
    assert put({"astrologer_id": None}, 200).status_code == 200
    with db.session() as s:
        s.merge(db.FeatureFlag(name="consult_chat", enabled=False))
        s.commit()
        assert subscription.assigned_reviewer(s) is None


# -- settings, notice, consents ----------------------------------------------------------------------------


def test_settings_and_pause(client, buyer):
    start = client.get(f"{API}/settings", headers=buyer).json()
    assert start["channels"] == ["app"] and start["max_per_month"] == 4 and start["paused_until"] is None
    body = {"topics": ["money", "career", "money"], "channels": ["email", "app"], "lang": "en", "max_per_month": 2,
            "mercury_station": True, "paused_until": "2030-01-01T05:30:00+05:30"}  # fmt: skip
    saved = client.put(f"{API}/settings", json=body, headers=buyer).json()
    assert saved["topics"] == ["career", "money"] and saved["channels"] == ["app", "email"]
    assert saved["paused_until"] == "2030-01-01T00:00:00Z"
    assert client.put(f"{API}/settings", json={**body, "max_per_month": 5}, headers=buyer).status_code == 422
    assert client.put(f"{API}/settings", json={**body, "paused_until": "2030-01-01T00:00:00"},
                      headers=buyer).json()["paused_until"] == "2030-01-01T00:00:00Z"  # fmt: skip
    assert client.post(f"{API}/pause", json={"days": 0}, headers=buyer).json()["paused_until"] is None
    assert client.post(f"{API}/pause", json={}, headers=buyer).json()["paused_until"] > db.now().isoformat()
    assert client.post(f"{API}/pause", json={"days": 31}, headers=buyer).status_code == 422
    assert count(UpdateSettings) == 1


def test_notice_and_separate_consents(client, buyer):
    for lang in contract.LANGS:
        note = client.get(f"{API}/notice", params={"lang": lang}).json()
        assert note["version"] == "1" and len(note["sections"]) == 6 and all(s["text"] for s in note["sections"])
    with db.session() as s:
        for name in ("email_notices", "whatsapp"):
            s.add(db.FeatureFlag(name=name, enabled=True))
        s.commit()
    for purpose in ("email_updates", "whatsapp_updates", "marketing"):
        body = {"purpose": purpose, "version": "1"}
        assert client.post("/api/v1/me/consents", json=body, headers=buyer).status_code == 201
    assert client.delete("/api/v1/me/consents/whatsapp_updates", headers=buyer).status_code == 204
    held = {c["purpose"] for c in client.get("/api/v1/me/consents", headers=buyer).json()["items"]
            if not c["withdrawn_at"]}  # fmt: skip
    assert {"storage", "email_updates", "marketing"} <= held and "whatsapp_updates" not in held


# -- family ------------------------------------------------------------------------------------------------


@pytest.fixture
def reach(client, monkeypatch):
    """Fake email and WhatsApp, their modules on and the invitation template approved."""
    for name, value in {"EMAIL_PROVIDER": "fake", "WHATSAPP_PROVIDER": "fake",
                        "APP_URL": "https://app.example.com"}.items():  # fmt: skip
        monkeypatch.setenv(name, value)
    config.get_settings.cache_clear()
    email_providers.FAKE.sent.clear()
    whatsapp.FAKE.posted.clear()
    email_providers.FAKE.fail = whatsapp.FAKE.fail = None
    with db.session() as s:
        for name in ("email_notices", "whatsapp"):
            s.merge(db.FeatureFlag(name=name, enabled=True))
        for one in whatsapp.review_rows():
            s.merge(UpdateTemplate(template_id=one["id"], lang=one["lang"], body_hash=one["hash"], status="approved"))
        s.commit()
    yield
    config.get_settings.cache_clear()


def sent_link() -> str:
    """The invitation link as the member received it last."""
    return email_providers.FAKE.sent[-1]["text"].split()[-1]


def get_code(client, link, expect=202) -> str:
    token = link.rsplit("/", 1)[-1]
    reply = client.post(f"{API}/invites/{token}/code")
    assert reply.status_code == expect, reply.text
    if expect != 202:
        return ""
    return email_providers.FAKE.sent[-1]["text"].split()[-1]


def member(client, headers, birth=BIRTH, name="आई") -> str:
    body = {"name": name, "birth": birth, "relation": "relative", "permission_confirmed": True}
    reply = client.post("/api/v1/profiles", json=body, headers=headers)
    assert reply.status_code == 201, reply.text
    return reply.json()["id"]


def put_member(client, headers, pid, expect=200, **body):
    body = {"permission": True, "is_minor": False, **body}
    reply = client.put(f"{API}/family/{pid}", json=body, headers=headers)
    assert reply.status_code == expect, reply.text
    return reply.json()


def answer(client, link, consent=True, version="1", expect=200, code=""):
    token = link.rsplit("/", 1)[-1]
    reply = client.post(f"{API}/invites/{token}", json={"consent": consent, "version": version, "code": code})
    assert reply.status_code == expect, reply.text
    return reply.json()


def eligible(client, headers) -> list[str]:
    with db.session() as s:
        return contract.eligible_profiles(s, uid(client, headers))


def test_an_adult_member_consents_by_the_link_and_can_withdraw(client, buyer, monkeypatch, notices, reach):
    pid = member(client, buyer)
    assert put_member(client, buyer, pid, 403, contact="mother@example.com")["detail"] == "noFamilyPlan"
    buy(client, buyer, "family_monthly")
    mother = sign_in(client, monkeypatch, "mother@example.com")
    email_providers.FAKE.sent.clear()
    out = put_member(client, buyer, pid, contact="Mother@example.com")
    assert out == {"profile_id": pid, "status": "invited", "is_minor": False}  # the holder never sees the link
    link = sent_link()
    assert email_providers.FAKE.sent[-1]["to"] == "mother@example.com" and "/updates/invite/" in link
    assert (uid(client, mother), "memberInvite", {"invite_url": link}) in notices
    assert pid not in eligible(client, buyer)
    answer(client, link, version="0", expect=422)
    assert answer(client, link, expect=422)["detail"] == "codeNeeded"  # the link alone is not consent
    answer(client, link, code="000000x"[:6], expect=400)
    code = get_code(client, link)
    assert email_providers.FAKE.sent[-1]["to"] == "mother@example.com"
    assert answer(client, link, code=code)["status"] == "active"
    assert answer(client, link)["status"] == "active"
    assert pid in eligible(client, buyer)
    assert put_member(client, buyer, pid, contact="mother@example.com")["status"] == "active"
    assert client.get(f"{API}/family", headers=buyer).json()["items"] == [
        {"profile_id": pid, "status": "active", "is_minor": False}]  # fmt: skip
    with db.session() as s:
        me = uid(client, buyer)
        s.add(UpdateMessage(id="m1", user_id=me, profile_id=pid, kind="pd_change", dedup_key="d", send_on=db.now(),
                            lang="mr", data_enc=encrypt({"title": "t"})))  # fmt: skip
        s.add(UpdateSend(user_id=me, message_id="m1", channel="app", category="account", params_enc=encrypt({})))
        s.commit()
    assert answer(client, link, consent=False)["status"] == "withdrawn"
    assert answer(client, link, consent=False)["status"] == "withdrawn"
    answer(client, link, expect=410)  # withdrawal ends the link
    get_code(client, link, expect=410)
    assert pid not in eligible(client, buyer) and count(UpdateMessage) == 0
    assert row(UpdateSend).status == "skipped" and row(UpdateSend).params_enc is None
    client.post("/api/v1/updates/invites/nope", json={"consent": True})
    answer(client, "x/nope", expect=404)
    get_code(client, "x/nope", expect=404)


def test_invitations_expire_and_can_be_declined(client, buyer, notices, reach):
    buy(client, buyer, "family_yearly", days=365)
    pid = member(client, buyer)
    put_member(client, buyer, pid, contact="99999 99999")  # by WhatsApp, to the member's number
    [posted] = whatsapp.FAKE.posted
    assert posted["to"] == "919999999999" and posted["template"]["name"] == "notice_memberInvite"
    link = posted["template"]["components"][0]["parameters"][0]["text"]
    token = link.rsplit("/", 1)[-1]
    assert client.post(f"{API}/invites/{token}/code").status_code == 202
    assert whatsapp.FAKE.posted[-1]["template"]["name"] == "sign_in_code"
    with db.session() as s:
        s.get(ProfileMember, pid).invite_expires_at = db.now() - timedelta(seconds=1)
        s.commit()
    answer(client, link, expect=410)
    put_member(client, buyer, pid, contact="nobody@example.com")
    fresh = sent_link()
    answer(client, link, expect=404)
    assert answer(client, fresh, consent=False)["status"] == "declined"
    assert answer(client, fresh, consent=False)["status"] == "declined"
    assert client.delete(f"{API}/family/{pid}", headers=buyer).status_code == 204
    answer(client, fresh, expect=404)
    assert client.delete(f"{API}/family/{new_id()}", headers=buyer).status_code == 404


def test_the_invitation_names_who_invites_and_where_messages_go(client, buyer, notices, reach):
    buy(client, buyer, "family_monthly")
    pid = member(client, buyer)
    put_member(client, buyer, pid, contact="m@example.com")
    with db.session() as s:
        holder = subscription.holder_name(s, row(db.Profile).user_id)
    letter = email_providers.FAKE.sent[-1]["text"]  # in the holder's language: who invites, and who gets them
    assert holder != "-" and letter.count(holder) == 2
    seen = client.get(f"{API}/invites/{sent_link().rsplit('/', 1)[-1]}").json()
    assert seen["invited_by"] == holder and seen["status"] == "invited" and seen["about"]
    assert client.get(f"{API}/invites/nothing").status_code == 404


def test_an_unreachable_member_is_told_to_the_holder(client, buyer, monkeypatch, notices, reach):
    buy(client, buyer, "family_monthly")
    pid = member(client, buyer)

    def refused(*args, **kwargs):
        raise contract.ProviderError("bounced", permanent=True)

    monkeypatch.setattr(delivery, "send_invite", refused)
    assert put_member(client, buyer, pid, 503, contact="m@example.com")["detail"] == "contactUnreachable"


def test_a_holder_without_a_name_is_named_by_the_sign_in_address(client, buyer, monkeypatch, notices, reach):
    other = sign_in(client, monkeypatch, "noname@example.com")
    with db.session() as s:
        assert subscription.holder_name(s, uid(client, other)) == "noname@example.com"


def test_the_holder_cannot_be_the_members_contact(client, buyer, monkeypatch, notices, reach):
    buy(client, buyer, "family_monthly")
    pid = member(client, buyer)
    assert put_member(client, buyer, pid, 422)["detail"] == "contactNeeded"
    assert put_member(client, buyer, pid, 422, contact="mum")["detail"] == "contactNeeded"
    assert put_member(client, buyer, pid, 422, contact="User@Example.com")["detail"] == "ownContact"
    with db.session() as s:
        s.get(db.User, uid(client, buyer)).phone_hash = keyed_hash("phone:+918888888888")
        s.commit()
    assert put_member(client, buyer, pid, 422, contact="8888888888")["detail"] == "ownContact"
    assert count(ProfileMember) == 0 and not email_providers.FAKE.sent


def test_invitations_stop_with_the_flags_and_kill_switches(client, buyer, notices, reach):
    buy(client, buyer, "family_monthly")
    pid = member(client, buyer)
    put_member(client, buyer, pid, contact="m@example.com")
    link = sent_link()
    code = get_code(client, link)
    for flag in ("subscriptions", "email_notices"):
        with db.session() as s:
            s.merge(db.FeatureFlag(name=flag, enabled=False))
            s.commit()
        answer(client, link, code=code, expect=404)
        get_code(client, link, expect=404)
        with db.session() as s:
            s.merge(db.FeatureFlag(name=flag, enabled=True))
            s.commit()
    with db.session() as s:
        s.add(ChannelState(channel="whatsapp", killed=True, marketing_paused=False, quality=""))
        s.commit()
    assert put_member(client, buyer, pid, 503, contact="+917777777777")["detail"] == "contactUnreachable"
    email_providers.FAKE.fail = contract.ProviderError("down")
    put_member(client, buyer, pid, 503, contact="m@example.com")
    email_providers.FAKE.fail = None
    with db.session() as s:
        email_providers.suppress(s, "m@example.com", "bounce")
        s.commit()
    put_member(client, buyer, pid, 503, contact="m@example.com")
    assert not whatsapp.FAKE.posted
    assert answer(client, link, consent=False)["status"] == "declined"  # taking back always works


def test_member_rules(client, buyer, monkeypatch, notices, reach):
    buy(client, buyer, "family_monthly")
    me = row(db.Profile).id
    pid = member(client, buyer)
    other = sign_in(client, monkeypatch, "other@example.com")
    put_member(client, other, pid, 404)
    put_member(client, buyer, new_id(), 404)
    assert put_member(client, buyer, me, 409)["detail"] == "ownProfile"
    assert put_member(client, buyer, pid, 422, permission=False)["detail"] == "needPermission"
    assert put_member(client, buyer, pid, 422, is_minor=True)["detail"] == "ageMismatch"
    kid = member(client, buyer, CHILD, "मुलगा")
    assert put_member(client, buyer, kid, 422)["detail"] == "ageMismatch"
    assert put_member(client, buyer, kid, 422, is_minor=True)["detail"] == "parentNeeded"
    done = put_member(client, buyer, kid, is_minor=True, parent_name="Parent", parent_relation="mother")
    assert done == {"profile_id": kid, "status": "active", "is_minor": True}
    stored = row(ProfileMember, ProfileMember.profile_id == kid)
    assert stored.parent_consent_at and stored.consented_at is None and stored.parent_enc
    assert kid in eligible(client, buyer)
    put_member(client, buyer, kid, is_minor=True, parent_name="Parent", parent_relation="mother")
    for i in range(2):
        put_member(client, buyer, member(client, buyer, name=f"सदस्य{i}"), contact=f"s{i}@example.com")
    assert put_member(client, buyer, member(client, buyer, name="चौथा"), 409)["detail"] == "familyFull"
    client.delete("/api/v1/me/consents/storage", headers=buyer)
    assert put_member(client, buyer, pid, 422)["detail"] == "needConsent"


def test_a_minor_who_turns_eighteen_is_asked_themselves(client, buyer, notices):
    buy(client, buyer, "family_monthly")
    kid = member(client, buyer, CHILD)
    put_member(client, buyer, kid, is_minor=True, parent_name="P", parent_relation="guardian")
    with db.session() as s:
        privacy.purge(s)
        assert s.get(ProfileMember, kid).status == "active"
        assert subscription.lapse_minors(s, datetime(2034, 1, 1)) == 1
        s.commit()
    assert kid not in eligible(client, buyer)
    assert row(ProfileMember).is_minor is False


# -- messages ----------------------------------------------------------------------------------------------


def test_only_released_messages_are_read(client, buyer):
    me, pid = uid(client, buyer), row(db.Profile).id
    body = {"title": "Title", "kind": "pd_change"}
    with db.session() as s:
        for i, status in enumerate(("sent", "queued", "held", "planned", "sent")):
            s.add(UpdateMessage(id=f"m{i}", user_id=me, profile_id=pid, kind="pd_change", dedup_key=str(i),
                                send_on=datetime(2027, 1, 1 + i // 2), lang="mr", status=status,
                                data_enc=encrypt(body)))  # fmt: skip
        s.commit()
    page = client.get(f"{API}/messages", params={"limit": 2}, headers=buyer).json()
    assert [i["id"] for i in page["items"]] == ["m4", "m1"] and page["next_cursor"] == "m1"
    rest = client.get(f"{API}/messages", params={"limit": 2, "cursor": "m1"}, headers=buyer).json()
    assert [i["id"] for i in rest["items"]] == ["m0"] and rest["next_cursor"] is None
    assert client.get(f"{API}/messages", params={"cursor": "zz"}, headers=buyer).status_code == 404
    assert client.get(f"{API}/messages/m2", headers=buyer).status_code == 404
    one = client.get(f"{API}/messages/m1", headers=buyer).json()
    assert one["title"] == "Title" and one["id"] == "m1"
    read = row(UpdateMessage, UpdateMessage.id == "m1").read_at
    client.get(f"{API}/messages/m1", headers=buyer)
    assert row(UpdateMessage, UpdateMessage.id == "m1").read_at == read
    assert client.get(f"{API}/messages", headers=buyer).json()["items"][1]["read_at"]


def test_the_module_switch(client, buyer, notices):
    with db.session() as s:
        s.merge(db.FeatureFlag(name="subscriptions", enabled=False))
        s.commit()
    assert client.get(f"{API}/subscription", headers=buyer).status_code == 404
    assert client.post(f"{API}/sample", headers=buyer).status_code == 404
    assert client.post(f"{API}/delete-data", headers=buyer).status_code == 202  # a right, not a purchase


# -- deletion ----------------------------------------------------------------------------------------------


def test_data_is_deleted_48_hours_after_the_notice(client, buyer, notices):
    buy(client, buyer)
    ask(client, buyer)
    assert client.post(f"{API}/delete-data", headers=buyer).json()["detail"] == "activeSubscription"
    with db.session() as s:
        s.execute(m.Subscription.__table__.update().values(period_end=db.now() - timedelta(days=1)))
        s.commit()
    assert client.post(f"{API}/delete-data", headers=buyer).status_code == 409  # the mandate could still charge
    client.post("/api/v1/me/subscription/cancel", headers=buyer)
    me = uid(client, buyer)
    with db.session() as s:
        s.add(UpdateSend(user_id=me, channel="app", category="account", params_enc=encrypt({})))
        s.add(UpdateSettings(user_id=me))
        s.add(WhatsAppContact(phone_hash="h", user_id=me))
        s.commit()
    drain()
    notices.clear()
    first = client.post(f"{API}/delete-data", headers=buyer)
    assert first.status_code == 202
    assert client.post(f"{API}/delete-data", headers=buyer).json() == first.json()
    assert codes(notices) == ["dataDeletionNotice"]
    after = row(DeletionRequest).delete_after
    assert after - row(DeletionRequest).notice_at == timedelta(hours=48)
    drain(after - timedelta(minutes=1))
    assert count(db.Profile) == 1
    assert step(after) and not step(after)
    assert count(db.Profile) == 0 and count(DeletionRequest) == 0 and count(UpdateSettings) == 0
    assert count(WhatsAppContact) == 0 and count(UpdateSend) == 1 and row(UpdateSend).params_enc is None
    assert row(WrittenQuestion).data_enc is None and count(m.Invoice) == 1
    held = {c["purpose"] for c in client.get("/api/v1/me/consents", headers=buyer).json()["items"]
            if not c["withdrawn_at"]}  # fmt: skip
    assert "storage" not in held


def test_a_deletion_can_be_taken_back_or_is_dropped_on_buying_again(client, buyer, notices):
    client.post(f"{API}/sample", headers=buyer)
    assert client.post(f"{API}/delete-data", headers=buyer).status_code == 202
    assert client.delete(f"{API}/delete-data", headers=buyer).status_code == 204
    assert count(DeletionRequest) == 0
    client.post(f"{API}/delete-data", headers=buyer)
    buy(client, buyer)
    drain(row(DeletionRequest).delete_after)
    assert count(DeletionRequest) == 0 and count(db.Profile) == 1


def test_deleting_the_data_ends_the_free_month(client, buyer, notices):
    client.post(f"{API}/sample", headers=buyer)
    client.post(f"{API}/delete-data", headers=buyer)
    drain(row(DeletionRequest).delete_after)
    assert view(client, buyer)["grants"] == [] and count(FreeSample) == 1 and count(UpdateState) == 0


def test_what_another_worker_or_request_did_meanwhile_is_not_done_again(client, buyer, notices, monkeypatch):
    """The second look under the lock, after another worker or request got there first."""
    end = sub_row(buy(client, buyer, "seva_yearly", days=365)).period_end
    with db.session() as s, monkeypatch.context() as patch:  # the receipt's row appears between pick and lock
        patch.setattr(s, "scalar", lambda query: "there")
        assert subscription._receipt(s, db.now())
    drain()
    notices.clear()
    real = subscription._cycle

    def done(*args):
        cycle = real(*args)
        cycle.notice_at = cycle.reminder_at = db.now()
        return cycle

    with monkeypatch.context() as patch:
        patch.setattr(subscription, "_cycle", done)
        with db.session() as s:
            assert subscription._pre_debit(s, end - timedelta(hours=30))
            assert not subscription._reminder(s, end - timedelta(days=30))
        with db.session() as s:
            s.execute(RenewalCycle.__table__.update().values(reminder_at=None))
            s.commit()
            assert subscription._reminder(s, end - timedelta(days=3))
    assert not notices

    seen = calls(monkeypatch)
    with db.session() as s:  # a second request confirmed the skip between the two locks
        commit = s.commit

        def commit_then_confirm():
            commit()
            with db.session() as other:
                other.execute(RenewalCycle.__table__.update().values(skipped_at=db.now()))
                other.commit()
            monkeypatch.setattr(s, "commit", commit)

        monkeypatch.setattr(s, "commit", commit_then_confirm)
        assert subscription.skip_renewal(s, s.get(db.User, uid(client, buyer)))["confirmed"]
    assert seen == [] and not notices


# -- review findings on the change order --------------------------------------------------------------------


def whatsapp_person(client, headers, phone="+916666666666") -> str:
    with db.session() as s:
        me = s.get(db.User, uid(client, headers))
        me.phone_enc, me.phone_hash, me.lang = encrypt(phone), keyed_hash("phone:" + phone), "en"
        s.add(db.Consent(user_id=me.id, purpose="whatsapp_updates", version="1"))
        s.commit()
    return phone


def test_whatsapp_says_only_that_the_answer_is_ready(client, buyer, notices, reach):
    buy(client, buyer)
    phone = whatsapp_person(client, buyer)
    with db.session() as s:
        delivery.inbound(s, phone, "wamid.q1", "How will my health be this year?")
    assert count(WrittenQuestion) == 0  # not before the yes
    with db.session() as s:
        delivery.inbound(s, phone, "wamid.y1", "YES")
    answer_text = decrypt(row(WrittenQuestion).data_enc)["answer"]
    body = whatsapp.FAKE.posted[-1]["text"]["body"]
    assert "https://app.example.com/#/updates/questions" in body and len(body) < 200
    assert answer_text[:40] not in body


def test_the_daily_closing_keeps_a_plan_whose_renewal_was_skipped(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()
    calls(monkeypatch)
    skip(client, buyer)
    drain(end + timedelta(days=1, hours=1))
    nxt = subscription._after(end, {"period_days": 30})
    with db.session() as s:
        assert reconcile.daily(s, end + timedelta(days=4))
    assert sub_row(sub).status == "active"
    notices.clear()
    drain(nxt - timedelta(hours=30))
    assert codes(notices) == ["preDebitNotice"]
    with db.session() as s:  # the debit never came: now it is over
        assert reconcile.daily(s, nxt + timedelta(days=4))
    assert sub_row(sub).status == "expired"


def test_after_a_skip_the_next_debit_is_announced_and_can_be_cancelled(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()
    calls(monkeypatch)
    skip(client, buyer)
    drain(end + timedelta(days=1, hours=1))
    nxt = subscription._after(end, {"period_days": 30})
    later = end + timedelta(days=3)
    monkeypatch.setattr(subscription, "now", lambda: later)
    shown = view(client, buyer)
    assert shown["status"] == "active" and shown["next_debit"]["at"] == nxt.isoformat() + "Z"
    assert not shown["next_debit"]["skip_requested"]
    notices.clear()
    assert drain(nxt - timedelta(hours=49)) == 0
    assert drain(nxt - timedelta(hours=47)) == 1 and drain(nxt - timedelta(hours=30)) == 0
    assert codes(notices) == ["preDebitNotice"] and notices[0][2]["at"] == nxt.isoformat() + "Z"
    assert skip(client, buyer)["at"] == nxt.isoformat() + "Z"  # it can be skipped again
    monkeypatch.setattr(subscription, "now", lambda: nxt + timedelta(hours=1))
    after = subscription._after(nxt, {"period_days": 30})
    assert view(client, buyer)["next_debit"]["at"] == after.isoformat() + "Z"
    monkeypatch.setattr(subscription, "now", lambda: later)
    assert client.post("/api/v1/me/subscription/cancel", headers=buyer).status_code == 200
    assert not sub_row(sub).mandate_live and view(client, buyer)["next_debit"] is None


def test_a_later_skip_keeps_the_mandate_paused(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer)
    end = sub_row(sub).period_end
    drain()
    seen = calls(monkeypatch)
    skip(client, buyer)
    monkeypatch.setattr(subscription, "now", lambda: end + timedelta(hours=1))  # before the resume
    second = skip(client, buyer)
    assert second["at"] == subscription._after(end, {"period_days": 30}).isoformat() + "Z"
    drain(end + timedelta(days=1, hours=1))
    assert "POST resume" not in seen


def test_months_and_years_end_on_a_real_day():
    assert subscription._after(datetime(2027, 1, 31), {"period_days": 30}) == datetime(2027, 2, 28)
    assert subscription._after(datetime(2027, 12, 5), {"period_days": 30}) == datetime(2028, 1, 5)
    assert subscription._after(datetime(2028, 2, 29), {"period_days": 365}) == datetime(2029, 2, 28)


def test_a_charge_long_after_checkout_still_gets_its_receipt(client, buyer, notices):
    data = buy(client, buyer, pay=False)
    with db.session() as s:
        s.execute(m.Payment.__table__.update().values(created_at=db.now() - timedelta(days=10)))
        s.commit()
    charge(client, sub_row(data).provider_ref, 9900, 30)
    drain()
    assert codes(notices) == ["paymentReceipt"]


def test_deleting_data_needs_a_recent_sign_in(client, buyer, notices, monkeypatch):
    monkeypatch.setattr(deps, "RECENT_SECONDS", -1)
    assert client.post(f"{API}/delete-data", headers=buyer).json()["detail"] == "recentSignInNeeded"
    assert count(DeletionRequest) == 0


def test_a_new_account_on_the_same_address_gets_no_second_free_month(client, monkeypatch, plans, notices):
    first = sign_in(client, monkeypatch)
    assert client.post(f"{API}/sample", headers=first).status_code == 201
    with db.session() as s:
        me = s.get(db.User, uid(client, first))
        me.phone_hash = keyed_hash("phone:+915555555555")  # added after the month began
        s.commit()
        privacy.delete_account(s, me)
    again = sign_in(client, monkeypatch)
    assert view(client, again)["sample"]["available"] is False
    assert client.post(f"{API}/sample", headers=again).json()["detail"] == "sampleUsed"
    other = sign_in(client, monkeypatch, "second@example.com")
    with db.session() as s:
        s.get(db.User, uid(client, other)).phone_hash = keyed_hash("phone:+915555555555")
        s.commit()
    assert client.post(f"{API}/sample", headers=other).json()["detail"] == "sampleUsed"


def test_editing_birth_details_keeps_what_was_sent(client, buyer, notices):
    me, pid = uid(client, buyer), row(db.Profile).id
    month = datetime(2027, 3, 1)

    def event(on):
        return {"kind": "pd_change", "date": on, "planet": "Jupiter"}

    with db.session() as s:
        for mid, status, on in (("sent", "sent", 1), ("held", "held", 15), ("wait", "queued", 22)):
            body = {"events": [event(f"2027-03-{on:02d}")]}
            s.add(UpdateMessage(id=mid, user_id=me, profile_id=pid, kind="pd_change", dedup_key=mid, lang="mr",
                                send_on=month.replace(day=on), status=status, data_enc=encrypt(body)))  # fmt: skip
        used = [f"{contract.Event(**event(f'2027-03-{d:02d}')).key}@2027-03-{d:02d}" for d in (1, 15, 22)]
        s.add(UpdateState(profile_id=pid, user_id=me, checked_on=month, data_enc=encrypt(
            {"since": "2027-01-01", "used": [*used, "digest@2027-03"]})))  # fmt: skip
        s.add(UpdateSend(user_id=me, message_id="wait", channel="app", category="marketing"))
        s.commit()
    body = {"name": "A", "birth": {**BIRTH, "birth_time": "08:01:00"}, "relation": "self"}
    assert client.put(f"/api/v1/profiles/{pid}", json=body, headers=buyer).status_code == 200
    with db.session() as s:
        assert [r.id for r in s.scalars(select(UpdateMessage))] == ["sent"]
        assert decrypt(s.get(UpdateState, pid).data_enc)["used"] == [used[0], "digest@2027-03"]  # the sent ones
        assert s.scalars(select(UpdateSend)).one().status == "skipped"


def test_the_reminder_still_comes_after_a_skipped_yearly_renewal(client, buyer, notices, monkeypatch):
    sub = buy(client, buyer, "seva_yearly", days=365)
    end = sub_row(sub).period_end
    calls(monkeypatch)
    drain()
    skip(client, buyer)
    drain(end + timedelta(days=2))  # the mandate is resumed and the next debit stored
    later = row(RenewalCycle, RenewalCycle.debit_at > end).debit_at
    notices.clear()
    drain(later - timedelta(days=30))
    assert "renewalReminder" not in codes(notices)
    drain(later - timedelta(days=6))
    drain(later - timedelta(days=5))
    assert codes(notices).count("renewalReminder") == 1
    [params] = [p for _, c, p in notices if c == "renewalReminder"]
    assert params["at"].startswith(f"{later:%Y-%m-%d}") and params["renews"]
