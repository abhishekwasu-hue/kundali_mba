"""PROMPT 17: the parts together - registration, matching and booking without stand-ins, suspension, chat safety."""

# ruff: noqa: F811 - fixtures imported from the other tests are parameter names here
from datetime import date, datetime, timedelta

from sqlalchemy import select

from backend.app import db
from backend.app.booking import service as bookings
from backend.app.booking.models import ServiceBooking
from backend.app.consult import models as c
from backend.app.db import now
from backend.app.store.models import PujaPartner
from backend.app.trust.models import WellbeingHold
from backend.tests.test_money import BIRTH, admin, captured, client, key, sign_in, uid, user  # noqa: F401
from backend.tests.test_p17_partners import approved, decide, on  # noqa: F401 - fixtures
from backend.tests.test_p17_trust import flags_on, say, talk  # noqa: F401 - fixtures

API = "/api/v1"


def next_monday() -> datetime:
    day = date.today() + timedelta(days=8 - date.today().isoweekday() + 7)
    return datetime(day.year, day.month, day.day, 4, 30)  # 10:00 IST


def booked(client, person, partner_id) -> str:
    body = {"partner_id": partner_id, "rite_key": "satyanarayan_puja", "mode": "home",
            "start_at": next_monday().isoformat() + "Z", "platform": "web", "state": "Maharashtra",
            "district": "Pune", "lang": "mr", "expected_total_paise": 120000,
            "address": {"name": "Asha Kale", "phone": "9876543210", "line1": "1 Main Road", "city": "Pune",
                        "pincode": "411001"}}  # fmt: skip
    reply = client.post(f"{API}/bookings", json=body, headers={**person, **key()})
    assert reply.status_code == 201, reply.text
    captured(client, reply.json()["payment"])
    return reply.json()["booking"]["id"]


def state(ident) -> str:
    with db.session() as s:
        return s.get(ServiceBooking, ident).status


def test_a_registered_purohit_is_matched_booked_and_released_on_suspension(on, monkeypatch, admin, user):
    flags_on("purohit_booking")
    pandit, partner_id = approved(on, monkeypatch, admin)
    with db.session() as s:
        payee = s.scalar(select(PujaPartner).where(PujaPartner.service_partner_id == partner_id))
        assert payee.kind == "pandit" and payee.bank_enc and payee.commission_bps == 3000
    ident = booked(on, user, partner_id)
    assert state(ident) == "offered"
    decide(on, admin, partner_id, "suspend")
    refused = on.post(f"{API}/bookings/{ident}/accept", headers=pandit)
    assert refused.status_code == 409, refused.text
    with db.session() as s:
        bookings.run_due(s, now())
    assert state(ident) == "refunded"  # nobody else serves the area


def test_an_accepted_booking_of_a_suspended_purohit_is_cancelled(on, monkeypatch, admin, user):
    flags_on("purohit_booking")
    pandit, partner_id = approved(on, monkeypatch, admin)
    ident = booked(on, user, partner_id)
    assert on.post(f"{API}/bookings/{ident}/accept", headers=pandit).status_code == 200
    decide(on, admin, partner_id, "suspend")
    with db.session() as s:
        bookings.run_due(s, now())
    assert state(ident) == "cancelled"


def test_dismissing_a_flag_releases_the_message_and_takes_the_strike_back(client, talk, admin):
    session_id, person, astro = talk
    first = say(session_id, "astrologer", "I can arrange the puja for you")
    second = say(session_id, "astrologer", "Without the puja you will lose everything")
    assert first["held"] and second["held"]
    queue = client.get(f"{API}/admin/moderation", headers=admin).json()["items"]
    assert len(queue) == 2  # the repeat is still in front of a moderator, and its strike is counted once
    later = next(f for f in queue if f["message_seq"] == second["seq"])
    with db.session() as s:
        assert [x.flag_id for x in s.scalars(select(c.AstrologerStrike))] == [later["id"]]
    seen = f"{API}/sessions/{session_id}/messages"
    assert client.get(seen, headers=person).json()["items"] == []
    done = client.post(f"{API}/admin/moderation/{later['id']}", json={"action": "dismiss"}, headers=admin)
    assert done.status_code == 200, done.text
    assert [m["seq"] for m in client.get(seen, headers=person).json()["items"]] == [second["seq"]]
    assert len(client.get(seen, headers=astro).json()["items"]) == 2
    with db.session() as s:
        assert s.scalar(select(c.AstrologerStrike.id)) is None
    other = next(f for f in queue if f["id"] != later["id"])
    struck = client.post(f"{API}/admin/moderation/{other['id']}", json={"action": "strike"}, headers=admin)
    assert struck.json()["strikes"] == 1


def test_questions_in_a_kundli_are_screened(client, user):
    flags_on("wellbeing_referral")
    body = {"name": "Asha Kale", "birth": BIRTH, "consent_age": True, "consent_storage": True, "lang": "en",
            "questions": [{"category": "other", "text": "I want to die"}]}
    reply = client.post(f"{API}/kundli", json=body, headers=user)
    assert reply.status_code == 202, reply.text
    with db.session() as s:
        assert s.get(WellbeingHold, uid(client, user)) is not None
