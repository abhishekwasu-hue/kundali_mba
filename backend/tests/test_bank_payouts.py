# ruff: noqa: F811 - fixtures imported from the money tests are parameter names here
"""Astrologer payouts by bank transfer made by hand. Concurrency tests need PostgreSQL."""

import io
import threading
import zipfile
from datetime import datetime, timedelta
from xml.etree import ElementTree

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from backend.app import config, db, privacy
from backend.app.consult import earnings
from backend.app.consult import models as c
from backend.app.db import Notification
from backend.app.money import gateway, reconcile
from backend.app.money import models as m
from backend.app.security import decrypt, new_id
from backend.app.store import payouts as partner_payouts
from backend.app.store.models import PartnerPayout
from backend.tests.test_consult import (  # noqa: F401 - fixtures
    API,
    clock,
    dispute,
    make_payouts,
    ok,
    onboard,
    paid_session,
    pair,
    payout_action,
    quiet_ticker,
    refused,
    resolve,
    settings,
    together,
)
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    books_agree,
    client,
    count,
    key,
    needs_pg,
    recharge,
    sign_in,
    uid,
    user,
)

BANK = {"account_name": "Meera Joshi", "account_number": "123456789012", "ifsc": "SBIN0001234"}
PAN = "ABCDE1234F"
ADMIN = f"{API}/admin"


@pytest.fixture(autouse=True)
def bank_on(monkeypatch):
    switch(monkeypatch, True)


def switch(monkeypatch, on: bool):
    monkeypatch.setenv("BANK_PAYOUTS_ENABLED", str(on).lower())
    config.get_settings.cache_clear()


def put_bank(client, astro, expect=200, **over):
    return ok(client.put(f"{API}/astrologer/bank", json=BANK | {"pan": PAN} | over, headers=astro), expect)


def look(client, staff, astro_id):
    return ok(client.get(f"{ADMIN}/bank-accounts/{astro_id}", headers=staff))


def verify(client, staff, astro_id, version=None):
    body = {"version": version or look(client, staff, astro_id)["version"]}
    return client.post(f"{ADMIN}/bank-accounts/{astro_id}/verify", json=body, headers=staff)


def bank_ready(client, staff, astro, astro_id, **over):
    put_bank(client, astro, **over)
    assert ok(verify(client, staff, astro_id))["kyc_status"] == "verified"
    ok(client.put(f"{API}/astrologer/status", json={"online": True}, headers=astro))


def sheet(content: bytes) -> list[dict]:
    """The rows of the bank file. Every cell but the amount must be a text cell."""
    ns = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        for name in archive.namelist():
            ElementTree.fromstring(archive.read(name))  # every part is well-formed
        root = ElementTree.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in root.iterfind("x:sheetData/x:row", ns):
        values = []
        for number, cell in enumerate(row.iterfind("x:c", ns)):
            assert cell.find("x:f", ns) is None
            if cell.get("t") == "inlineStr":
                values.append(cell.findtext("x:is/x:t", namespaces=ns) or "")
            else:
                assert number == 5
                values.append(cell.findtext("x:v", namespaces=ns))
        rows.append(values)
    return [dict(zip(rows[0], values, strict=True)) for values in rows[1:]]


def export(client, staff, headers=None, path="bank-export") -> list[dict]:
    reply = client.post(f"{ADMIN}/payouts/{path}", headers={**staff, **(headers or key())})
    if reply.status_code == 409 and reply.json()["detail"] == "nothingToExport":
        return []
    assert reply.status_code == 200, reply.text
    assert reply.headers["content-disposition"].endswith("bank-payouts.xlsx")
    return sheet(reply.content)


def again(client, staff) -> list[dict]:
    return export(client, staff, path="bank-export/again")


def correct(client, staff, payout_id, reference="", expect=200, headers=None):
    reply = client.post(f"{ADMIN}/payouts/{payout_id}/correct", json={"reference": reference, "reason": "wrong row"},
                        headers={**staff, **(headers or key())})  # fmt: skip
    return ok(reply, expect)


def listed(client, staff, payout_id) -> dict:
    items = ok(client.get(f"{ADMIN}/payouts", headers=staff))["items"]
    return next(p for p in items if p["id"] == payout_id)


def alerted() -> list[tuple[str, str]]:
    with db.session() as s:
        return [(a.code, a.ref) for a in s.scalars(select(m.ReconciliationAlert))]


def mark(client, staff, payout_id, reference="UTR 0001-23", expect=200):
    reply = client.post(f"{ADMIN}/payouts/{payout_id}/paid", json={"reference": reference},
                        headers={**staff, **key()})  # fmt: skip
    return ok(reply, expect)


def fail(client, staff, payout_id, expect=200):
    reply = client.post(f"{ADMIN}/payouts/{payout_id}/failed", json={"reason": "account closed"},
                        headers={**staff, **key()})  # fmt: skip
    return ok(reply, expect)


def came_back(client, staff, payout_id, reference="", expect=200):
    reply = client.post(f"{ADMIN}/payouts/{payout_id}/reverse", json={"return_reference": reference},
                        headers={**staff, **key()})  # fmt: skip
    return ok(reply, expect)


def booked(account) -> int:
    with db.session() as s:
        return sum(s.scalars(select(m.LedgerEntry.amount_paise).where(m.LedgerEntry.account_id == account)))


def payout(payout_id) -> c.Payout:
    with db.session() as s:
        return s.get(c.Payout, payout_id)


def owed(astro_id) -> int:
    with db.session() as s:
        rows = s.scalars(select(c.Earning).where(c.Earning.astrologer_id == astro_id))
        return sum(earnings.outstanding(e) for e in rows)


def due(pair, seconds=150):
    """A paid session past the dispute window: 2100 owed to a bank-verified astrologer, one pending payout."""
    client, user, astro, astro_id, clock, admin = pair
    paid_session(client, user, astro, astro_id, clock, seconds)
    clock.pass_(4 * 86400)
    (payout_id,) = make_payouts(client, admin)
    return payout_id


@pytest.fixture
def banked(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin)
    bank_ready(client, admin, astro, astro_id)
    return pair


# -- the switch -----------------------------------------------------------------------------------------------


def test_with_the_switch_off_nothing_happens(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    switch(monkeypatch, False)
    assert config.Settings().bank_payouts_enabled is False
    refused(client.put(f"{API}/astrologer/bank", json=BANK, headers=astro), 409, "bankPayoutsOff")
    assert make_payouts(client, admin) == []
    refused(client.post(f"{ADMIN}/payouts/bank-export", headers={**admin, **key()}), 409, "bankPayoutsOff")
    refused(client.post(f"{ADMIN}/astrologers/{astro_id}/settlement", json={"action": "pay", "reason": "leaving"},
                        headers={**admin, **key()}), 409, "bankPayoutsOff")  # fmt: skip
    assert ok(client.get(f"{ADMIN}/bank-accounts", headers=admin))["enabled"] is False
    assert ok(client.get(f"{API}/astrologer/status", headers=astro))["bank_payouts"] is False
    switch(monkeypatch, True)
    assert len(make_payouts(client, admin)) == 1


# -- bank details ---------------------------------------------------------------------------------------------


def test_bank_details_wait_for_staff(pair):
    client, user, astro, astro_id, clock, admin = pair
    for bad in ({"account_number": ""}, {"pan": "1234 5678 9012"}, {"account_name": "a\nb"}):
        put_bank(client, astro, 422, **bad)
    refused(client.get(f"{ADMIN}/bank-accounts/{astro_id}", headers=admin), 404, "not found")
    refused(verify(client, admin, astro_id, "x"), 404, "not found")
    assert put_bank(client, astro, pan="") == {"kyc_status": "pending", "has_bank": True, "has_pan": False}
    state = ok(client.get(f"{API}/astrologer/status", headers=astro))
    seen = tuple(state[k] for k in ("kyc_status", "online", "has_bank", "has_pan"))
    assert seen == ("pending", False, True, False)
    refused(client.put(f"{API}/astrologer/status", json={"online": True}, headers=astro), 409, "notApproved")
    body = {"email": "astro@example.com", "phone": "9800000000"}
    refused(client.post(f"{API}/astrologer/payout-account", json=body, headers=astro), 409, "bankDetailsSet")
    with db.session() as s:
        assert "123456789012" not in s.get(c.Astrologer, astro_id).bank_enc
    stale = look(client, admin, astro_id)["version"]
    put_bank(client, astro)  # the PAN is added
    refused(verify(client, admin, astro_id, stale), 409, "bankChanged")
    assert ok(verify(client, admin, astro_id))["kyc_status"] == "verified"
    assert ok(verify(client, admin, astro_id))["kyc_status"] == "verified"
    put_bank(client, astro, pan="")  # the same again, and no PAN: the one on record stays, nothing to verify
    seen = look(client, admin, astro_id)
    assert (seen["kyc_status"], seen["pan"], seen["account_number"]) == ("verified", PAN, "123456789012")
    assert put_bank(client, astro, account_number="999999999")["kyc_status"] == "pending"
    assert ok(client.get(f"{ADMIN}/bank-accounts", headers=admin))["items"] == [
        {"astrologer_id": astro_id, "name": state["display_name"], "kyc_status": "pending"}]  # fmt: skip
    actions = [a for a in _audit() if a.startswith(("astrologer_bank", "bank_"))]
    assert {"astrologer_bank", "astrologer_bank_read", "astrologer_bank_verify", "bank_accounts_read"} <= set(actions)
    assert actions.count("astrologer_bank_verify") == 1
    refused(client.get(f"{ADMIN}/bank-accounts/{astro_id}", headers=astro), 403, "forbidden")
    with db.session() as s:
        s.get(c.Astrologer, astro_id).status = "rejected"
        s.commit()
    refused(client.put(f"{API}/astrologer/bank", json=BANK, headers=astro), 409, "wrongStatus")


def _audit() -> list[str]:
    from backend.app.money.models import AuditLog

    with db.session() as s:
        return list(s.scalars(select(AuditLog.action)))


def test_nobody_verifies_or_pays_themselves(banked):
    client, user, astro, astro_id, clock, admin = banked
    payout_id = due(banked)
    boss = uid(client, admin)
    with db.session() as s:
        s.get(c.Payout, payout_id).user_id = boss
        s.get(c.Astrologer, astro_id).user_id = boss
        s.commit()
    refused(verify(client, admin, astro_id), 403, "notYourself")
    assert export(client, admin) == [] and payout(payout_id).status == "pending"
    for path, body in (("paid", {"reference": "UTR99999"}), ("failed", {"reason": "nothing"}), ("reverse", None),
                       ("correct", {"reason": "nothing"})):  # fmt: skip
        reply = client.post(f"{ADMIN}/payouts/{payout_id}/{path}", json=body, headers={**admin, **key()})
        refused(reply, 403, "notYourself")
    with db.session() as s:
        row = s.get(c.Payout, payout_id)
        row.status, row.export_enc = "processing", s.get(c.Astrologer, astro_id).bank_enc
        s.commit()
    assert again(client, admin) == []


# -- the transfer ---------------------------------------------------------------------------------------------


def test_export_pay_and_return(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    bank_ready(client, admin, astro, astro_id, account_name="=HYPERLINK(1)", account_number="000123456789012345")
    payout_id = due(banked)
    assert (payout(payout_id).method, payout(payout_id).tds_paise) == ("bank", 21)

    def never(*a):
        raise AssertionError("the gateway was called for a bank payout")

    for name in ("transfer", "transfer_status", "find_transfer", "reverse_transfer"):
        monkeypatch.setattr(gateway.Razorpay, name, never)
    refused(client.post(f"{ADMIN}/payouts/{payout_id}/release", headers={**admin, **key()}), 409, "bankPayout")
    settings(client, admin, auto_release=True)
    with db.session() as s:
        earnings.scheduled(s, clock())
    assert payout(payout_id).status == "pending"
    refused(client.post(f"{ADMIN}/payouts/{payout_id}/paid", json={"reference": "UTR99999"},
                        headers={**admin, **key()}), 409, "payoutNotExported")  # fmt: skip
    fail(client, admin, payout_id, 409)
    once = key()
    (row,) = export(client, admin, once)
    assert row == {"payout_id": payout_id, "account_name": "=HYPERLINK(1)", "account_number": "000123456789012345",
                   "ifsc": "SBIN0001234", "upi": "", "amount_rupees": "20.79"}  # fmt: skip
    assert export(client, admin, once) == [row] and export(client, admin) == []
    refused(client.post(f"{ADMIN}/payouts/{payout_id}/reverse", headers={**admin, **key()}), 409, "payoutNotPending")
    assert booked("bank") == 0
    assert not gateway_says(payout_id)
    mark(client, admin, payout_id, "- - 1 -", 422)
    sent = mark(client, admin, payout_id, "utr 0001-23")
    assert (sent["status"], sent["utr"], sent["net_paise"]) == ("paid", "UTR000123", 2079)
    assert mark(client, admin, payout_id, "UTR000123")["status"] == "paid"
    mark(client, admin, payout_id, "OTHER123", 409)
    assert export(client, admin, once) == []  # paid: the old request no longer lists it
    assert (booked("bank"), booked("tax_withheld"), booked("astro_payable")) == (2079, 21, 0)
    books_agree()
    month = ok(client.get(f"{API}/astrologer/statements?month=2026-12", headers=astro))
    assert [(p["utr"], p["tds_paise"], p["net_paise"]) for p in month["payouts"]] == [("UTR000123", 21, 2079)]
    came_back(client, admin, payout_id, "", 422)
    back = came_back(client, admin, payout_id, "ret-7788")
    assert (back["status"], back["return_reference"]) == ("reversed", "RET7788")
    assert came_back(client, admin, payout_id, "ret-7788")["status"] == "reversed"
    assert (booked("bank"), booked("tax_withheld"), booked("astro_payable"), owed(astro_id)) == (0, 0, 2100, 2100)
    books_agree()
    with db.session() as s:
        assert list(reconcile.payouts.problems(s)) == [] and list(earnings.problems(s, db.now())) == []


def gateway_says(payout_id) -> bool:
    """A webhook naming a bank payout is none of the gateway's."""
    with db.session() as s:
        return earnings.transfer_event(s, payout_id, "trf_x", "processed")


def test_a_refused_transfer_is_owed_again_and_a_stuck_one_is_reported(banked):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    export(client, admin)

    def stuck(at):
        with db.session() as s:
            return ("payoutStuck", first) in list(earnings.problems(s, at))

    from datetime import timedelta

    assert not stuck(db.now()) and stuck(db.now() + timedelta(days=2))
    assert fail(client, admin, first)["status"] == "failed"
    assert fail(client, admin, first)["status"] == "failed"
    correct(client, admin, first, expect=409)
    assert owed(astro_id) == 2100
    books_agree()
    (second,) = make_payouts(client, admin)
    assert second != first and payout(second).amount_paise == 2100


def test_changed_details_hold_back_the_export(banked):
    client, user, astro, astro_id, clock, admin = banked
    payout_id = due(banked)
    put_bank(client, astro, account_number="555555555")
    assert export(client, admin) == [] and listed(client, admin, payout_id)["account"] == "XXXX5555 SBIN0001234"
    ok(verify(client, admin, astro_id))
    once = key()
    assert export(client, admin, once)[0]["account_number"] == "555555555"
    put_bank(client, astro, account_number="666666666")
    ok(verify(client, admin, astro_id))
    # the same request, or the file again, gives the account it was exported for, not today's
    assert export(client, admin, once)[0]["account_number"] == "555555555"
    assert again(client, admin)[0]["account_number"] == "555555555"
    view = listed(client, admin, payout_id)
    assert (view["account"], view["name"]) == ("XXXX5555 SBIN0001234", "आचार्य जोशी")
    with db.session() as s:
        assert "555555555" not in s.get(c.Payout, payout_id).export_enc
    assert mark(client, admin, payout_id)["status"] == "paid"
    assert again(client, admin) == []


def test_a_lost_file_is_downloaded_again(banked):
    client, user, astro, astro_id, clock, admin = banked
    refused(client.post(f"{ADMIN}/payouts/bank-export", headers={**admin, **key()}), 409, "nothingToExport")
    refused(client.post(f"{ADMIN}/payouts/bank-export/again", headers=admin), 409, "nothingToExport")
    payout_id = due(banked)
    once = key()
    (first,) = export(client, admin)
    assert again(client, admin) == [first] and again(client, admin) == [first]
    refused(client.post(f"{ADMIN}/payouts/bank-export", headers={**admin, **once}), 409, "nothingToExport")
    assert "payout_bank_export_again" in _audit() and payout(payout_id).status == "processing"


def test_a_payout_marked_refused_by_mistake_is_booked_as_paid(banked):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    export(client, admin)
    fail(client, admin, first)
    (second,) = make_payouts(client, admin)  # made again, not yet sent
    sent = mark(client, admin, first, "LATE0001")
    assert (sent["status"], owed(astro_id)) == ("paid", 0)
    assert payout(second).status == "reversed" and export(client, admin) == [] and alerted() == []
    books_agree()


def test_paid_twice_is_reported(banked):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    export(client, admin)
    fail(client, admin, first)
    (second,) = make_payouts(client, admin)
    export(client, admin)
    mark(client, admin, first, "LATE0001")
    assert ("payoutPaidTwice", second) in alerted() and owed(astro_id) == -2100
    mark(client, admin, second, "LATE0002")
    books_agree()
    with db.session() as s:
        assert list(earnings.problems(s, db.now())) == []


def test_a_utr_is_never_used_again(banked):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    export(client, admin)
    mark(client, admin, first, "SAME0001")
    came_back(client, admin, first, "RET00001")
    (second,) = make_payouts(client, admin)
    export(client, admin)
    mark(client, admin, second, "same-0001", 409)
    assert payout(second).status == "processing" and booked("bank") == 0
    books_agree()


def test_a_wrong_utr_or_row_is_corrected(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    second = _another(banked, monkeypatch)
    export(client, admin)
    correct(client, admin, first, "REAL0001", 409)  # not recorded as paid
    mark(client, admin, first, "0000")
    mark(client, admin, second, "OTHER001")
    before = len(_audit())
    correct(client, admin, first, "other-001", 409)
    correct(client, admin, first, "- 1 -", 422)
    assert len(_audit()) == before  # a refused action leaves no line saying it was done
    assert correct(client, admin, first, "REAL 0001")["utr"] == "REAL0001"
    assert booked("bank") == 2 * 2079
    once = key()
    assert correct(client, admin, first, headers=once)["status"] == "processing"
    assert correct(client, admin, first, headers=once)["status"] == "processing"  # a repeat of the request
    assert (payout(first).provider_ref, booked("bank"), owed(astro_id)) == (None, 2079, 0)
    assert [r["payout_id"] for r in again(client, admin)] == [first]
    books_agree()
    assert mark(client, admin, first, "REAL0001")["status"] == "paid"
    books_agree()
    with db.session() as s:
        rows = list(s.scalars(select(m.AuditLog).where(m.AuditLog.action == "payout_bank_correct")))
    assert len(rows) == 2 and '"utr": "0000"' in rows[0].before and '"utr": "REAL0001"' in rows[0].after


def test_a_later_dispute_holds_back_the_export(banked):
    client, user, astro, astro_id, clock, admin = banked
    one = paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    (payout_id,) = make_payouts(client, admin)
    ok(client.put(f"{ADMIN}/consult/settings", json={"key": "dispute_window_days", "value": 7}, headers=admin))
    assert listed(client, admin, payout_id)["changed"] is False
    made = dispute(client, user, one)
    assert export(client, admin) == [] and listed(client, admin, payout_id)["changed"] is True
    resolve(client, admin, made["id"], 1000)
    assert export(client, admin) == [] and payout(payout_id).status == "pending"
    came_back(client, admin, payout_id)
    (fresh,) = make_payouts(client, admin)
    assert payout(fresh).amount_paise < 2100 and [r["payout_id"] for r in export(client, admin)] == [fresh]


def test_a_payout_that_is_all_tax_is_not_sent(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    settings(client, admin, tds_bps=10_000)
    first = due(banked)
    refused(client.post(f"{ADMIN}/payouts/bank-export", headers={**admin, **key()}), 409, "onlyTaxBooked")
    assert (payout(first).status, payout(first).provider_ref) == ("paid", None)
    assert (booked("bank"), booked("tax_withheld"), booked("astro_payable")) == (0, 2100, 0)
    correct(client, admin, first, "UTR00001", 409)
    books_agree()
    assert came_back(client, admin, first)["status"] == "reversed"  # no transfer, so no bank reference
    assert (booked("tax_withheld"), owed(astro_id)) == (0, 2100)
    (second,) = make_payouts(client, admin)
    settings(client, admin, tds_bps=0)
    other = _another(banked, monkeypatch)
    assert [r["payout_id"] for r in export(client, admin)] == [other] and payout(second).status == "paid"
    books_agree()


def test_a_route_payout_that_is_all_tax_does_not_reach_the_gateway(pair, monkeypatch):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, tds_bps=10_000)
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    (payout_id,) = make_payouts(client, admin)

    def never(*a):
        raise AssertionError("nothing to send")

    for name in ("transfer", "reverse_transfer"):
        monkeypatch.setattr(gateway.Razorpay, name, never)
    assert payout_action(client, admin, payout_id, "release")["status"] == "paid"
    assert booked("tax_withheld") == 2100
    books_agree()
    assert payout_action(client, admin, payout_id, "reverse")["status"] == "reversed"
    books_agree()


def test_nothing_goes_to_a_deleted_account(banked):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    person = uid(client, astro)
    export(client, admin)
    mark(client, admin, first)
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, person))
        row = s.get(c.Astrologer, astro_id)
        assert (row.kyc_status, row.bank_enc) == ("none", None)
        assert s.get(c.Payout, first).export_enc is None
    correct(client, admin, first, expect=409)
    assert correct(client, admin, first, "FIXED001")["account"] == ""
    assert came_back(client, admin, first, "RET00001")["status"] == "reversed"
    assert ("payoutOwedToDeletedAccount", first) in alerted() and owed(astro_id) == 2100
    assert make_payouts(client, admin) == []
    url = f"{ADMIN}/astrologers/{astro_id}/settlement"
    refused(client.post(url, json={"action": "pay", "reason": "leaving"}, headers={**admin, **key()}),
            409, "accountDeleted")  # fmt: skip
    held = ok(client.post(url, json={"action": "hold", "reason": "gone"}, headers={**admin, **key()}), 201)
    assert (held["method"], held["status"]) == ("bank", "held")
    books_agree()


@pytest.mark.parametrize("outcome", ["paid", "failed"])
def test_settling_a_transfer_of_a_deleted_account(banked, outcome):
    """Deletion waits for a transfer under way; should an account be gone all the same, nobody is notified."""
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    export(client, admin)
    with db.session() as s:
        s.get(c.Payout, first).user_id = "gone"
        s.commit()
        told = len(list(s.scalars(select(Notification))))
    if outcome == "paid":
        mark(client, admin, first)
    else:
        fail(client, admin, first)
        assert ("payoutOwedToDeletedAccount", first) in alerted()
    with db.session() as s:
        assert len(list(s.scalars(select(Notification)))) == told


def test_the_list_is_filtered_and_paged(banked):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    with db.session() as s:
        for i in range(100):
            s.add(c.Payout(id=f"x{i:031d}", user_id="u", astrologer_id="z", amount_paise=1, tds_paise=0, tcs_paise=0,
                           method="bank", status="reversed", created_at=db.now() + timedelta(days=30)))  # fmt: skip
        s.commit()

    def get(query):
        return ok(client.get(f"{ADMIN}/payouts{query}", headers=admin))

    assert get("")["total"] == 101 and first not in [p["id"] for p in get("")["items"]]
    assert [p["id"] for p in get("?offset=100")["items"]] == [first]
    assert [p["id"] for p in get("?status=pending")["items"]] == [first]


def test_a_suspended_astrologer_is_paid_only_by_settlement(banked):
    client, user, astro, astro_id, clock, admin = banked
    payout_id = due(banked)
    with db.session() as s:
        s.get(c.Astrologer, astro_id).status = "suspended"
        s.commit()
    assert export(client, admin) == []
    came_back(client, admin, payout_id)  # cancelled, never sent
    made = ok(client.post(f"{ADMIN}/astrologers/{astro_id}/settlement", json={"action": "pay", "reason": "leaving"},
                          headers={**admin, **key()}), 201)  # fmt: skip
    assert made["method"] == "bank" and [r["payout_id"] for r in export(client, admin)] == [made["id"]]


def test_a_route_payout_is_not_marked_by_hand(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin)
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    (payout_id,) = make_payouts(client, admin)
    assert payout(payout_id).method == "route" and export(client, admin) == []
    mark(client, admin, payout_id, expect=409)
    correct(client, admin, payout_id, expect=409)
    fail(client, admin, payout_id, 409)
    assert payout_action(client, admin, payout_id, "release")["status"] == "paid"


def test_one_utr_pays_one_payout(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    second = _another(banked, monkeypatch)
    export(client, admin)
    mark(client, admin, first, "SAME0001")
    refused(client.post(f"{ADMIN}/payouts/{second}/paid", json={"reference": "same-0001"},
                        headers={**admin, **key()}), 409, "duplicateReference")  # fmt: skip
    assert payout(second).status == "processing"
    books_agree()


def _another(pair, monkeypatch) -> str:
    """A second bank astrologer with a pending payout."""
    client, user, astro, astro_id, clock, admin = pair
    other, other_id = onboard(client, monkeypatch, admin, "second@example.com")
    bank_ready(client, admin, other, other_id)
    paid_session(client, user, other, other_id, clock)
    clock.pass_(4 * 86400)
    (payout_id,) = make_payouts(client, admin)
    return payout_id


# -- TDS ------------------------------------------------------------------------------------------------------


def test_financial_year():
    start = earnings.financial_year_start
    assert start(datetime(2027, 3, 31, 18, 29)) == datetime(2026, 3, 31, 18, 30)  # still 31 March in India
    assert start(datetime(2027, 3, 31, 18, 30)) == datetime(2027, 3, 31, 18, 30)
    assert start(datetime(2026, 12, 23)) == datetime(2026, 3, 31, 18, 30)


def test_yearly_threshold_and_missing_pan(pair):
    client, user, astro, astro_id, clock, admin = pair
    settings(client, admin, tds_bps=1000, tds_threshold_paise=3000, tds_no_pan_bps=2000)
    bank_ready(client, admin, astro, astro_id)
    taxes = [payout(due(pair)).tds_paise for _ in range(3)]
    assert taxes == [0, 420, 210]  # nothing up to 3000, then the earlier 2100 is caught up
    settings(client, admin, tds_bps=1000, tds_no_pan_bps=2000)
    assert payout(due(pair)).tds_paise == 210  # with a PAN, the usual rate
    with db.session() as s:
        s.get(c.Astrologer, astro_id).pan_enc = None
        s.commit()
    assert payout(due(pair)).tds_paise == 420
    settings(client, admin, tds_bps=1000)  # both off again
    assert payout(due(pair)).tds_paise == 210
    # the year's catch-up never takes more than the payout, after TCS
    settings(client, admin, tds_bps=9000, tcs_bps=1000, tds_threshold_paise=1)
    last = payout(due(pair))
    assert (last.tds_paise, last.tcs_paise) == (1890, 210)
    for bad in ({"tds_no_pan_bps": 9500, "tcs_bps": 1000}, {"tds_threshold_paise": -1}):
        body = {"every_days": 7, "min_paise": 100, "auto_release": False, "tds_bps": 0, "tcs_bps": 0} | bad
        reply = client.put(f"{ADMIN}/consult/settings", json={"key": "payout", "value": body}, headers=admin)
        refused(reply, 422, "badSetting")


# -- account deletion -----------------------------------------------------------------------------------------


@pytest.mark.parametrize("tds_bps", [0, 100])
def test_deletion_clears_bank_details_and_keeps_the_pan_only_for_tax_withheld(banked, tds_bps):
    client, user, astro, astro_id, clock, admin = banked
    settings(client, admin, tds_bps=tds_bps)
    payout_id = due(banked)
    person = uid(client, astro)
    export(client, admin)

    def blocker():
        with db.session() as s:
            return privacy.blocker(s, s.get(db.User, person))

    assert blocker() == "earningsPending"
    mark(client, admin, payout_id)
    with db.session() as s:
        privacy.build_zip(s, person)
        privacy.delete_account(s, s.get(db.User, person))
        row = s.get(c.Astrologer, astro_id)
        assert row.bank_enc is None and row.user_id != person
        assert (decrypt(row.pan_enc) if row.pan_enc else None) == (PAN if tds_bps else None)
    assert payout(payout_id).provider_ref == "UTR000123"


def test_bank_details_are_plain_ascii_and_one_way_to_pay(pair):
    client, user, astro, astro_id, clock, admin = pair
    upi = {"account_number": "", "ifsc": "", "upi": "meera@okbank"}
    for bad in ({"account_number": "१२३४५६७८९"}, {"account_name": "Meera\u202eihsoJ"}, {"account_name": "＝1+1"},
                {"account_name": "Meera\u2028x"}, {"account_name": "१२"}, upi | {"upi": "a\u0430@okbank"},
                {"upi": "meera@okbank"}, {"ifsc": ""}, {"account_number": ""}, upi | {"ifsc": "SBIN0001234"},
                upi | {"upi": ""}):  # fmt: skip
        put_bank(client, astro, 422, **bad)
    put_bank(client, astro, **upi)
    bank_ready(client, admin, astro, astro_id, **upi)
    settings(client, admin)
    payout_id = due(pair)
    assert listed(client, admin, payout_id)["account"] == "me***@okbank"
    (row,) = export(client, admin)
    assert (row["upi"], row["account_number"], row["ifsc"]) == ("meera@okbank", "", "")


# -- at the same time (PostgreSQL) ----------------------------------------------------------------------------


@needs_pg
def test_exports_at_once_list_each_payout_once(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    wanted = sorted([due(banked), _another(banked, monkeypatch)])
    lists = together(4, lambda i: export(client, admin))
    assert sorted(r["payout_id"] for one in lists for r in one) == wanted


@needs_pg
def test_export_and_cancel_at_once(banked):
    client, user, astro, astro_id, clock, admin = banked
    for _ in range(5):
        payout_id = due(banked)

        def work(i, payout_id=payout_id):
            if i:
                return export(client, admin)
            return client.post(f"{ADMIN}/payouts/{payout_id}/reverse", headers={**admin, **key()}).status_code

        cancelled, listed = together(2, work)
        if listed:
            assert cancelled == 409 and payout(payout_id).status == "processing"
            fail(client, admin, payout_id)
        else:
            assert cancelled == 200 and payout(payout_id).status == "reversed"
        with db.session() as s:
            for row in s.scalars(select(c.Payout).where(c.Payout.status == "pending")):
                earnings.reverse_payout(s, row.id)
        books_agree()


@needs_pg
def test_marking_at_once_books_once(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    first, second = due(banked), _another(banked, monkeypatch)
    export(client, admin)

    def send(payout_id, reference):
        return client.post(f"{ADMIN}/payouts/{payout_id}/paid", json={"reference": reference},
                           headers={**admin, **key()}).status_code  # fmt: skip

    assert together(4, lambda i: send(first, "ONCE0001")) == [200] * 4
    assert booked("bank") == 2079
    refused_or_done = together(2, lambda i: send(second, "ONCE0001"))
    assert refused_or_done == [409, 409] and booked("bank") == 2079
    books_agree()


@needs_pg
def test_one_utr_for_two_payouts_at_once(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    ids = [due(banked), _another(banked, monkeypatch)]
    export(client, admin)

    def send(i):
        return client.post(f"{ADMIN}/payouts/{ids[i]}/paid", json={"reference": "RACE0001"},
                           headers={**admin, **key()}).status_code  # fmt: skip

    assert sorted(together(2, send)) == [200, 409]
    assert booked("bank") == 2079 and count(c.Payout, c.Payout.status == "paid") == 1
    books_agree()


@needs_pg
def test_a_change_of_bank_details_during_a_payout_run(banked):
    """The run waits for the change and then leaves the astrologer out."""
    client, user, astro, astro_id, clock, admin = banked
    paid_session(client, user, astro, astro_id, clock)
    clock.pass_(4 * 86400)
    made = []
    with db.session() as change:
        row = change.get(c.Astrologer, astro_id, with_for_update=True)
        row.kyc_status = "pending"
        change.flush()

        def run_payouts():
            with db.session() as s:
                made.extend(earnings.create_payouts(s, clock()))
                s.commit()

        thread = threading.Thread(target=run_payouts)
        thread.start()
        thread.join(1)
        assert thread.is_alive()
        change.commit()
    thread.join(30)
    assert made == [] and count(c.Payout) == 0


# -- one bank reference pays one payout, of either kind (independent review 2, MONEY2-4) ----------------------


def _partner_payout() -> str:
    """A pending puja partner payout, as `create_payouts` leaves one."""
    with db.session() as s:
        row = PartnerPayout(id=new_id(), partner_id="partner", amount_paise=1000, tds_paise=0, tcs_paise=0)
        s.add(row)
        s.commit()
        return row.id


def _release(payout_id: str, reference: str) -> str:
    """Release as the admin route does; the error code when refused."""
    with db.session() as s:
        try:
            partner_payouts.release(s, payout_id, reference)
        except HTTPException as error:
            return error.detail
        s.commit()
        return "paid"


def test_one_utr_pays_one_payout_of_either_kind(banked, monkeypatch):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    second = _another(banked, monkeypatch)
    export(client, admin)
    mark(client, admin, first, "UTR555001")
    other = _partner_payout()
    assert _release(other, "utr 555-001") == "duplicateReference"
    assert _release(other, "UTR777002") == "paid"
    assert _release(other, "UTR777002") == "paid"  # a repeat of its own release changes nothing
    refused(client.post(f"{ADMIN}/payouts/{second}/paid", json={"reference": "utr-777002"},
                        headers={**admin, **key()}), 409, "duplicateReference")  # fmt: skip
    assert payout(second).status == "processing"
    correct(client, admin, first, "UTR777002", expect=409)
    mark(client, admin, first, "UTR555001")  # repeating changes nothing
    correct(client, admin, first, "UTR888003")
    assert _release(_partner_payout(), "UTR555001") == "paid"  # free again once nothing holds it
    books_agree()


@needs_pg
def test_one_utr_released_for_both_kinds_at_once(banked):
    client, user, astro, astro_id, clock, admin = banked
    first = due(banked)
    export(client, admin)
    other = _partner_payout()

    def bank() -> str:
        with db.session() as s:
            try:
                earnings.mark_bank_paid(s, first, "UTR999004")
            except HTTPException as error:
                return error.detail
            s.commit()
            return "paid"

    both = together(2, lambda i: bank() if i else _release(other, "UTR999004"))
    assert sorted(both) == ["duplicateReference", "paid"]
