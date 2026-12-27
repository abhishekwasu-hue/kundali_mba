# ruff: noqa: F811 - fixtures imported from the money tests are parameter names here
"""PROMPT 17 A5/A5A: purohit and in-person bookings and every rupee they move."""

from datetime import datetime, timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from backend.app import db
from backend.app.booking import service
from backend.app.booking.models import BookingOffer, BookingProof, ServiceBooking
from backend.app.consult import earnings
from backend.app.consult import models as c
from backend.app.consult.config import consult
from backend.app.db import now
from backend.app.money import core, ledger
from backend.app.money import models as m
from backend.app.partners.models import PartnerRite
from backend.app.partners.service import ensure_partner, ensure_role
from backend.app.security import encrypt, new_id
from backend.app.store import orders, payouts
from backend.app.store.models import PartnerEarning, PartnerPayout, PujaPartner, StoreOrder
from backend.tests.test_money import (  # noqa: F401  (fixtures)
    admin,
    books_agree,
    captured,
    client,
    key,
    sign_in,
    uid,
    user,
)

API = "/api/v1/bookings"
ADMIN = "/api/v1/admin/bookings"
RITE = "satyanarayan_puja"
DAKSHINA = 100_000
ADDRESS = {"name": "Asha Kale", "phone": "9876543210", "line1": "1 Main Road", "city": "Pune", "pincode": "411001"}
JPEG = b"\xff\xd8\xff\xe0" + b"0" * 40


@pytest.fixture(autouse=True)
def setup(monkeypatch, tmp_path):
    monkeypatch.setenv("STORE_TAX_RATE_BPS", "1800")
    monkeypatch.setenv("PUJA_SAC_CODE", "999599")
    found: list[str] = []
    monkeypatch.setattr(service, "_matches", lambda db, rite, **where: [{"partner_id": p} for p in found])
    return found


def flag(name="purohit_booking", value=True):
    with db.session() as s:
        s.merge(db.FeatureFlag(name=name, enabled=value))
        s.commit()


def platform_fee(monkeypatch, bps=1000, late=0, free_hours=48):
    from backend.app.partners.config import partners_config

    cfg = dict(partners_config(), platform_fee_bps=bps,
               cancellation={"free_hours": free_hours, "late_fee_bps": late, "credit_cap_paise": 50000})  # fmt: skip
    for module in (service,):
        monkeypatch.setattr(module, "partners_config", lambda: cfg)


@pytest.fixture
def pandit(client, monkeypatch, admin, setup):
    """Makes approved purohits: (headers, service partner id)."""
    flag()
    counter = iter(range(1, 20))

    def make(dakshina=DAKSHINA, bank=True, samagri=0, travel=0, payee=True):
        number = next(counter)
        headers = sign_in(client, monkeypatch, f"pandit{number}@example.com")
        user_id = uid(client, headers)
        with db.session() as s:
            partner = ensure_partner(s, user_id)
            partner.display_name, partner.kyc_status = f"Purohit {number}", "verified"
            ensure_role(partner, "purohit").status = "approved"
            s.add(PartnerRite(partner_id=partner.id, rite_key=RITE, user_id=user_id, dakshina_paise=dakshina,
                              samagri_included=False, samagri_paise=samagri, travel_paise=travel))  # fmt: skip
            if payee:
                s.add(PujaPartner(id=new_id(), kind="pandit", name=f"Purohit {number}", service_partner_id=partner.id,
                                  bank_enc=encrypt({"account_number": "123456789012"}) if bank else "",
                                  commission_bps=3000))  # fmt: skip
            s.commit()
            ident = partner.id
        setup.append(ident)
        return headers, ident

    return make


def body(partner_id, total, **over):
    start = (now() + timedelta(days=10)).replace(microsecond=0)
    return {"partner_id": partner_id, "rite_key": RITE, "mode": "home", "start_at": start.isoformat() + "Z",
            "platform": "web", "state": "Maharashtra", "district": "Pune", "address": ADDRESS,
            "expected_total_paise": total, "sankalp": {"names": "Asha Kale", "gotra": "Kashyap"}} | over  # fmt: skip


def book(client, person, partner_id, total=DAKSHINA, expect=201, headers=None, **over):
    reply = client.post(API, json=body(partner_id, total, **over), headers={**person, **(headers or key())})
    assert reply.status_code == expect, reply.text
    return reply.json()


def paid(client, person, partner_id, total=DAKSHINA, **over):
    made = book(client, person, partner_id, total, **over)
    captured(client, made["payment"])
    return made["booking"]["id"]


def act(client, person, ident, action, expect=200, base=API, **kwargs):
    reply = client.post(f"{base}/{ident}/{action}", headers=person, **kwargs)
    assert reply.status_code == expect, reply.text
    return reply.json()


def get(client, person, ident, expect=200):
    reply = client.get(f"{API}/{ident}", headers=person)
    assert reply.status_code == expect, reply.text
    return reply.json()


def row(ident) -> ServiceBooking:
    with db.session() as s:
        return s.get(ServiceBooking, ident)


def change(ident, **values):
    with db.session() as s:
        found = s.get(ServiceBooking, ident)
        for name, value in values.items():
            setattr(found, name, value)
        s.commit()


def started(ident, hours=1):
    change(ident, start_at=now() - timedelta(hours=hours))


def clock(at=None):
    with db.session() as s:
        service.run_due(s, at)
        core.settle(s)


def refunds(ident) -> list[tuple[int, str]]:
    with db.session() as s:
        order_id = s.get(ServiceBooking, ident).order_id
        payment = s.scalar(select(m.Payment).where(m.Payment.target_id == order_id))
        return [(r.amount_paise, r.status) for r in s.scalars(select(m.Refund).where(
            m.Refund.payment_id == payment.id).order_by(m.Refund.created_at))]  # fmt: skip


def earning(ident) -> PartnerEarning | None:
    with db.session() as s:
        order_id = s.get(ServiceBooking, ident).order_id
        return s.scalar(select(PartnerEarning).where(PartnerEarning.order_id == order_id))


def healthy():
    books_agree()
    with db.session() as s:
        assert list(payouts.problems(s)) == []
        assert list(earnings.problems(s)) == []


def test_book_pay_accept_done_confirm_rate_and_pay_out(client, user, pandit, monkeypatch):
    platform_fee(monkeypatch)
    pandit_headers, partner_id = pandit(samagri=5000, travel=2000)
    total = DAKSHINA + 5000 + 2000 + 10000 + 1800
    quote = client.get(f"{API}/price", params={"partner_id": partner_id, "rite_key": RITE}, headers=user).json()
    assert quote["price"]["total_paise"] == total and quote["price"]["fee_tax_paise"] == 1800
    assert quote["terms"]["accept_hours"] == 12
    made = book(client, user, partner_id, total)
    ident = made["booking"]["id"]
    assert made["booking"]["status"] == "awaiting_payment" and made["payment"]["amount_paise"] == total
    assert get(client, pandit_headers, ident, 404)  # not the partner's before the money arrives
    assert client.post(f"{API}/{ident}/pay", headers=user).json()["payment"]["amount_paise"] == total
    captured(client, made["payment"])
    with db.session() as s:
        invoice = s.scalar(select(m.Invoice))
        assert (invoice.taxable_paise, invoice.tax_paise, invoice.total_paise) == (10000, 1800, total)
        assert invoice.description_key == "serviceBooking"
    theirs = get(client, pandit_headers, ident)
    assert theirs["contact"] == {} and theirs["commission_bps"] == 3000
    assert theirs["partner_payout_paise"] == DAKSHINA - 30000 + 7000
    assert get(client, user, ident)["contact"] == {}  # masked until accepted
    act(client, user, ident, "accept", 403)
    assert act(client, pandit_headers, ident, "accept")["contact"]["address"]["line1"] == "1 Main Road"
    act(client, pandit_headers, ident, "accept")  # again
    assert get(client, user, ident)["cancel_refund_paise"] == total
    act(client, pandit_headers, ident, "done", 409)  # not started
    started(ident)
    assert act(client, pandit_headers, ident, "done")["status"] == "done"
    act(client, pandit_headers, ident, "done")
    act(client, user, ident, "rating", 409, json={"stars": 5})
    assert act(client, user, ident, "confirm", json={"ok": True})["status"] == "completed"
    act(client, user, ident, "confirm", json={"ok": True})
    found = earning(ident)
    assert (found.gross_paise, found.commission_paise, found.net_paise) == (107000, 30000, 77000)
    assert act(client, user, ident, "rating", json={"stars": 4, "text": "good"})["rating"]["stars"] == 4
    act(client, user, ident, "rating", 409, json={"stars": 4})
    healthy()
    mine = client.get(API, params={"as": "partner"}, headers=pandit_headers).json()["items"]
    assert [b["id"] for b in mine] == [ident]
    assert client.get(API, headers=user).json()["items"][0]["partner_name"] == "Purohit 1"
    with db.session() as s:
        assert service.earnings_of_partner(s, partner_id)["outstanding_paise"] == 77000
        assert service.delete_blocker(s, s.get(db.User, uid(client, pandit_headers))) == "partnerMoneyOwed"
        # past the window: paid out, with the individual's TDS rules (no PAN: 5%)
        made_payouts = payouts.create_payouts(s, now() + timedelta(days=4))
        s.commit()
        assert [(p.amount_paise, p.tds_paise) for p in made_payouts] == [(77000, 3850)]
        out = service.earnings_of_partner(s, partner_id)
        assert (out["outstanding_paise"], out["paid_paise"], len(out["payouts"])) == (0, 77000, 1)
        assert service.delete_blocker(s, s.get(db.User, uid(client, pandit_headers))) is None
        assert service.payout_total(s, partner_id, datetime(2000, 1, 1))[0] == 77000
    healthy()


def test_booking_is_refused_when_it_should_be_and_repeats_once(client, user, pandit, setup, monkeypatch):
    pandit_headers, partner_id = pandit()
    same = key()
    first = book(client, user, partner_id, headers=same)
    assert book(client, user, partner_id, headers=same, start_at=first["booking"]["start_at"])["booking"]["id"] == (
        first["booking"]["id"])
    book(client, user, partner_id, expect=422, headers=same, taluka="other",
         start_at=first["booking"]["start_at"])  # fmt: skip
    book(client, user, partner_id, expect=409, start_at=first["booking"]["start_at"])  # the time is taken
    later = (now() + timedelta(days=20)).isoformat() + "Z"
    book(client, user, partner_id, total=1, expect=409, start_at=later)  # price changed
    book(client, pandit_headers, partner_id, expect=404, start_at=later)  # not oneself
    book(client, user, "nobody", expect=404, start_at=later)
    book(client, user, partner_id, expect=422, start_at=(now() - timedelta(days=1)).isoformat() + "Z")
    book(client, user, partner_id, expect=422, start_at=later, family_tz="Mars/Base")
    book(client, user, partner_id, expect=422, start_at=later, address={"name": "Asha", "phone": "9876543210"})
    book(client, user, partner_id, expect=404, start_at=later, rite_key="none")
    setup.clear()  # no longer matches the area, hours or language
    book(client, user, partner_id, expect=409, start_at=later)
    setup.append(partner_id)
    monkeypatch.setenv("STORE_MAX_OPEN_ORDERS", "1")
    from backend.app import config

    config.get_settings.cache_clear()
    book(client, user, partner_id, expect=409, start_at=later)
    flag(value=False)
    book(client, user, partner_id, expect=404, start_at=later)
    # existing bookings stay reachable with the module off
    assert get(client, user, first["booking"]["id"])["status"] == "awaiting_payment"


def test_an_unpaid_booking_is_cancelled_or_expires(client, user, pandit):
    _, partner_id = pandit()
    ident = book(client, user, partner_id)["booking"]["id"]
    assert client.post(f"/api/v1/store/orders/{row(ident).order_id}/cancel", headers=user).status_code == 200
    assert row(ident).status == "cancelled"
    act(client, user, ident, "cancel")  # again
    second = book(client, user, partner_id)
    with db.session() as s:
        assert orders.expire(s, now() + timedelta(hours=1)) == 1
    assert row(second["booking"]["id"]).status == "cancelled"
    act(client, user, second["booking"]["id"], "pay", 409)
    captured(client, second["payment"])  # money that arrives late goes straight back
    assert refunds(second["booking"]["id"]) == [(DAKSHINA, "done")]
    third = book(client, user, partner_id)["booking"]["id"]
    act(client, user, third, "cancel")
    assert row(third).status == "cancelled"
    healthy()


def test_the_store_cannot_cancel_a_paid_booking(client, user, pandit):
    _, partner_id = pandit()
    ident = paid(client, user, partner_id)
    reply = client.post(f"/api/v1/store/orders/{row(ident).order_id}/cancel", headers=user)
    assert reply.json()["detail"] == "cancelInBookings"


def test_a_declined_or_unanswered_booking_goes_to_the_next_purohit(client, user, pandit):
    first, first_id = pandit()
    dear, dear_id = pandit(dakshina=DAKSHINA + 1)
    cheap, cheap_id = pandit(dakshina=DAKSHINA - 10000)
    ident = paid(client, user, first_id)
    assert act(client, first, ident, "decline") == {"ok": True}
    found = row(ident)
    assert (found.partner_id, found.status, found.dakshina_paise) == (cheap_id, "offered", DAKSHINA - 10000)
    assert refunds(ident) == [(10000, "done")]  # the difference goes back
    get(client, first, ident, 404)
    clock(now() + timedelta(hours=13))  # no answer: nobody is left
    assert row(ident).status == "refunded"
    assert refunds(ident) == [(10000, "done"), (DAKSHINA - 10000, "done")]
    with db.session() as s:
        outcomes = {o.partner_id: o.outcome for o in s.scalars(select(BookingOffer))}
    assert outcomes == {first_id: "declined", cheap_id: "timeout"}
    act(client, cheap, ident, "accept", 409)
    healthy()


def test_next_purohit_skips_those_who_cannot_take_it(client, user, pandit, setup):
    first, first_id = pandit()
    _, busy_id = pandit()
    change(paid(client, user, busy_id), status="accepted")
    setup.extend([uid(client, user), "unknown"])
    _, gone_id = pandit()
    with db.session() as s:
        s.get(PartnerRite, (gone_id, RITE)).active = False
        s.commit()
    ident = paid(client, user, first_id)
    act(client, first, ident, "cancel")  # an offered booking is declined by cancelling it
    assert row(ident).status == "refunded"


def test_late_cancellation_fee_goes_to_the_partner(client, user, pandit, monkeypatch):
    platform_fee(monkeypatch, late=2000, free_hours=1000)
    pandit_headers, partner_id = pandit()
    total = DAKSHINA + 11800
    ident = paid(client, user, partner_id, total)
    act(client, pandit_headers, ident, "accept")
    assert get(client, user, ident)["cancel_refund_paise"] == total - 20000
    act(client, user, ident, "cancel")
    assert refunds(ident) == [(total - 20000, "done")]
    found = earning(ident)
    assert (found.gross_paise, found.commission_paise, found.net_paise, found.reversed_paise) == (
        20000, 6000, 14000, 0)  # fmt: skip
    act(client, user, ident, "cancel")
    assert len(refunds(ident)) == 1
    with db.session() as s:
        note = s.scalar(select(m.CreditNote))
        assert note.total_paise == total - 20000 and note.tax_paise + note.taxable_paise < note.total_paise
    healthy()


def test_partner_cancelling_late_gives_everything_back_plus_the_same_charge(client, user, pandit, monkeypatch):
    platform_fee(monkeypatch, bps=0, late=2000, free_hours=1000)
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id)
    act(client, pandit_headers, ident, "accept")
    act(client, pandit_headers, ident, "cancel")
    assert row(ident).status == "cancelled" and refunds(ident) == [(DAKSHINA, "done")]
    assert client.get("/api/v1/me/wallet", headers=user).json()["balance_paise"] == 20000
    healthy()


def test_staff_refund_reverses_the_partners_share(client, user, admin, pandit):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id)
    act(client, pandit_headers, ident, "accept")
    started(ident)
    act(client, pandit_headers, ident, "done")
    act(client, user, ident, "confirm", json={})
    part = {"reason": "half done", "amount_paise": 50000}
    reply = client.post(f"{ADMIN}/{ident}/refund", json=part, headers={**admin, **(same := key())})
    assert reply.status_code == 200 and reply.json()["refunded_paise"] == 50000
    client.post(f"{ADMIN}/{ident}/refund", json=part, headers={**admin, **same})  # once
    assert earning(ident).reversed_paise == 35000 and len(refunds(ident)) == 1
    client.post(f"{ADMIN}/{ident}/refund", json={"reason": "all"}, headers={**admin, **key()})
    assert earning(ident).reversed_paise == earning(ident).net_paise and row(ident).status == "refunded"
    too_much = client.post(f"{ADMIN}/{ident}/refund", json={"reason": "again"}, headers={**admin, **key()})
    assert too_much.status_code == 409
    assert client.post(f"{ADMIN}/none/refund", json={"reason": "abc"}, headers={**admin, **key()}).status_code == 404
    healthy()


def test_disputes_and_the_monitor(client, user, admin, pandit):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id)
    act(client, user, ident, "confirm", 409, json={})
    act(client, pandit_headers, ident, "accept")
    started(ident, hours=3)
    assert act(client, user, ident, "confirm", json={"ok": False})["status"] == "disputed"
    act(client, user, ident, "confirm", json={"ok": False})
    listed = client.get(ADMIN, params={"status": "disputed"}, headers=admin).json()
    assert listed["counts"] == {"disputed": 1} and "contact" not in listed["items"][0]
    assert client.get(ADMIN, params={"status": "odd"}, headers=admin).status_code == 422
    assert client.get(ADMIN, headers=admin).json()["items"][0]["offers"][0]["outcome"] == "accepted"
    assert client.get(ADMIN, headers=user).status_code == 403
    done = act(client, admin, ident, "complete", base=ADMIN, json={"reason": "spoke to both"})
    assert done["status"] == "completed" and earning(ident).net_paise == 70000
    act(client, admin, ident, "complete", 409, base=ADMIN, json={"reason": "again"})
    act(client, admin, "none", "complete", 404, base=ADMIN, json={"reason": "again"})
    # within the window the customer may still dispute a completed booking; nothing of it is paid out meanwhile
    assert act(client, user, ident, "confirm", json={"ok": False})["status"] == "disputed"
    with db.session() as s:
        assert payouts.create_payouts(s, now() + timedelta(days=30)) == []
        s.rollback()
    healthy()


def test_online_and_nri_bookings_need_proof(client, user, pandit):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id, mode="online", payer_tz="America/New_York",
                 address={"name": "Asha", "phone": "+12125550100"})  # fmt: skip
    mine = get(client, user, ident)
    assert mine["nri"] and mine["proof_needed"] and mine["start_payer"].endswith(("-05:00", "-04:00"))
    assert mine["start_family"].endswith("+05:30")
    act(client, pandit_headers, ident, "accept")
    started(ident)
    jpeg = {"content": JPEG, "headers": {**pandit_headers, "Content-Type": "image/jpeg"}}
    assert client.post(f"{API}/{ident}/done", headers=pandit_headers).json()["status"] == "done"
    act(client, user, ident, "confirm", 409, json={})
    bad = client.post(f"{API}/{ident}/proof", content=b"text", headers=jpeg["headers"])
    assert bad.status_code == 415
    reply = client.post(f"{API}/{ident}/proof", **jpeg)
    assert reply.status_code == 200 and reply.json()["status"] == "completed", reply.text
    proof_id = reply.json()["proofs"][0]["id"]
    assert client.get(f"{API}/{ident}/proof/{proof_id}", headers=user).content == JPEG
    assert client.get(f"{API}/{ident}/proof/none", headers=user).status_code == 404
    assert client.post(f"{API}/{ident}/proof", **jpeg).status_code == 409
    assert earning(ident).net_paise == 70000
    healthy()


def test_proof_before_done_and_too_many_files(client, user, pandit, monkeypatch):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id, mode="online")
    act(client, pandit_headers, ident, "accept")
    started(ident)
    send = {"content": JPEG, "headers": {**pandit_headers, "Content-Type": "image/jpeg"}}
    monkeypatch.setattr(service, "MAX_PROOFS", 1)
    assert client.post(f"{API}/{ident}/proof", **send).json()["status"] == "accepted"
    assert client.post(f"{API}/{ident}/proof", **send).status_code == 409
    assert client.post(f"{API}/{ident}/done", headers=pandit_headers).json()["status"] == "completed"
    with db.session() as s:
        service.purge(s, now() + timedelta(days=400))
        assert s.scalar(select(BookingProof)) is None
        assert s.get(ServiceBooking, ident).address_enc is None
    assert list(service.proof_root().iterdir()) == []


@pytest.mark.parametrize("mode, done_first, expected", [
    ("online", False, "refunded"), ("online", True, "refunded"), ("home", False, "disputed"),
    ("home", True, "completed"),
])  # fmt: skip
def test_what_the_clock_does_with_a_booking_nobody_closed(client, user, pandit, mode, done_first, expected):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id, mode=mode)
    act(client, pandit_headers, ident, "accept")
    if done_first:
        started(ident)
        act(client, pandit_headers, ident, "done")
    else:
        started(ident, hours=80)
    clock()  # nothing is due at once, or only for the one long over
    clock(now() + timedelta(days=6))
    assert row(ident).status == expected
    if expected == "refunded":
        assert refunds(ident) == [(DAKSHINA, "done")]
    healthy()


def test_earnings_wait_for_the_payee_and_a_bad_row_stops_nobody(client, user, pandit, monkeypatch):
    pandit_headers, partner_id = pandit(payee=False)
    ident = paid(client, user, partner_id)
    act(client, pandit_headers, ident, "accept")
    started(ident)
    act(client, pandit_headers, ident, "done")
    act(client, user, ident, "confirm", json={})
    assert earning(ident) is None
    clock()
    with db.session() as s:
        assert service.earnings_of_partner(s, partner_id)["payouts"] == []
        s.add(PujaPartner(id=new_id(), kind="pandit", name="P", service_partner_id=partner_id))
        s.commit()
    real_step = service._step
    monkeypatch.setattr(service, "_step", lambda *a: (_ for _ in ()).throw(ValueError("x")))
    clock()
    assert earning(ident) is None
    monkeypatch.setattr(service, "_step", real_step)
    clock()
    assert earning(ident).net_paise == 70000
    healthy()


def astrologer(client, monkeypatch, admin, partner_price=50000, address="12 Temple Road"):
    headers = sign_in(client, monkeypatch, "astro@example.com")
    user_id = uid(client, headers)
    with db.session() as s:
        partner = ensure_partner(s, user_id)
        partner.display_name, partner.kyc_status = "Astro", "verified"
        a = c.Astrologer(partner=partner, id=new_id(), user_id=user_id, skills=",vedic,", inperson_paise=partner_price,
                         office_address_enc=encrypt(address), status="approved")  # fmt: skip
        s.add(a)
        s.add_all([c.AvailabilitySlot(astrologer_id=a.id, weekday=d, start="00:00", end="24:00") for d in range(7)])
        s.commit()
        return headers, partner.id, a.id


def test_in_person_consultation(client, user, admin, monkeypatch):
    flag()
    headers, partner_id, astro_id = astrologer(client, monkeypatch, admin)
    ident = paid(client, user, partner_id, 50000, kind="in_person", rite_key="", address=ADDRESS)
    assert get(client, user, ident)["contact"] == {"address": "12 Temple Road"}  # after payment only
    with db.session() as s:
        s.get(db.User, uid(client, headers)).phone_enc = encrypt("+919999999999")
        s.commit()
    act(client, headers, ident, "accept")
    assert get(client, user, ident)["contact"]["phone"] == "+919999999999"
    with db.session() as s:
        start = s.get(ServiceBooking, ident).start_at
        assert partner_id in service.busy_partner_ids(s, start, start + timedelta(minutes=10))
        assert service.booked(s, partner_id, start, start + timedelta(minutes=10))
    started(ident)
    act(client, headers, ident, "done")
    act(client, user, ident, "confirm", json={})
    with db.session() as s:
        found = s.scalar(select(c.Earning).where(c.Earning.session_id == ident))
        assert (found.gross_paise, found.net_paise) == (50000, 35000)
        assert service.earnings_of_partner(s, partner_id)["outstanding_paise"] == 35000
    act(client, user, ident, "rating", json={"stars": 5})
    client.post(f"{ADMIN}/{ident}/refund", json={"reason": "no show", "amount_paise": 25000},
                headers={**admin, **key()})  # fmt: skip
    with db.session() as s:
        assert s.scalar(select(c.Earning.reversed_paise).where(c.Earning.session_id == ident)) == 17500
    healthy()


def test_in_person_without_answer_is_refunded(client, user, admin, monkeypatch):
    flag()
    headers, partner_id, _ = astrologer(client, monkeypatch, admin)
    ident = paid(client, user, partner_id, 50000, kind="in_person", rite_key="")
    act(client, headers, ident, "decline")
    assert row(ident).status == "refunded" and refunds(ident) == [(50000, "done")]
    with db.session() as s:
        s.scalar(select(c.Astrologer)).inperson_paise = None
        s.commit()
    book(client, user, partner_id, 50000, expect=404, kind="in_person", rite_key="")


def test_delete_blocker_for_open_bookings(client, user, pandit):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id)
    with db.session() as s:
        for person in (user, pandit_headers):
            assert service.delete_blocker(s, s.get(db.User, uid(client, person))) == "bookingOpen"
    act(client, user, ident, "cancel")
    with db.session() as s:
        assert service.delete_blocker(s, s.get(db.User, uid(client, user))) is None


def test_dates_and_matches(client, user, pandit):
    _, partner_id = pandit()
    where = {"rite_key": RITE, "latitude": 18.52, "longitude": 73.86}
    assert client.get(f"{API}/dates", params=where, headers=user).json() == {"needs_muhurta": False, "items": []}
    found = client.get(f"{API}/matches", params={"rite_key": RITE, "state": "Maharashtra", "district": "Pune",
                                                 "start_at": "2030-01-01T05:00:00Z"}, headers=user).json()  # fmt: skip
    assert [(i["partner_id"], i["price"]["total_paise"]) for i in found["items"]] == [(partner_id, DAKSHINA)]


def test_dates_from_the_muhurta_module(client, user, pandit, monkeypatch):
    monkeypatch.setattr(service, "rite_of", lambda db, key: {"needs_muhurta": True, "muhurta_activity": "naming"})
    reply = client.get(f"{API}/dates", params={"rite_key": "x", "latitude": 18.52, "longitude": 73.86,
                                               "from": "2027-02-01", "to": "2027-02-20"}, headers=user)  # fmt: skip
    assert reply.status_code == 200 and reply.json()["needs_muhurta"] and reply.json()["items"], reply.text


def test_small_refusals(client, user, pandit, monkeypatch):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id)
    act(client, user, "none", "cancel", 404)
    get(client, sign_in(client, monkeypatch, "other@example.com"), ident, 404)
    act(client, pandit_headers, ident, "proof", 409)
    with db.session() as s, pytest.raises(HTTPException):
        service.locked(s, "none")
    with db.session() as s:
        with pytest.raises(HTTPException) as refused:
            service.refund_part(s, m.Payment(provider="play"), 1, "x")
        assert refused.value.detail == "cancelOrderInStore"
        assert service.on_paid(s, StoreOrder(id="none")) == "cancelledOrder"
        service.on_refunded(s, "none")
        assert service.sync(s, m.Payment(id="x"), "none") is None
    act(client, pandit_headers, ident, "accept")
    started(ident)
    act(client, pandit_headers, ident, "done")
    client.post(f"{ADMIN}/{ident}/refund", json={"reason": "abc", "amount_paise": 1}, headers={**user, **key()})
    assert refunds(ident) == []


def test_tds_of_an_individual(client, pandit):
    _, partner_id = pandit()
    cfg = {"tds_bps": 10, "tds_no_pan_bps": 500, "tds_threshold_paise": 50_000_000}
    with db.session() as s:
        assert earnings.tds_for(s, partner_id, True, 100_000, cfg, now()) == 5000  # bank, no PAN
        assert earnings.tds_for(s, partner_id, True, 100_000, cfg, now(), "pan") == 0  # within the threshold
        assert earnings.tds_for(s, partner_id, True, 60_000_000, cfg, now(), "pan") == 60_000
        assert consult(s)["payout"]["tds_threshold_paise"] == 50_000_000
        assert consult(s)["payout"]["tcs_bps"] == 0
        assert s.scalar(select(PartnerPayout)) is None
        assert ledger.may_buy("session_credit", "realtime_session", "ios")


ORIGINAL_MATCHES = service._matches


def test_what_the_partner_code_provides(client, monkeypatch):
    import sys
    import types

    from backend.app.partners import service as partners

    with db.session() as s:
        monkeypatch.delattr(partners, "match_purohits", raising=False)
        monkeypatch.delattr(partners, "commission_bps", raising=False)
        assert ORIGINAL_MATCHES(s, RITE) == []
        assert service.commission_of(s, "p", "rite") == 3000
        monkeypatch.setattr(partners, "match_purohits", lambda db, rite, **w: [{"partner_id": rite}], raising=False)
        monkeypatch.setattr(partners, "commission_bps", lambda db, p, kind: 1234, raising=False)
        assert ORIGINAL_MATCHES(s, RITE) == [{"partner_id": RITE}]
        assert service.commission_of(s, "p", "rite") == 1234
        monkeypatch.setitem(sys.modules, "backend.app.partners.rites",
                            types.SimpleNamespace(rite=lambda db, key: {"active": key == "on"}))  # fmt: skip
        assert service.rite_of(s, "on")["active"]
        with pytest.raises(HTTPException):
            service.rite_of(s, "off")


def test_offer_of_the_same_price_and_the_partners_own_cancel(client, user, pandit):
    first, first_id = pandit()
    second, second_id = pandit()
    ident = paid(client, user, first_id)
    assert act(client, first, ident, "cancel") == {"ok": True}  # offered: the same as declining
    assert row(ident).partner_id == second_id and refunds(ident) == []
    act(client, second, ident, "accept")
    act(client, second, ident, "decline", 409)
    healthy()


def test_refusals_of_the_routes(client, user, admin, pandit, setup, monkeypatch):
    from backend.app.booking import routes
    from backend.app.money.gateway import NotConfigured

    pandit_headers, partner_id = pandit()
    setup.append("ghost")
    found = client.get(f"{API}/matches", params={"rite_key": RITE, "state": "M", "district": "P"}, headers=user)
    assert [i["partner_id"] for i in found.json()["items"]] == [partner_id]
    same = key()
    made = book(client, user, partner_id, headers=same)
    ident = made["booking"]["id"]

    def missing():
        raise NotConfigured("gateway")

    real = routes.get_gateway
    monkeypatch.setattr(routes, "get_gateway", missing)
    act(client, user, ident, "pay", 503)
    monkeypatch.setattr(routes, "get_gateway", real)
    captured(client, made["payment"])
    book(client, user, partner_id, headers=same, expect=409, start_at=made["booking"]["start_at"])  # paid already
    mine = paid(client, admin, partner_id, start_at=(now() + timedelta(days=30)).isoformat() + "Z")
    for action in ("refund", "complete"):
        reply = client.post(f"{ADMIN}/{mine}/{action}", json={"reason": "own"}, headers={**admin, **key()})
        assert reply.json()["detail"] == "notYourself", reply.text


def test_mode_must_be_one_the_rite_has(client, user, pandit, monkeypatch):
    _, partner_id = pandit()
    monkeypatch.setattr(service, "rite_of", lambda db, key: {"places": ["home"], "names": {}})
    book(client, user, partner_id, expect=422, mode="online")


def test_money_edges(client, user, admin, pandit, monkeypatch):
    platform_fee(monkeypatch, bps=0, late=10000, free_hours=1000)
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id)
    act(client, pandit_headers, ident, "accept")
    part = {"reason": "goodwill", "amount_paise": DAKSHINA - 100}
    client.post(f"{ADMIN}/{ident}/refund", json=part, headers={**admin, **key()})
    act(client, user, ident, "cancel")  # the late fee is all that is left: nothing more goes back
    assert len(refunds(ident)) == 1 and earning(ident).gross_paise == 100
    act(client, user, ident, "cancel")
    with db.session() as s:
        found = s.get(ServiceBooking, ident)
        assert service.accrue(s, found, now())  # once only
        order_id = found.order_id
        service.on_order_cancelled(s, order_id)  # closed already
        service.on_refunded(s, order_id)
        assert found.status == "cancelled"
        service._tell(s, "nobody", "bookingDone", found)
        service._outcome(s, ServiceBooking(id="none", partner_id="none"), "timeout")
        assert service._left(s, None) == 0
        stray = ServiceBooking(id="x", kind="in_person", partner_id="none", order_id="none", dakshina_paise=1,
                               samagri_paise=0, travel_paise=0, commission_bps=0, user_id="u",
                               start_at=now())  # fmt: skip
        assert service.accrue(s, stray, now()) is False
        s.rollback()


def test_refunding_an_open_booking_and_completion_with_a_refund_on_the_way(client, user, admin, pandit, monkeypatch):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id)
    reply = client.post(f"{ADMIN}/{ident}/refund", json={"reason": "cannot come"}, headers={**admin, **key()})
    assert reply.json()["status"] == "refunded"
    act(client, user, ident, "cancel", 409)
    act(client, user, ident, "confirm", 409, json={})
    other = paid(client, user, partner_id, start_at=(now() + timedelta(days=30)).isoformat() + "Z")
    with db.session() as s:
        service.on_refunded(s, s.get(ServiceBooking, other).order_id)  # the provider returned it by itself
        assert s.get(ServiceBooking, other).status == "refunded"
        s.rollback()
    act(client, pandit_headers, other, "accept")
    started(other)
    act(client, pandit_headers, other, "done")
    real = orders.refund_blocks
    monkeypatch.setattr(orders, "refund_blocks", lambda db, payment: True)
    act(client, user, other, "confirm", 409, json={})
    monkeypatch.setattr(orders, "refund_blocks", real)
    monkeypatch.setattr(payouts, "refund_pending", lambda db, order_id: True)
    with db.session() as s:
        service.staff_complete(s, other, now())
        s.commit()
    assert earning(other) is None


def test_rating_and_views_with_gaps(client, user, pandit, monkeypatch, admin):
    pandit_headers, partner_id = pandit()
    ident = paid(client, user, partner_id, sankalp=None)
    act(client, pandit_headers, ident, "accept")
    assert "sankalp" not in get(client, pandit_headers, ident)["contact"]
    started(ident)
    act(client, pandit_headers, ident, "done")
    act(client, user, ident, "confirm", json={})
    with db.session() as s:
        partner = s.get(service.ServicePartner, partner_id)
        partner.roles.clear()
        s.commit()
    act(client, user, ident, "rating", json={"stars": 3})
    headers, person, astro_id = astrologer(client, monkeypatch, admin)
    visit = paid(client, user, person, 50000, kind="in_person", rite_key="")
    with db.session() as s:
        s.get(c.Astrologer, astro_id).office_address_enc = None
        s.commit()
    assert get(client, user, visit)["contact"] == {}
    with db.session() as s:
        assert service.payout_total(s, person, datetime(2000, 1, 1)) == (0, 0)
        assert service.payout_total(s, "nobody", datetime(2000, 1, 1)) == (0, 0)


def test_purge_keeps_fresh_files(client, user):
    with db.session() as s:
        service.purge(s)  # no folder yet
    root = service.proof_root()
    root.mkdir(parents=True)
    (root / "new.jpg").write_bytes(b"x")
    old = root / "old.jpg"
    old.write_bytes(b"x")
    import os

    os.utime(old, (0, 0))
    with db.session() as s:
        service.purge(s)
    assert [p.name for p in root.iterdir()] == ["new.jpg"]


def test_a_booked_time_is_no_appointment_slot_and_deletion_cancels(client, user, admin, pandit, monkeypatch):
    from backend.app.consult import appointments

    headers, partner_id, astro_id = astrologer(client, monkeypatch, admin)
    flag()
    start = (now() + timedelta(days=5)).replace(minute=0, second=0, microsecond=0)
    paid(client, user, partner_id, 50000, kind="in_person", rite_key="", start_at=start.isoformat() + "Z")
    with db.session() as s:
        monkeypatch.setattr(appointments, "slot_starts", lambda db, a, at: [start])
        with pytest.raises(HTTPException) as refused:
            appointments._free_slot(s, s.get(c.Astrologer, astro_id), "someone", start, now())
        assert refused.value.detail == "slotTaken"
    unpaid = book(client, user, partner_id, 50000, kind="in_person", rite_key="",
                  start_at=(start + timedelta(days=1)).isoformat() + "Z")["booking"]["id"]  # fmt: skip
    with db.session() as s:
        orders.forget(s, uid(client, user))
        s.commit()
    assert row(unpaid).status == "cancelled"


def test_worker_runs_the_reminders_that_exist(client, monkeypatch):
    import importlib.util
    import sys
    import types

    from backend.app import worker

    called = []
    fake = types.SimpleNamespace(run_reminders=lambda s, at: called.append("family"),
                                 run_diary_reminders=lambda s, at: called.append("diary"))  # fmt: skip
    for name in ("backend.app.family.service", "backend.app.trust.service"):
        monkeypatch.setitem(sys.modules, name, fake)
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: True)
    with db.session() as s:
        worker._reminders(s)
    assert called == ["family", "diary"]
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: None)
    with db.session() as s:
        worker._reminders(s)
    assert len(called) == 2


def test_production_needs_the_seller_details_to_charge_a_fee(client, user, pandit, monkeypatch):
    from backend.app import config
    from backend.app.money import billing as money_billing

    with db.session() as s:
        monkeypatch.setattr(money_billing, "get_settings", lambda: config.get_settings().model_copy(
            update={"app_env": "production", "seller_address": ""}))  # fmt: skip
        with pytest.raises(HTTPException) as refused:
            money_billing.booking_quote(s, "u", "o", platform="web", country="IN", total=118, taxable=100, tax=18)
        assert refused.value.status_code == 503
