"""Regression tests of the independent review's major money defects, MON-01 to MON-07 (docs/review/
INDEPENDENT_REVIEW.md). PostgreSQL through the `client` fixture of test_money."""

import logging
from datetime import datetime, timedelta

import pytest
from sqlalchemy import func, select, text

from backend.app import config, db
from backend.app.consult import billing, earnings
from backend.app.consult import models as c
from backend.app.money import core, gateway, invoices, reconcile
from backend.app.money import models as m
from backend.tests.test_appointments import book, step, switch
from backend.tests.test_appointments import settings as appointment_settings
from backend.tests.test_consult import (
    API,
    account,
    act,
    beat,
    both,
    clock,
    get_session,
    make_payouts,
    ok,
    onboard,
    paid_session,
    payout_action,
    presence,
    quiet_ticker,
    request,
    start,
)
from backend.tests.test_consult import settings as payout_settings
from backend.tests.test_money import (
    admin,
    alerts,
    balance,
    books_agree,
    captured,
    client,
    count,
    hook,
    key,
    order,
    profile,
    recharge,
    refund,
    trusted_web,
    uid,
    user,
)

__all__ = ["admin", "client", "clock", "quiet_ticker", "trusted_web", "user"]


@pytest.fixture
def pair(client, monkeypatch, admin, user, clock):
    switch("appointments")
    astro, astro_id = onboard(client, monkeypatch, admin)
    hours = [{"weekday": d, "start": "10:00", "end": "22:00"} for d in range(7)]
    ok(client.post(f"{API}/astrologer/availability", json={"slots": hours}, headers=astro))
    return client, user, astro, astro_id, clock, admin


def provider_refund(client, pay_id, amount, refund_id="rfnd_dash"):
    hook(client, "refund.processed", {"refund": {"id": refund_id, "payment_id": pay_id, "amount": amount}})


def payment_of(pay_id) -> m.Payment:
    with db.session() as s:
        return s.scalars(select(m.Payment).where(m.Payment.provider_payment_id == pay_id)).one()


def earned() -> int:
    with db.session() as s:
        return s.scalar(select(func.coalesce(func.sum(c.Earning.gross_paise), 0)))


# -- MON-01: a provider refund of held credit ------------------------------------------------------------------


def test_refunded_credit_held_by_an_appointment_never_returns(pair):
    client, user, astro, astro_id, _, _ = pair
    paid = recharge(client, user, 30000)
    row = book(client, user, astro_id, pay="prepay")
    provider_refund(client, paid["pay_id"], 30000)
    step(client, user, row["id"], "cancel")
    assert balance(client, user) == 0 and account("suspense") == 0 and account("session_hold") == 0
    assert "refundExceedsCredit" in alerts()
    books_agree()
    assert request(client, user, astro_id, expect=409)["detail"] == "walletBalanceLow"


def test_a_session_on_refunded_credit_pays_only_what_was_used(pair):
    client, user, astro, astro_id, clock, _ = pair
    paid = recharge(client, user, 30000)
    one = start(client, user, astro, astro_id)
    beat(100, clock, pings=both(one))
    provider_refund(client, paid["pay_id"], 30000)
    beat(80, clock, pings=both(one))
    act(client, user, one, "end")
    assert get_session(one).cost_paise == 3000 == earned()
    assert balance(client, user) == 0 and account("suspense") == -3000  # the loss is what was used, no more
    books_agree()


@pytest.mark.parametrize(("returned", "fee", "left"), [(30000, 0, 0), (25000, 5000, 0), (10000, 15000, 5000)])
def test_no_late_fee_out_of_returned_money(pair, returned, fee, left):
    client, user, _, astro_id, clock, admin = pair
    appointment_settings(client, admin, late_cancel_fee_bps=5000)
    paid = recharge(client, user, 30000)
    row = book(client, user, astro_id, pay="prepay")
    provider_refund(client, paid["pay_id"], returned)
    clock.at = datetime(2026, 12, 25, 10, 0)  # half an hour before the start
    assert step(client, user, row["id"], "cancel")["fee_paise"] == fee == earned()
    assert balance(client, user) == left
    books_agree()


def test_a_refund_that_fails_later_gives_the_clawed_credit_back(pair):
    client, user, _, astro_id, _, _ = pair
    paid = recharge(client, user, 30000)
    row = book(client, user, astro_id, pay="prepay")
    provider_refund(client, paid["pay_id"], 30000)
    step(client, user, row["id"], "cancel")
    assert balance(client, user) == 0
    hook(client, "refund.failed", {"refund": {"id": "rfnd_dash", "payment_id": paid["pay_id"], "amount": 30000}})
    assert balance(client, user) == 30000 and account("suspense") == 0
    books_agree()


def test_a_rejected_staff_refund_does_not_bring_back_returned_credit(pair, monkeypatch):
    client, user, _, astro_id, _, admin = pair
    paid = recharge(client, user, 50000)
    row = book(client, user, astro_id, pay="prepay")  # 30000 held
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda *a: ("rfnd_ours", "pending"))
    refund(client, admin, paid["payment_id"], 20000)  # the rest of the lot is set aside
    provider_refund(client, paid["pay_id"], 30000)
    hook(client, "refund.failed", {"refund": {"id": "rfnd_ours", "payment_id": paid["pay_id"], "amount": 20000}})
    assert balance(client, user) == 0
    step(client, user, row["id"], "cancel")
    assert balance(client, user) == 20000  # 500 paid, 300 returned
    books_agree()


def test_a_wallet_purchase_refunded_after_the_recharge_was_returned(client, user, admin, trusted_web):
    paid = recharge(client, user, 50000)
    made = order(client, user, profile(client, user), pay_with="wallet")
    cost = 50000 - balance(client, user)
    provider_refund(client, paid["pay_id"], 50000)
    with db.session() as s:
        bought = s.scalar(select(m.Payment.id).where(m.Payment.provider == "wallet"))
    refund(client, admin, bought, cost)
    assert made and balance(client, user) == 0 and account("suspense") == 0
    books_agree()


def test_promotional_credit_owes_nothing_when_it_returns(pair):
    client, user, _, astro_id, _, admin = pair
    ok(client.post("/api/v1/admin/adjustments", json={"user_id": uid(client, user), "amount_paise": 30000,
                   "reason": "goodwill"}, headers={**admin, **key()}), 201)  # fmt: skip
    step(client, user, book(client, user, astro_id, pay="prepay")["id"], "cancel")
    assert balance(client, user) == 30000
    books_agree()


def test_a_rejected_refund_of_stray_money_touches_no_lot(client, user, admin, monkeypatch):
    paid = recharge(client, user, 30000)
    captured(client, paid, "pay_second")  # a second charge on the same order buys nothing
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda *a: ("rfnd_no", "failed"))
    refund(client, admin, payment_of("pay_second").id, 30000)
    assert balance(client, user) == 30000
    books_agree()


# -- MON-02: chargebacks ------------------------------------------------------------------------------------


def dispute_event(client, stage, paid, amount=30000, dispute_id="disp_1", expect=200):
    payment = {"id": paid["pay_id"], "order_id": paid["gateway"]["order_id"], "amount": paid["amount_paise"]}
    return hook(client, f"payment.dispute.{stage}", {"payment": payment, "dispute": {
        "id": dispute_id, "payment_id": paid["pay_id"], "amount": amount}}, expect=expect)  # fmt: skip


def test_a_dispute_won_before_it_was_announced_takes_nothing(client, user):
    paid = recharge(client, user, 30000)
    dispute_event(client, "won", paid)
    dispute_event(client, "created", paid)
    dispute_event(client, "won", paid)
    assert balance(client, user) == 30000
    dispute_event(client, "lost", paid)
    assert balance(client, user) == 30000 and "chargebackLost" in alerts()


def test_a_chargeback_freezes_then_takes_the_credit_once(client, user, admin):
    paid = recharge(client, user, 30000)
    dispute_event(client, "created", paid)
    dispute_event(client, "under_review", paid)
    assert balance(client, user) == 0 and "chargeback" in alerts()
    assert count(m.Refund) == 1 and payment_of(paid["pay_id"]).status == "paid"
    assert client.post("/api/v1/admin/refunds", json={"payment_id": paid["payment_id"], "amount_paise": 100,
                       "reason": "again"}, headers={**admin, **key()}).status_code == 409  # fmt: skip
    with db.session() as s:
        later = db.now() + timedelta(days=2)
        assert [code for code, _ in reconcile._problems(s, later)] == ["chargebackOpen"]
        waiting = s.scalar(select(m.Refund.id))
        assert core.retry_refund(s, waiting).status == "pending"
    dispute_event(client, "lost", paid)
    dispute_event(client, "lost", paid)
    assert payment_of(paid["pay_id"]).status == "refunded" and count(m.CreditNote) == 1
    assert balance(client, user) == 0 and "chargebackLost" in alerts()
    books_agree()
    dispute_event(client, "won", paid)  # won on appeal
    dispute_event(client, "closed", paid)
    assert balance(client, user) == 30000 and payment_of(paid["pay_id"]).status == "paid"
    assert "chargebackWon" in alerts()
    books_agree()


def test_a_chargeback_won_releases_the_credit_and_one_of_used_credit_waits_for_the_hold(pair):
    client, user, _, astro_id, _, _ = pair
    paid = recharge(client, user, 30000)
    dispute_event(client, "created", paid)
    dispute_event(client, "won", paid)
    assert balance(client, user) == 30000
    row = book(client, user, astro_id, pay="prepay")
    dispute_event(client, "created", paid, dispute_id="disp_2")
    step(client, user, row["id"], "cancel")
    assert balance(client, user) == 0
    books_agree()
    dispute_event(client, "won", paid, dispute_id="disp_2")
    assert balance(client, user) == 30000 and account("suspense") == 0
    books_agree()


def test_chargebacks_that_arrive_out_of_order_or_too_late(client, user, admin):
    paid = recharge(client, user, 30000)
    dispute_event(client, "won", paid, dispute_id="disp_0")  # nothing was taken
    assert balance(client, user) == 30000 and count(m.Refund) == 1  # only the record that it is closed
    dispute_event(client, "lost", paid, amount=0, dispute_id="disp_3")  # no amount: the whole payment
    assert balance(client, user) == 0 and payment_of(paid["pay_id"]).status == "refunded"
    dispute_event(client, "created", paid, dispute_id="disp_4")
    assert "refundTooLarge" in alerts() and count(m.Refund) == 2
    with db.session() as s:
        with pytest.raises(core.Retry):
            core.chargeback(s, "razorpay", "pay_unknown", "disp_5", 100, "open")
        core.chargeback(s, "razorpay", "pay_unknown", "disp_5", 100, "open", aged=True)
        s.commit()
    assert "orphanChargeback" in alerts()
    books_agree()


# -- MON-03: money taken but never told ---------------------------------------------------------------------


def age_payments():
    with db.session() as s:
        s.execute(text("UPDATE payments SET created_at = created_at - interval '2 hours'"))
        s.commit()


def gateway_took(monkeypatch, *captures):
    monkeypatch.setattr(gateway.Razorpay, "order_status", lambda self, ref: "paid")
    monkeypatch.setattr(gateway.Razorpay, "captured_payments", lambda self, ref: list(captures))


@pytest.mark.parametrize("failed_first", [False, True])
def test_reconciliation_captures_what_the_gateway_took(client, user, admin, monkeypatch, failed_first):
    waiting = recharge(client, user, 30000, pay=False)
    if failed_first:
        hook(client, "payment.failed", {"payment": {"id": "pay_x", "order_id": waiting["gateway"]["order_id"]}})
    age_payments()
    gateway_took(monkeypatch, ("pay_late", 30000, "INR"))
    with db.session() as s:
        assert reconcile.run(s).alerts == 0
    assert balance(client, user) == 30000 and "captureRecovered" in alerts() and count(m.Invoice) == 1
    captured(client, waiting, "pay_late")  # the webhook arrives after all
    assert balance(client, user) == 30000
    books_agree()


def test_staff_can_check_a_payment_with_the_gateway(client, user, admin, monkeypatch):
    waiting = recharge(client, user, 30000, pay=False)
    check = lambda pid, who=admin: client.post(f"/api/v1/admin/payments/{pid}/check", headers=who)  # noqa: E731
    assert check(waiting["payment_id"]).json() == {
        "payment_id": waiting["payment_id"], "captured": False, "status": "created"}  # fmt: skip
    monkeypatch.setattr(gateway.Razorpay, "order_status", lambda self, ref: "paid")
    assert check(waiting["payment_id"]).json()["captured"] is False  # paid, but nothing captured yet
    gateway_took(monkeypatch, ("pay_staff", 30000, "INR"))
    assert check(waiting["payment_id"]).json()["status"] == "paid"
    assert check(waiting["payment_id"]).json()["status"] == "paid" and balance(client, user) == 30000
    assert count(m.ReconciliationAlert, m.ReconciliationAlert.code == "captureRecovered") == 1
    assert check("nothing").status_code == 404
    assert check(waiting["payment_id"], user).status_code in (403, 404)
    with db.session() as s:
        s.get(m.Payment, waiting["payment_id"]).provider = "play"
        s.commit()
    assert check(waiting["payment_id"]).json()["detail"] == "notGatewayOrder"
    with db.session() as s:
        row = s.get(m.Payment, waiting["payment_id"])
        row.provider, row.user_id = "razorpay", uid(client, admin)
        s.commit()
    assert check(waiting["payment_id"]).json()["detail"] == "notYourself"
    with db.session() as s:
        s.get(m.Payment, waiting["payment_id"]).user_id = uid(client, user)
        s.commit()
    monkeypatch.setattr(gateway.Razorpay, "order_status", lambda self, ref: 1 / 0)
    assert check(waiting["payment_id"]).status_code == 503


def test_recovery_survives_a_silent_gateway_and_none(client, user, admin, monkeypatch, caplog):
    recharge(client, user, 30000, pay=False)
    age_payments()
    monkeypatch.setattr(gateway.Razorpay, "order_status", lambda self, ref: 1 / 0)
    with db.session() as s, caplog.at_level(logging.WARNING):
        reconcile.missed_captures(s, db.now())
    assert "not recovered" in caplog.text
    monkeypatch.setenv("PAYMENT_GATEWAY", "")
    config.get_settings.cache_clear()
    with db.session() as s:
        reconcile.missed_captures(s, db.now())
    assert balance(client, user) == 0


def test_only_captured_payments_of_an_order_count():
    reply = {"items": [{"id": "p1", "amount": 5, "status": "failed"},
                       {"id": "p2", "amount": 7, "status": "captured", "currency": "INR"}]}  # fmt: skip
    seen = []
    rzp = gateway.Razorpay("k", "s", "w", lambda k, s, method, path, body, idem: seen.append(path) or reply)
    assert rzp.captured_payments("order_1") == [("p2", 7, "INR")] and seen == ["/orders/order_1/payments"]
    fake = gateway.Razorpay("k", "s", "w", gateway._fake_call)
    assert fake.captured_payments("order_1") == [] and fake.transfer_status("trf_1") == "processed"


# -- MON-04: transfers that did not go through --------------------------------------------------------------


def due_payout(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    payout_settings(client, admin)
    recharge(client, user, 50000)
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    return client, admin, make_payouts(client, admin)[0]


def transfer_is(monkeypatch, status):
    monkeypatch.setattr(gateway.Razorpay, "transfer", lambda self, *a: ("trf_1", status))


def payout_status(payout_id) -> str:
    with db.session() as s:
        return s.get(c.Payout, payout_id).status


def transfer_event(client, name, payout_id="", transfer_id="trf_1"):
    hook(client, name, {"transfer": {"id": transfer_id, "notes": {"payout": payout_id} if payout_id else []}})


def test_a_failed_transfer_is_never_paid(pair, monkeypatch):
    client, admin, first = due_payout(pair, monkeypatch)
    transfer_is(monkeypatch, "failed")
    assert payout_action(client, admin, first, "release")["status"] == "failed"
    assert "payoutFailed" in alerts() and account("astro_payable") == 2100 and account("gateway") == -50000
    books_agree()
    assert make_payouts(client, admin)  # owed again


def test_a_processing_transfer_waits_and_is_asked_about(pair, monkeypatch):
    client, admin, first = due_payout(pair, monkeypatch)
    transfer_is(monkeypatch, "pending")
    assert payout_action(client, admin, first, "release")["status"] == "processing"
    monkeypatch.setattr(gateway.Razorpay, "transfer", lambda *a: pytest.fail("sent again"))
    monkeypatch.setattr(gateway.Razorpay, "transfer_status", lambda self, ref: 1 / 0)
    assert payout_action(client, admin, first, "release")["status"] == "processing"
    monkeypatch.setattr(gateway.Razorpay, "transfer_status", lambda self, ref: "pending")
    assert payout_action(client, admin, first, "release")["status"] == "processing"
    books_agree()
    monkeypatch.setattr(gateway.Razorpay, "transfer_status", lambda self, ref: "processed")
    assert payout_action(client, admin, first, "release")["status"] == "paid"
    books_agree()


def test_transfer_webhooks_settle_and_unsettle_a_payout(pair, monkeypatch):
    client, admin, first = due_payout(pair, monkeypatch)
    transfer_is(monkeypatch, "created")
    payout_action(client, admin, first, "release")
    transfer_event(client, "transfer.processed", first)
    assert payout_status(first) == "paid"
    transfer_event(client, "transfer.failed", transfer_id="trf_other", payout_id=first)  # not the one booked
    assert payout_status(first) == "paid"
    transfer_event(client, "transfer.failed")  # found by the transfer's id alone
    assert payout_status(first) == "failed" and account("astro_payable") == 2100
    transfer_event(client, "transfer.failed")
    assert account("astro_payable") == 2100
    books_agree()
    transfer_event(client, "transfer.failed", transfer_id="trf_nobody")
    assert "unknownTransfer" in alerts()
    with db.session() as s:
        earnings.transfer_event(s, first, "trf_1", "pending")  # nothing to learn from this
        assert s.get(c.Payout, first).status == "failed"


# -- MON-05: the tax export is in India time ----------------------------------------------------------------


def test_the_tax_export_takes_india_dates(client, user, admin, monkeypatch):
    monkeypatch.setattr(invoices, "now", lambda: datetime(2027, 3, 31, 20, 0))  # 01:30 on 1 April in India
    paid = recharge(client, user, 30000)
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda self, *a: ("rfnd_1", "processed"))
    refund(client, admin, paid["payment_id"], 10000)
    export = lambda a, b: client.get(f"/api/v1/admin/money/tax.csv?start={a}&end={b}",  # noqa: E731
                                     headers=admin).text.splitlines()[1:]
    assert export("2027-03-01", "2027-03-31") == []
    april = export("2027-04-01", "2027-04-30")
    assert [row.split(",")[0:4:3] for row in april] == [["invoice", "2027-04-01"], ["credit_note", "2027-04-01"]]
    assert "/27-28/" in april[0]


# -- MON-06: the client's own disconnects -------------------------------------------------------------------


@pytest.fixture
def talking(pair):
    client, user, astro, astro_id, clock, admin = pair
    recharge(client, user, 50000)
    return client, user, astro, astro_id, clock, admin, start(client, user, astro, astro_id)


def away(one, clock, seconds, back=True):
    presence(one, "user", False)
    beat(seconds, clock, pings=[(one, "astrologer")])
    if back:
        presence(one, "user")


def test_disconnecting_again_and_again_ends_the_session(talking):
    client, user, _, _, clock, _, one = talking
    hops = 0
    while get_session(one).state == "active" and hops < 12:
        beat(5, clock, pings=both(one))
        away(one, clock, 100)
        hops += 1
    s = get_session(one)
    assert (s.state, s.end_reason, hops) == ("ended", "graceExpired", 4)
    assert s.billed_seconds == 60 and (s.ended_at - s.started_at).total_seconds() < 400
    books_agree()


def test_the_astrologers_drop_is_not_the_clients(talking):
    client, user, _, _, clock, _, one = talking
    for _ in range(4):
        presence(one, "astrologer", False)
        beat(100, clock, pings=[(one, "user")])
        presence(one, "astrologer")
    away(one, clock, 100, back=False)
    presence(one, "astrologer", False)
    presence(one, "user")  # back before the astrologer: the wait from here is not the client's
    beat(10, clock, pings=[(one, "user")])
    presence(one, "astrologer")
    away(one, clock, 100)
    away(one, clock, 90)
    assert get_session(one).state == "active"


@pytest.mark.parametrize("closer", ["tick", "return"])
def test_a_client_away_past_the_budget_is_ended_and_not_billed_for_it(talking, client, closer):
    admin, clock, one = talking[5], talking[4], talking[6]
    ok(client.put(f"{API}/admin/consult/settings", json={"key": "max_client_paused_seconds", "value": 60},
                  headers=admin))  # fmt: skip
    beat(30, clock, pings=both(one))
    presence(one, "user", False)
    if closer == "tick":
        beat(80, clock, pings=[(one, "astrologer")])
    else:
        beat(50, clock, pings=[(one, "astrologer")])
        clock.pass_(15)  # back before the clock has looked again
        presence(one, "user")
    s = get_session(one)
    assert (s.state, s.end_reason, s.billed_seconds) == ("ended", "graceExpired", 60)
    books_agree()


def test_a_budget_of_nothing_ends_at_the_first_disconnect(talking, client):
    admin, clock, one = talking[5], talking[4], talking[6]
    ok(client.put(f"{API}/admin/consult/settings", json={"key": "max_client_paused_seconds", "value": 0},
                  headers=admin))  # fmt: skip
    beat(30, clock, pings=both(one))
    presence(one, "user", False)
    assert get_session(one).state == "ended" and billing.clock() == get_session(one).ended_at


# -- MON-07: the billing router applies to real-time sessions -----------------------------------------------


@pytest.mark.parametrize(("platform", "row"), [("web", "realtime_session"), ("ios", "realtime_session"),
                                               ("android", "wallet_recharge")])  # fmt: skip
def test_a_blocked_route_refuses_sessions_and_appointments(pair, platform, row):
    client, user, _, astro_id, _, admin = pair
    recharge(client, user, 100000)
    ok(client.put("/api/v1/admin/billing/routes", json={"product_type": row, "platform": platform,
                  "path": "blocked"}, headers=admin))  # fmt: skip
    assert request(client, user, astro_id, expect=409, platform=platform)["detail"] == "paymentPathBlocked"
    assert book(client, user, astro_id, expect=409, platform=platform)["detail"] == "paymentPathBlocked"
    assert balance(client, user) == 100000


def test_a_reversal_reads_the_transfer_first():
    """Razorpay does not deduplicate reversals: after a lost reply a repeat must find nothing left to do."""

    def reversal(transfer):
        sent = []

        def call(k, s, method, path, body, idem):
            sent.append((method, path, body))
            return transfer

        gateway.Razorpay("k", "s", "w", call).reverse_transfer("trf_1", "p1")
        return [(path, body) for method, path, body in sent if method == "POST"]

    path = "/transfers/trf_1/reversals"
    assert reversal({"status": "processed", "amount": 700, "amount_reversed": 0}) == [(path, {})]
    part = {"status": "partially_reversed", "amount": 700, "amount_reversed": 200}
    assert reversal(part) == [(path, {"amount": 500})]
    assert reversal({"status": "reversed", "amount": 700, "amount_reversed": 700}) == []
    assert reversal({"status": "processed", "amount": 700, "amount_reversed": 700}) == []


def test_a_reversed_transfer_is_not_left_waiting(pair, monkeypatch):
    client, admin, first = due_payout(pair, monkeypatch)
    transfer_is(monkeypatch, "pending")
    payout_action(client, admin, first, "release")
    monkeypatch.setattr(gateway.Razorpay, "transfer_status", lambda self, ref: "partially_reversed")
    assert payout_action(client, admin, first, "release")["status"] == "processing"
    assert payout_action(client, admin, first, "release")["status"] == "processing"
    with db.session() as s:
        code = m.ReconciliationAlert.code == "payoutPartlyReversed"
        rows = s.scalars(select(m.ReconciliationAlert).where(code)).all()
    assert len(rows) == 1
    monkeypatch.setattr(gateway.Razorpay, "transfer_status", lambda self, ref: "reversed")
    assert payout_action(client, admin, first, "release")["status"] == "failed"
    assert account("astro_payable") == 2100 and account("gateway") == -50000
    books_agree()
