# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""M5: booked appointments and their money: hold, prepay, start, cancel, reschedule, no-show, reminders."""

from datetime import datetime, timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from backend.app import db
from backend.app.consult import appointments, billing, earnings
from backend.app.consult import models as c
from backend.app.consult.privacy import delete_blocker
from backend.app.security import new_id
from backend.tests.test_calls import fake, switch  # noqa: F401 - fixtures
from backend.tests.test_consult import (  # noqa: F401 - fixtures
    API,
    account,
    act,
    clock,
    detail,
    get_session,
    held,
    ok,
    onboard,
    presence,
    quiet_ticker,
    refused,
)
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    alerts,
    balance,
    books_agree,
    client,
    key,
    needs_pg,
    profile,
    recharge,
    sign_in,
    uid,
    user,
)

RATE = 1000
# the clock starts at 09:00 UTC on Wednesday 2026-12-23 = 14:30 IST; hours below are IST, every day
SLOT = "2026-12-25T10:30:00Z"  # 16:00 IST, two days ahead
LATER = "2026-12-25T11:00:00Z"


def naive(text):
    return datetime.fromisoformat(text.replace("Z", ""))


@pytest.fixture
def pair(client, monkeypatch, admin, user, clock):
    switch("appointments")
    astro, astro_id = onboard(client, monkeypatch, admin)
    hours = [{"weekday": d, "start": "10:00", "end": "22:00"} for d in range(7)]
    ok(client.post(f"{API}/astrologer/availability", json={"slots": hours}, headers=astro))
    recharge(client, user, 100000)
    return client, user, astro, astro_id, clock, admin


def book(client, person, astro_id, expect=201, start=SLOT, headers=None, **body):
    body = {"astrologer_id": astro_id, "start": start, "platform": "web", **body}
    return ok(client.post(f"{API}/appointments", json=body, headers={**person, **(headers or key())}), expect)


def step(client, person, appointment_id, action, expect=200, **kwargs):
    return ok(client.post(f"{API}/appointments/{appointment_id}/{action}", headers=person, **kwargs), expect)


def settings(client, admin, **changes):
    with db.session() as s:
        current = appointments.settings(s)
    ok(client.put(f"{API}/admin/consult/settings", json={"key": "appointments", "value": current | changes},
                  headers=admin))  # fmt: skip


def run_due():
    with db.session() as s:
        appointments.run_due(s)


def get(appointment_id):
    with db.session() as s:
        return s.get(c.Appointment, appointment_id)


def codes(client, person):
    return [n["code"] for n in ok(client.get(f"{API}/notifications", headers=person))["items"]]


def test_slots_show_the_grid_the_prices_and_the_terms(pair):
    client, user, astro, astro_id, clock, admin = pair
    reply = ok(client.get(f"{API}/appointments/slots?astrologer_id={astro_id}", headers=user))
    assert reply["slot_minutes"] == 30 and reply["pay"] == {"hold": 5 * RATE, "prepay": 30 * RATE}
    assert reply["terms"]["free_cancel_hours"] == 24
    # one hour of lead: the first slot is 15:30 IST today
    assert reply["slots"][0] == "2026-12-23T10:00:00Z" and SLOT in reply["slots"]
    assert max(reply["slots"]) <= "2027-01-06T09:00:00Z"
    book(client, user, astro_id)
    assert SLOT not in ok(client.get(f"{API}/appointments/slots?astrologer_id={astro_id}", headers=user))["slots"]
    for query in ("astrologer_id=nobody", f"astrologer_id={astro_id}&type=voice"):
        assert client.get(f"{API}/appointments/slots?{query}", headers=user).status_code == 404
    switch("appointments", on=False)
    refused(client.get(f"{API}/appointments/slots?astrologer_id={astro_id}", headers=user), 404, "featureOff")


def test_booking_reserves_the_money_once_and_a_slot_cannot_be_taken_twice(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    headers = key()
    row = book(client, user, astro_id, headers=headers)
    assert (row["status"], row["held_paise"], row["pay"]) == ("booked", 5 * RATE, "hold")
    assert book(client, user, astro_id, headers=headers)["id"] == row["id"]
    assert balance(client, user) == 100000 - 5 * RATE and held(row["id"]) == 5 * RATE
    other = sign_in(client, monkeypatch, "second@example.com")
    recharge(client, other, 100000)
    refused(client.post(f"{API}/appointments", json={"astrologer_id": astro_id, "start": SLOT, "platform": "web"},
                        headers={**other, **key()}), 409, "slotTaken")  # fmt: skip
    pre = book(client, other, astro_id, start=LATER, pay="prepay")
    assert pre["held_paise"] == 30 * RATE and balance(client, other) == 100000 - 30 * RATE
    assert "appointmentBooked" in codes(client, astro)
    books_agree()
    assert not {a for a in alerts() if "Mismatch" in a}


def test_booking_checks(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    body = {"astrologer_id": astro_id, "start": SLOT, "platform": "web"}

    def post(changes, person=user):
        return client.post(f"{API}/appointments", json=body | changes, headers={**person, **key()})

    refused(post({"start": "2026-12-25T10:40:00Z"}), 409, "slotNotOffered")
    refused(post({"start": "2026-12-23T09:30:00Z"}), 409, "slotNotOffered")  # inside the lead time
    assert post({"astrologer_id": "nobody"}).status_code == 404
    assert post({"profile_id": "nobody"}).status_code == 404
    refused(post({"profile_id": profile(client, user)}), 422, "shareConsentNeeded")
    refused(post({"type": "voice"}), 404, "featureOff")
    assert post({}, astro).status_code == 404  # not oneself
    broke = sign_in(client, monkeypatch, "broke@example.com")
    refused(post({}, broke), 409, "walletBalanceLow")
    settings(client, admin, payment_modes=["prepay"])
    refused(post({"pay": "hold"}), 422, "payModeNotAllowed")
    with db.session() as s:
        assert s.scalar(select(c.Appointment.id)) is None
    assert balance(client, user) == 100000


def test_the_unique_index_refuses_a_double_booking(pair):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    for column in ("user_id", "astrologer_id"):
        with db.session() as s:
            first = s.get(c.Appointment, row["id"])
            copy = {x.key: getattr(first, x.key) for x in c.Appointment.__table__.columns}
            other = "astrologer_id" if column == "user_id" else "user_id"
            s.add(c.Appointment(**copy | {"id": new_id(), other: new_id()}))
            with pytest.raises(Exception, match="(?i)unique"):
                s.flush()


@needs_pg
def test_two_people_book_one_slot_at_the_same_time(pair, monkeypatch):
    import threading

    client, user, astro, astro_id, clock, admin = pair
    other = sign_in(client, monkeypatch, "second@example.com")
    recharge(client, other, 100000)
    replies, gate = [], threading.Barrier(2)

    def go(person):
        gate.wait()
        body = {"astrologer_id": astro_id, "start": SLOT, "platform": "web"}
        replies.append(client.post(f"{API}/appointments", json=body, headers={**person, **key()}).status_code)

    threads = [threading.Thread(target=go, args=(p,)) for p in (user, other)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sorted(replies) == [201, 409]
    books_agree()


def test_start_moves_the_reserved_money_into_the_session(pair):
    client, user, astro, astro_id, clock, admin = pair
    shared = profile(client, user)
    row = book(client, user, astro_id, pay="prepay", profile_id=shared, share_consent=True)
    step(client, user, row["id"], "join", 409)  # too early
    clock.at = naive(SLOT) - timedelta(minutes=5)
    step(client, astro, row["id"], "start", 409)  # the client is not here
    step(client, user, row["id"], "join")
    step(client, user, row["id"], "start", 403)
    started = step(client, astro, row["id"], "start")
    session_id = started["session_id"]
    assert started["status"] == "started" and step(client, astro, row["id"], "start")["session_id"] == session_id
    s = get_session(session_id)
    assert (s.state, s.hold_paise >= 30 * RATE, s.rate_paise) == ("accepted", True, RATE)
    assert held(row["id"]) == 0 and held(session_id) == s.hold_paise
    assert detail(client, user, session_id)["shared_profile"]
    presence(session_id, "user")
    presence(session_id, "astrologer")
    clock.pass_(20)
    presence(session_id, "user")
    act(client, user, session_id, "end")
    assert detail(client, user, session_id)["cost_paise"] == RATE
    assert balance(client, user) == 100000 - RATE
    step(client, user, row["id"], "cancel", 409)
    run_due()
    assert get(row["id"]).status == "completed"
    books_agree()
    assert not {a for a in alerts() if "Mismatch" in a}


def test_start_refusals(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    clock.at = naive(SLOT)
    step(client, user, row["id"], "join")
    stranger = sign_in(client, monkeypatch, "stranger@example.com")
    step(client, stranger, row["id"], "join", 404)
    assert client.get(f"{API}/appointments/{row['id']}", headers=stranger).status_code == 404
    other = sign_in(client, monkeypatch, "second@example.com")
    recharge(client, other, 100000)
    busy = ok(client.post(f"{API}/sessions", json={"astrologer_id": astro_id, "platform": "web"},
                          headers={**other, **key()}), 201)  # fmt: skip
    step(client, astro, row["id"], "start", 409)  # the astrologer is in another session
    assert held(row["id"]) == 5 * RATE and get(row["id"]).status == "booked"
    act(client, other, busy["id"], "end")
    with db.session() as s:
        s.get(c.Astrologer, astro_id).kyc_status = "pending"
        s.commit()
    step(client, astro, row["id"], "start", 409)
    with db.session() as s:
        s.get(c.Astrologer, astro_id).kyc_status = "verified"
        s.add(c.Block(user_id=uid(client, user), blocked_user_id=s.get(c.Astrologer, astro_id).user_id))
        s.commit()
    step(client, astro, row["id"], "start", 404)


def test_cancel_is_free_early_and_costs_the_fee_late(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=5000)
    early = book(client, user, astro_id)
    assert step(client, user, early["id"], "cancel")["fee_paise"] == 0
    assert step(client, user, early["id"], "cancel")["status"] == "cancelled"  # repeating changes nothing
    assert balance(client, user) == 100000
    row = book(client, user, astro_id)
    clock.at = naive(SLOT) - timedelta(hours=3)
    assert ok(client.get(f"{API}/appointments/{row['id']}", headers=user))["late_cancel_fee_paise"] == 2500
    assert step(client, user, row["id"], "cancel")["fee_paise"] == 2500
    assert balance(client, user) == 100000 - 2500 and held(row["id"]) == 0
    assert account("astro_payable") == 2500 - 750
    books_agree()
    assert not {a for a in alerts() if "Mismatch" in a}


def test_an_astrologer_cancels_without_cost_and_the_client_not_after_the_start(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=10000)
    row = book(client, user, astro_id)
    clock.at = naive(SLOT) + timedelta(minutes=1)
    step(client, user, row["id"], "cancel", 409)
    assert step(client, astro, row["id"], "cancel")["fee_paise"] == 0
    assert balance(client, user) == 100000


def test_reschedule_rules(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=10000, max_reschedules=2)
    row = book(client, user, astro_id)
    book(client, user, astro_id, start=LATER)
    move = lambda to, expect=200: step(client, user, row["id"], "reschedule", expect, json={"start": to})  # noqa: E731
    move(LATER, 409)  # taken
    move("2026-12-25T10:40:00Z", 409)
    step(client, astro, row["id"], "reschedule", 403, json={"start": LATER})
    assert move(SLOT)["reschedules"] == 0  # the same time
    moved = move("2026-12-26T10:30:00Z")
    assert moved["start_at"] == "2026-12-26T10:30:00Z" and moved["reschedules"] == 1
    clock.at = naive("2026-12-26T10:30:00Z") - timedelta(hours=5)  # late: moving does not escape the late fee
    move("2026-12-30T10:30:00Z")
    move("2026-12-31T10:30:00Z", 409)  # two moves are the most
    assert step(client, user, row["id"], "cancel")["fee_paise"] == 5 * RATE
    move("2026-12-31T10:30:00Z", 409)
    second = book(client, user, astro_id, start="2026-12-27T10:30:00Z")
    clock.at = naive("2026-12-27T10:30:00Z") - timedelta(hours=1)
    step(client, user, second["id"], "reschedule", 409, json={"start": "2026-12-28T10:30:00Z"})


def test_reminders_go_once(pair):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    run_due()
    assert "appointmentReminder" not in codes(client, user)
    for before, total in ((timedelta(hours=23), 1), (timedelta(hours=23), 1), (timedelta(minutes=50), 2)):
        clock.at = naive(SLOT) - before
        run_due()
        assert codes(client, user).count("appointmentReminder") == total
    assert codes(client, astro).count("appointmentReminder") == 2
    assert get(row["id"]).reminders == 3


@pytest.mark.parametrize(
    ("joined", "status", "fee"),
    [((), "missed", 0), (("astro",), "no_show_user", 2500), (("user",), "no_show_astrologer", 0),
     (("user", "astro"), "no_show_astrologer", 0)],
)  # fmt: skip
def test_no_show_rules(pair, joined, status, fee):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000, astrologer_no_show_strike=True)
    row = book(client, user, astro_id)
    clock.at = naive(SLOT)
    for side in joined:
        step(client, {"user": user, "astro": astro}[side], row["id"], "join")
    clock.pass_(9 * 60)
    run_due()
    assert get(row["id"]).status == "booked"
    clock.pass_(2 * 60)
    run_due()
    run_due()
    found = get(row["id"])
    assert (found.status, found.fee_paise, found.held_paise) == (status, fee, 0)
    assert balance(client, user) == 100000 - fee
    with db.session() as s:
        strikes = len(s.scalars(select(c.AstrologerStrike)).all())
    assert strikes == (status == "no_show_astrologer")
    step(client, astro, row["id"], "start", 409)
    books_agree()
    assert not {a for a in alerts() if "Mismatch" in a}


def test_a_switched_off_module_charges_no_fee_and_keeps_cancelling(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=10000)
    row, second = book(client, user, astro_id), book(client, user, astro_id, start=LATER)
    switch("appointments", on=False)
    step(client, user, second["id"], "cancel")
    clock.at = naive(SLOT)
    step(client, astro, row["id"], "join")
    step(client, astro, row["id"], "start", 404)
    clock.pass_(3600)
    run_due()
    assert get(row["id"]).status == "missed" and balance(client, user) == 100000


def test_a_call_appointment_needs_the_call_switch(pair, fake):
    client, user, astro, astro_id, clock, admin = pair
    switch("consult_voice")
    ok(client.put(f"{API}/astrologer/rates", json={"voice": 2000}, headers=astro))
    row = book(client, user, astro_id, type="voice")
    assert row["held_paise"] == 10000
    clock.at = naive(SLOT)
    step(client, user, row["id"], "join")
    switch("consult_voice", on=False)
    step(client, astro, row["id"], "start", 404)
    switch("consult_voice")
    session_id = step(client, astro, row["id"], "start")["session_id"]
    assert get_session(session_id).type == "voice"


def test_block_suspension_and_deletion(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=10000, free_cancel_hours=72)
    row = book(client, user, astro_id)
    for person in (user, astro):
        with db.session() as s:
            found = delete_blocker(s, s.get(db.User, uid(client, person)))
        assert found == "appointmentBooked"
    ok(client.post(f"{API}/blocks", json={"astrologer_id": astro_id}, headers=user), 201)
    assert get(row["id"]).fee_paise == 5 * RATE  # the client blocked at short notice
    other = sign_in(client, monkeypatch, "second@example.com")
    recharge(client, other, 100000)
    second = book(client, other, astro_id, start=LATER)
    ok(client.post(f"{API}/admin/astrologers/{astro_id}/decision", json={"action": "suspend", "reason": "review"},
                   headers=admin))  # fmt: skip
    assert (get(second["id"]).status, get(second["id"]).fee_paise, balance(client, other)) == ("cancelled", 0, 100000)
    books_agree()


def test_lists_for_both_sides_and_an_export(pair):
    client, user, astro, astro_id, clock, admin = pair
    a, b = book(client, user, astro_id), book(client, user, astro_id, start=LATER)
    mine = ok(client.get(f"{API}/appointments?limit=1", headers=user))
    assert [x["id"] for x in mine["items"]] == [b["id"]] and mine["next_cursor"] == 1
    calendar = ok(client.get(f"{API}/appointments?as=astrologer", headers=astro))["items"]
    assert [x["id"] for x in calendar] == [a["id"], b["id"]] and calendar[0]["as"] == "astrologer"
    assert client.get(f"{API}/appointments?as=astrologer", headers=user).status_code == 404


def test_reconciliation_reports_a_hold_that_does_not_add_up(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=10000, free_cancel_hours=72)
    row, second = book(client, user, astro_id), book(client, user, astro_id, start=LATER)
    step(client, user, second["id"], "cancel")
    with db.session() as s:
        s.get(c.Appointment, row["id"]).held_paise += 1
        s.get(c.Appointment, second["id"]).fee_paise += 1
        s.commit()
        found = set(earnings.problems(s, billing.clock()))
    assert {("sessionHoldMismatch", row["id"]), ("sessionEarningMismatch", second["id"])} <= found


def test_a_row_being_cancelled_by_others_is_left_alone(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    step(client, user, row["id"], "cancel")
    with db.session() as s:
        real = s.scalars

        def stale(query):
            monkeypatch.setattr(s, "scalars", real)
            return type("R", (), {"all": lambda self: [row["id"]]})()

        monkeypatch.setattr(s, "scalars", stale)
        appointments.cancel_between(s, billing.clock(), "", c.Appointment.id == row["id"])
    with db.session() as s, pytest.raises(HTTPException):
        found = s.get(c.Appointment, row["id"])
        found.status = "missed"
        appointments.cancel(s, found, "user", billing.clock())


def test_the_index_stands_behind_the_overlap_check(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    book(client, user, astro_id)
    later = book(client, user, astro_id, start=LATER)
    monkeypatch.setattr(appointments, "_taken", lambda *a: False)  # as if the check had been raced
    refused(client.post(f"{API}/appointments", json={"astrologer_id": astro_id, "start": SLOT, "platform": "web"},
                        headers={**user, **key()}), 409, "slotTaken")  # fmt: skip
    refused(client.post(f"{API}/appointments/{later['id']}/reschedule", json={"start": SLOT}, headers=user), 409,
            "slotTaken")  # fmt: skip
    assert balance(client, user) == 100000 - 10 * RATE
    books_agree()


def test_the_clock_leaves_running_and_just_started_times_alone(pair):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    clock.at = naive(SLOT) + timedelta(minutes=1)
    run_due()  # past the start, inside the grace, the 60-minute reminder already due: none is sent late
    assert get(row["id"]).status == "booked" and "appointmentReminder" not in codes(client, user)
    step(client, user, row["id"], "join")
    step(client, astro, row["id"], "start")
    run_due()
    assert get(row["id"]).status == "started"


def test_the_clock_leaves_a_row_cancelled_meanwhile(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    real = appointments.locked

    def cancelled_first(session, appointment_id):
        step(client, user, appointment_id, "cancel")
        return real(session, appointment_id)

    monkeypatch.setattr(appointments, "locked", cancelled_first)
    clock.at = naive(SLOT) - timedelta(minutes=50)
    monkeypatch.setattr(billing, "clock", lambda: naive(SLOT) - timedelta(days=2))  # the cancellation is early
    with db.session() as s:
        appointments.run_due(s, clock.at)
    monkeypatch.setattr(appointments, "locked", real)
    assert get(row["id"]).status == "cancelled" and "appointmentReminder" not in codes(client, user)
