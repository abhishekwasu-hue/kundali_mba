# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""M5: booked appointments and their money: hold, prepay, start, cancel, reschedule, no-show, reminders."""

from datetime import datetime, timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from backend.app import db, worker
from backend.app.consult import appointments, billing, earnings
from backend.app.consult import models as c
from backend.app.consult.privacy import delete_blocker
from backend.app.money import ledger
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
        assert found == "appointmentOpen"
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
        monkeypatch.setattr(appointments, "locked", real)
        step(client, user, appointment_id, "cancel")
        return real(session, appointment_id)

    monkeypatch.setattr(appointments, "locked", cancelled_first)
    with db.session() as s:
        appointments.run_due(s, naive(SLOT) - timedelta(minutes=50))
    assert get(row["id"]).status == "cancelled" and "appointmentReminder" not in codes(client, user)


# -- review fixes ----------------------------------------------------------------------------------------------


def due_sessions():
    with db.session() as s:
        billing.run_due(s)


def open_at_start(pair, *joined, minutes=0, **book_args):
    """A booked appointment with both sides in, started at the slot (plus `minutes`)."""
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id, **book_args)
    clock.at = naive(SLOT) + timedelta(minutes=minutes)
    step(client, user, row["id"], "join")
    step(client, astro, row["id"], "join")
    started = step(client, astro, row["id"], "start")
    for side in joined:
        presence(started["session_id"], side)
    return row["id"], started["session_id"]


def pass_to(clock, minutes, pings=(), session_id=None):
    while clock.at < naive(SLOT) + timedelta(minutes=minutes):
        clock.pass_(20)
        for side in pings:
            presence(session_id, side)
        due_sessions()


def settled(appointment_id, client, user, status, fee):
    row = get(appointment_id)
    assert (row.status, row.fee_paise, row.held_paise) == (status, fee, 0)
    assert balance(client, user) == 100000 - fee
    books_agree()
    assert not {a for a in alerts() if "Mismatch" in a}


@pytest.mark.parametrize(
    ("joined", "minutes", "status", "fee"),
    [((), 0, "cancelled", 2000), (("astro",), 0, "cancelled", 2500), (("user",), 1, "cancelled", 0),
     ((), 30, "missed", 2000), (("astro",), 30, "no_show_user", 2500), (("user",), 30, "no_show_astrologer", 0)],
)  # fmt: skip
def test_a_block_at_or_after_the_start_is_never_a_free_refund(pair, joined, minutes, status, fee):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=4000, user_no_show_fee_bps=5000)
    row = book(client, user, astro_id)
    clock.at = naive(SLOT)
    for side in joined:
        step(client, {"user": user, "astro": astro}[side], row["id"], "join")
    clock.pass_(minutes * 60)
    ok(client.post(f"{API}/blocks", json={"astrologer_id": astro_id}, headers=user), 201)
    settled(row["id"], client, user, status, fee)


@pytest.mark.parametrize(
    ("pings", "status", "fee"),
    [(("astrologer",), "no_show_user", 2500), (("user",), "no_show_astrologer", 0), ((), "missed", 0)],
)  # fmt: skip
def test_a_started_appointment_with_nothing_billed_goes_by_who_was_there(pair, pings, status, fee):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000, astrologer_no_show_strike=True)
    appointment_id, session_id = open_at_start(pair, *pings)
    pass_to(clock, 8, pings, session_id)
    assert get_session(session_id).state == "accepted"  # waited for until the no-show time, not just the grace
    pass_to(clock, 11, pings, session_id)
    assert get_session(session_id).state == "ended"
    settled(appointment_id, client, user, status, fee)


@pytest.mark.parametrize(
    ("who", "present", "minutes", "status", "fee"),
    [("astrologer", "astrologer", 0, "no_show_astrologer", 0), ("astrologer", "user", -5, "cancelled", 0),
     ("user", "user", 0, "cancelled", 0), ("user", "astrologer", 0, "no_show_user", 2500),
     ("user", "astrologer", -5, "cancelled", 0)],
)  # fmt: skip
def test_a_started_appointment_ended_early(pair, who, present, minutes, status, fee):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000)
    appointment_id, session_id = open_at_start(pair, present, minutes=minutes)
    act(client, {"user": user, "astrologer": astro}[who], session_id, "end")
    settled(appointment_id, client, user, status, fee)


@pytest.mark.parametrize(
    ("how", "status", "fee"),
    [("clientBlocks", "no_show_user", 2500), ("astrologerBlocks", "no_show_astrologer", 0),
     ("suspended", "cancelled", 0), ("providerDown", "missed", 0), ("serverAway", "missed", 0)],
)  # fmt: skip
def test_other_ways_a_started_appointment_ends_with_nothing_billed(pair, how, status, fee):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000)
    appointment_id, session_id = open_at_start(pair, "astrologer")
    if how == "clientBlocks":
        ok(client.post(f"{API}/blocks", json={"astrologer_id": astro_id}, headers=user), 201)
    elif how == "astrologerBlocks":
        ok(client.post(f"{API}/blocks", json={"session_id": session_id}, headers=astro), 201)
    elif how == "suspended":
        ok(client.post(f"{API}/admin/astrologers/{astro_id}/decision",
                       json={"action": "suspend", "reason": "review"}, headers=admin))  # fmt: skip
    elif how == "providerDown":
        with db.session() as s:
            s.add(c.SessionEvent(session_id=session_id, kind="provider_down", at=clock.at))
            s.commit()
        pass_to(clock, 11, ("astrologer",), session_id)
    else:
        clock.pass_(11 * 60)
        due_sessions()
    settled(appointment_id, client, user, status, fee)


def test_a_client_who_waited_and_moved_on_is_not_charged_without_a_start(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=10000)
    row = book(client, user, astro_id)
    clock.at = naive(SLOT) - timedelta(minutes=5)
    step(client, user, row["id"], "join")
    clock.at = naive(SLOT) + timedelta(minutes=8)
    with db.session() as s:
        s.add(c.ConsultSession(id=new_id(), user_id=uid(client, user), astrologer_id=new_id(), rate_paise=RATE,
                               type="chat", platform="web", state="requested", billing_unit="second",
                               created_at=clock.at))  # fmt: skip
        s.commit()
    clock.at = naive(SLOT) + timedelta(minutes=9, seconds=54)
    step(client, astro, row["id"], "join")
    with db.session() as s:
        assert appointments._outcome(s, s.get(c.Appointment, row["id"])) == ("no_show_astrologer", 0)


def test_a_late_astrologer_cannot_earn_the_no_show_fee_from_a_client_who_moved_on(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=10000)
    row = book(client, user, astro_id)
    clock.at = naive(SLOT) - timedelta(minutes=5)
    step(client, user, row["id"], "join")
    clock.at = naive(SLOT) + timedelta(minutes=8)
    with db.session() as s:
        s.add(c.ConsultSession(id=new_id(), user_id=uid(client, user), astrologer_id=new_id(), rate_paise=RATE,
                               type="chat", platform="web", state="requested", billing_unit="second",
                               created_at=clock.at))  # fmt: skip
        s.commit()
    clock.at = naive(SLOT) + timedelta(minutes=9, seconds=54)
    step(client, astro, row["id"], "start", 409)
    with db.session() as s:
        assert appointments._outcome(s, s.get(c.Appointment, row["id"])) == ("missed", 0)


def test_a_late_client_is_not_the_astrologers_no_show(pair):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    clock.at = naive(SLOT) + timedelta(minutes=9)
    step(client, astro, row["id"], "join")
    step(client, user, row["id"], "join")
    clock.pass_(120)
    run_due()
    settled(row["id"], client, user, "missed", 0)


@pytest.mark.parametrize(
    ("code", "noted", "status"),
    [("callsUnavailable", "outage", "missed"), ("walletBalanceLow", "clientBusy", "missed"),
     ("sessionBusy", "clientBusy", "missed"), ("sessionBusy", "astrologerBusy", "no_show_astrologer"),
     ("userNotHere", "", "no_show_user")],
)  # fmt: skip
def test_a_start_that_failed_is_remembered(pair, monkeypatch, code, noted, status):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    clock.at = naive(SLOT)
    if code != "userNotHere":
        step(client, user, row["id"], "join")
    if noted == "clientBusy" and code == "sessionBusy":
        with db.session() as s:
            s.add(c.ConsultSession(id=new_id(), user_id=uid(client, user), astrologer_id=new_id(), rate_paise=RATE,
                                   type="chat", platform="web", state="requested", billing_unit="second",
                                   created_at=clock.at))  # fmt: skip
            s.commit()

    def fails(*_):
        raise HTTPException(409, code)

    monkeypatch.setattr(appointments, "start", fails)
    step(client, astro, row["id"], "start", 409)
    assert get(row["id"]).start_failed == noted and get(row["id"]).astrologer_joined_at
    with db.session() as s:
        s.query(c.ConsultSession).delete()
        s.commit()
    clock.pass_(11 * 60)
    run_due()
    assert get(row["id"]).status == status
    with db.session() as s:  # outside the window nothing is noted
        appointments.start_failed(s, row["id"], "callsUnavailable", clock.at)
    assert get(row["id"]).start_failed == noted


def test_the_rules_shown_at_booking_stay_and_a_fee_can_be_disputed(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=4000)
    row, free = book(client, user, astro_id), book(client, user, astro_id, start=LATER)
    settings(client, admin, late_cancel_fee_bps=10000, free_cancel_hours=0)
    step(client, user, free["id"], "cancel")  # early: no fee
    clock.at = naive(SLOT) - timedelta(hours=3)
    assert step(client, user, row["id"], "cancel")["fee_paise"] == 2000
    view = ok(client.get(f"{API}/appointments/{row['id']}", headers=user))
    assert view["can_dispute"] and view["dispute"] is None
    said = {"reason": "the astrologer asked me to cancel"}
    step(client, astro, row["id"], "dispute", 403, json=said)
    step(client, user, free["id"], "dispute", 409, json=said)  # nothing was charged
    found = step(client, user, row["id"], "dispute", 201, json=said)
    assert step(client, user, row["id"], "dispute", 201, json=said)["id"] == found["id"]
    with db.session() as s:
        astrologer = s.get(c.Astrologer, astro_id)
        with pytest.raises(HTTPException) as closed:
            earnings.settle_final(s, astrologer, "pay", clock.at + timedelta(days=60))
        assert closed.value.detail == "disputeOpen"
        assert earnings.create_payouts(s, clock.at + timedelta(days=60)) == []
    path = f"{API}/admin/disputes/{found['id']}"
    shown = ok(client.get(f"{path}/transcript", headers=admin))
    assert shown["items"] == [] and shown["cost_paise"] == 2000
    refused(client.post(f"{path}/resolve", json={"refund_paise": 3000, "note": "why"}, headers={**admin, **key()}), 409,
            "refundTooLarge")  # fmt: skip
    ok(client.post(f"{path}/resolve", json={"refund_paise": 1500, "note": "half"}, headers={**admin, **key()}))
    refused(client.post(f"{path}/resolve", json={"refund_paise": 0, "note": "why"}, headers={**admin, **key()}), 409,
            "disputeResolved")  # fmt: skip
    assert balance(client, user) == 100000 - 500
    view = ok(client.get(f"{API}/appointments/{row['id']}", headers=user))
    assert (view["refunded_paise"], view["dispute"]["status"], view["can_dispute"]) == (1500, "refunded", False)
    assert "disputeResolved" in codes(client, user)
    books_agree()
    assert not {a for a in alerts() if "Mismatch" in a}


def test_a_fee_dispute_has_a_window(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=4000)
    row = book(client, user, astro_id)
    clock.at = naive(SLOT) - timedelta(hours=3)
    step(client, user, row["id"], "cancel")
    clock.pass_(40 * 86400)
    step(client, user, row["id"], "dispute", 409, json={"reason": "too late"})


def extend(client, person, session_id, what="", expect=200, headers=None, **body):
    path = f"{API}/sessions/{session_id}/extend{what}"
    return ok(client.post(path, json=body or None, headers={**person, **(headers or key())}), expect)


def test_a_prepaid_appointment_ends_at_the_slot_unless_extended(pair):
    client, user, astro, astro_id, clock, admin = pair
    appointment_id, session_id = open_at_start(pair, "user", "astrologer", pay="prepay")
    assert detail(client, user, session_id)["ends_by"] == "2026-12-25T11:00:00Z"
    extend(client, astro, session_id, expect=403, minutes=5)
    extend(client, astro, session_id, "/accept", expect=409)  # nothing was asked for
    pass_to(clock, 29, ("user", "astrologer"), session_id)
    assert get_session(session_id).hold_paise == 30 * RATE and get_session(session_id).low_warned
    headers = key()
    asked = extend(client, user, session_id, headers=headers, minutes=10)
    assert (asked["extension_minutes"], asked["ends_by"]) == (10, "2026-12-25T11:00:00Z")  # not yet
    assert detail(client, astro, session_id)["extension_minutes"] == 10
    extend(client, user, session_id, "/accept", expect=403)
    extend(client, astro, session_id, "/decline")
    assert detail(client, user, session_id)["extension_minutes"] == 0
    extend(client, user, session_id, minutes=10)
    headers = key()
    assert extend(client, astro, session_id, "/accept", headers=headers)["ends_by"] == "2026-12-25T11:10:00Z"
    extend(client, astro, session_id, "/accept", headers=headers)  # the same request again adds nothing
    assert get(appointment_id).end_at == naive("2026-12-25T11:10:00Z")
    pass_to(clock, 39, ("user", "astrologer"), session_id)
    assert get_session(session_id).state == "active" and get_session(session_id).hold_paise == 40 * RATE
    pass_to(clock, 41, ("user", "astrologer"), session_id)
    s = get_session(session_id)
    assert (s.state, s.cost_paise) == ("ended", 40 * RATE) and s.end_reason in ("slotEnded", "reservedUsed")
    assert balance(client, user) == 100000 - 40 * RATE and get(appointment_id).status == "completed"
    extend(client, user, session_id, expect=409, minutes=5)
    books_agree()


@pytest.mark.parametrize("whose", ["astrologer", "client"])
def test_an_extension_stops_at_the_next_booking(pair, monkeypatch, admin, whose):
    client, user, astro, astro_id, clock, _ = pair
    other_id = astro_id
    if whose == "astrologer":
        person = sign_in(client, monkeypatch, "second@example.com")
        recharge(client, person, 100000)
    else:
        person = user
        other, other_id = onboard(client, monkeypatch, admin, address="astro2@example.com")
        hours = [{"weekday": d, "start": "10:00", "end": "22:00"} for d in range(7)]
        ok(client.post(f"{API}/astrologer/availability", json={"slots": hours}, headers=other))
    later = book(client, person, other_id, start=LATER)  # right after this slot
    appointment_id, session_id = open_at_start(pair, "user", "astrologer", pay="prepay")
    refused(client.post(f"{API}/sessions/{session_id}/extend", json={"minutes": 10}, headers={**user, **key()}),
            409, "extendClash")  # fmt: skip
    step(client, person, later["id"], "cancel")
    book(client, person, other_id, start="2026-12-25T11:30:00Z")
    assert extend(client, user, session_id, minutes=60)["extension_minutes"] == 30
    extend(client, astro, session_id, "/accept")
    assert get(appointment_id).end_at == naive("2026-12-25T11:30:00Z")
    with db.session() as s:  # the time given away is taken in the calendar
        assert appointments._taken(s, naive(LATER), naive(LATER) + timedelta(minutes=30),
                                   c.Appointment.astrologer_id == astro_id)  # fmt: skip


def test_a_booking_made_while_the_astrologer_thinks_shortens_the_extension(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    appointment_id, session_id = open_at_start(pair, "user", "astrologer", pay="prepay")
    extend(client, user, session_id, minutes=60)
    person = sign_in(client, monkeypatch, "second@example.com")
    recharge(client, person, 100000)
    book(client, person, astro_id, start="2026-12-25T11:30:00Z")
    assert extend(client, astro, session_id, "/accept")["ends_by"] == "2026-12-25T11:30:00Z"


def test_a_prepaid_appointment_started_early_stops_at_the_reserved_amount(pair):
    client, user, astro, astro_id, clock, admin = pair
    appointment_id, session_id = open_at_start(pair, "user", "astrologer", pay="prepay", minutes=-10)
    pass_to(clock, 25, ("user", "astrologer"), session_id)
    s = get_session(session_id)
    assert (s.state, s.cost_paise, s.end_reason) == ("ended", 30 * RATE, "reservedUsed")
    books_agree()


def test_an_extension_needs_the_money(pair):
    client, user, astro, astro_id, clock, admin = pair
    appointment_id, session_id = open_at_start(pair, pay="prepay")
    with db.session() as s:
        s.get(c.ConsultSession, session_id).rate_paise = 10_000_000
        s.commit()
    refused(client.post(f"{API}/sessions/{session_id}/extend", json={"minutes": 5}, headers={**user, **key()}),
            409, "walletBalanceLow")  # fmt: skip


def test_a_raised_minimum_does_not_stop_a_booked_start(pair):
    client, user, astro, astro_id, clock, admin = pair
    row = book(client, user, astro_id)
    ok(client.put(f"{API}/admin/consult/settings", json={"key": "min_minutes", "value": 15}, headers=admin))
    with db.session() as s:
        ledger.spend(s, uid(client, user), 95000, "realtime_session", "web", txn_id=new_id(), other="revenue",
                     kind="spend")  # fmt: skip
        s.commit()
    clock.at = naive(SLOT)
    step(client, user, row["id"], "join")
    session_id = step(client, astro, row["id"], "start")["session_id"]
    assert get_session(session_id).hold_paise == 5 * RATE


def test_one_appointment_that_fails_does_not_hold_back_the_others(pair, monkeypatch, caplog):
    client, user, astro, astro_id, clock, admin = pair
    first, second = book(client, user, astro_id), book(client, user, astro_id, start=LATER)
    real = appointments._missed

    def one_fails(session, row, at):
        if row.id == first["id"]:
            row.status = "half"
            raise RuntimeError("secret")
        real(session, row, at)

    monkeypatch.setattr(appointments, "_missed", one_fails)
    clock.at = naive(LATER) + timedelta(minutes=11)
    run_due()
    assert (get(first["id"]).status, get(second["id"]).status) == ("booked", "missed")
    assert "could not be processed" in caplog.text and "secret" not in caplog.text


def test_a_failing_worker_step_leaves_the_others_running(client, monkeypatch, caplog):
    done = []

    def broken(_):
        raise RuntimeError("secret")

    class Once:
        def is_set(self):
            return bool(done)

        def wait(self, _):
            done.append("waited")

    monkeypatch.setattr(billing, "run_due", broken)
    monkeypatch.setattr(appointments, "run_due", lambda s: done.append("appointments"))
    worker.run_forever(Once())
    assert done[0] == "appointments" and "worker step _bill failed" in caplog.text and "secret" not in caplog.text


def test_the_client_is_locked_before_the_calendar_is_checked(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    seen = []
    real = appointments._taken
    monkeypatch.setattr(appointments, "_taken", lambda *a: seen.append("check") or real(*a))
    from sqlalchemy.orm import Session

    get_ = Session.get

    def spy(self, entity, ident, **kwargs):
        if kwargs.get("with_for_update"):
            seen.append(entity.__name__)
        return get_(self, entity, ident, **kwargs)

    monkeypatch.setattr(Session, "get", spy)
    book(client, user, astro_id)
    assert seen[:3] == ["User", "Astrologer", "check"]


def test_a_prepaid_appointment_started_late_warns_of_the_slot_end(pair):
    client, user, astro, astro_id, clock, admin = pair
    appointment_id, session_id = open_at_start(pair, "user", "astrologer", pay="prepay", minutes=5)
    pass_to(clock, 29, ("user", "astrologer"), session_id)
    assert get_session(session_id).state == "active" and get_session(session_id).low_warned
    pass_to(clock, 31, ("user", "astrologer"), session_id)
    s = get_session(session_id)
    assert (s.state, s.end_reason, s.cost_paise) == ("ended", "slotEnded", 25 * RATE)
    books_agree()


def test_the_worker_goes_on_after_a_job_and_after_a_broken_round(client, monkeypatch, caplog):
    rounds = []

    class Twice:
        def is_set(self):
            return len(rounds) >= 2

        def wait(self, _):
            rounds.append("waited")

    did = iter([True, False, False])
    monkeypatch.setattr(worker.alerts, "run_one", lambda s: next(did, False))
    real = worker.db.session
    calls_made = []

    def sometimes():
        calls_made.append(1)
        if len(calls_made) == 3:
            raise RuntimeError("no database")
        return real()

    monkeypatch.setattr(worker.db, "session", sometimes)
    worker.run_forever(Twice())
    assert len(calls_made) >= 3 and "worker loop error" in caplog.text


def test_nothing_starts_or_is_billed_past_the_end_of_a_prepaid_slot(pair):
    client, user, astro, astro_id, clock, admin = pair
    appointment_id, session_id = open_at_start(pair, "user", pay="prepay")
    clock.at = naive(SLOT) + timedelta(minutes=31)
    with db.session() as s:  # the clock has not looked yet: the other side arrives after the slot
        row = billing.locked(s, session_id)
        row.heartbeat_at = row.user_seen_at = clock.at
        s.commit()
    presence(session_id, "astrologer")
    assert get_session(session_id).state == "accepted"
    due_sessions()
    s = get_session(session_id)
    assert (s.state, s.cost_paise) == ("ended", 0)
    books_agree()


def test_attendance_is_judged_when_it_ends_not_by_one_sighting(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000)
    appointment_id, session_id = open_at_start(pair, "user")  # the client looks in once and goes
    presence(session_id, "user", False)
    pass_to(clock, 11, ("astrologer",), session_id)
    settled(appointment_id, client, user, "no_show_user", 2500)


def test_an_astrologer_seen_once_was_not_there(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000)
    appointment_id, session_id = open_at_start(pair, "astrologer")
    pass_to(clock, 11)
    settled(appointment_id, client, user, "missed", 0)


@pytest.mark.parametrize("how", ["timeout", "userEnds", "blocks"])
def test_a_client_who_waited_alone_never_pays(pair, how):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000, late_cancel_fee_bps=4000)
    appointment_id, session_id = open_at_start(pair, "user")
    pass_to(clock, 3, ("user",), session_id)
    presence(session_id, "user", False)
    pass_to(clock, 5, ("astrologer",), session_id)  # the astrologer comes after the client gave up
    if how == "timeout":
        pass_to(clock, 11, ("astrologer",), session_id)
    elif how == "userEnds":
        act(client, user, session_id, "end")
    else:
        ok(client.post(f"{API}/blocks", json={"session_id": session_id}, headers=user), 201)
    settled(appointment_id, client, user, "missed" if how == "timeout" else "cancelled", 0)


@pytest.mark.parametrize(("there", "minutes", "status"), [(("user",), 11, "no_show_astrologer"), ((), 1, "cancelled")])
def test_a_client_ends_with_nobody_from_the_other_side(pair, there, minutes, status):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000, late_cancel_fee_bps=4000)
    appointment_id, session_id = open_at_start(pair, *there)
    with db.session() as s:  # the clock has not ended it yet
        row = billing.locked(s, session_id)
        clock.at = naive(SLOT) + timedelta(minutes=minutes)
        row.heartbeat_at = clock.at
        if there:
            row.user_seen_at = clock.at
        s.commit()
    act(client, user, session_id, "end")
    settled(appointment_id, client, user, status, 0 if there else 2000)


@pytest.mark.parametrize(
    ("minutes", "outage", "user_here", "status", "fee"),
    [(-3, True, False, "cancelled", 0), (1, True, False, "cancelled", 0), (30, True, False, "missed", 0),
     (1, False, True, "cancelled", 0), (30, False, True, "no_show_astrologer", 0)],
)  # fmt: skip
def test_a_block_charges_nothing_after_an_outage_or_without_the_astrologer(pair, minutes, outage, user_here, status,
                                                                           fee):  # fmt: skip
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, late_cancel_fee_bps=4000, user_no_show_fee_bps=5000)
    row = book(client, user, astro_id)
    clock.at = naive(SLOT) - timedelta(minutes=5)
    if user_here:
        step(client, user, row["id"], "join")
    else:
        step(client, astro, row["id"], "join")
    if outage:
        with db.session() as s:
            appointments.start_failed(s, row["id"], "callsUnavailable", clock.at)
            s.commit()
    clock.at = naive(SLOT) + timedelta(minutes=minutes)
    ok(client.post(f"{API}/blocks", json={"astrologer_id": astro_id}, headers=user), 201)
    settled(row["id"], client, user, status, fee)


@pytest.mark.parametrize("block", [False, True])
def test_a_client_busy_in_another_session_at_the_no_show_time_did_not_come(pair, block):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, user_no_show_fee_bps=5000)
    row = book(client, user, astro_id)
    clock.at = naive(SLOT)
    step(client, user, row["id"], "join")
    step(client, astro, row["id"], "join")
    with db.session() as s:
        s.add(c.ConsultSession(id=new_id(), user_id=uid(client, user), astrologer_id=new_id(), rate_paise=RATE,
                               type="chat", platform="web", state="requested", billing_unit="second",
                               created_at=clock.at))  # fmt: skip
        s.commit()
    step(client, astro, row["id"], "start", 409)  # the astrologer tried and was refused
    if block:
        ok(client.post(f"{API}/blocks", json={"astrologer_id": astro_id}, headers=user), 201)
        status = "cancelled"
    else:
        clock.pass_(11 * 60)
        run_due()
        status = "no_show_user"
    found = get(row["id"])
    assert (found.status, found.fee_paise) == (status, 2500)
