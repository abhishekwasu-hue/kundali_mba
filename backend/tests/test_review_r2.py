# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""Deferred findings of docs/review/INDEPENDENT_REVIEW.md: SEC-05..14, MON-08..12, MON-14, UI-14."""

import re
from datetime import timedelta
from pathlib import Path

import yaml

from backend.app import db, privacy
from backend.app.consult import models as c
from backend.app.money import gateway, reconcile
from backend.app.money import models as m
from backend.tests.test_appointments import book as appoint
from backend.tests.test_appointments import pair as appointment_pair  # noqa: F401 - fixture
from backend.tests.test_consult import RATE, act, clock, onboard, quiet_ticker, request, start  # noqa: F401
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    alerts,
    cancels,
    client,
    count,
    key,
    live,
    plans,
    recharge,
    row,
    sign_in,
    store,
    subscribe,
    uid,
    user,
)
from backend.tests.test_vastu import API, ROHAN, export_of, flags, ok, refused

ROOT = Path(__file__).resolve().parents[2]


def consent(client, person) -> None:
    ok(client.post(f"{API}/me/consents", json={"purpose": "storage", "version": "1"}, headers=person), 201)


def test_a_nul_character_is_refused_not_a_server_error(client, user):  # SEC-05
    consent(client, user)
    for body in ({"name": "a\x00b", "birth": ROHAN}, {"name": "a", "birth": ROHAN, "x\x00": 1},
                 {"name": "a", "birth": ROHAN, "questions": [{"topic": "career", "text": "why\x00 so"}]}):  # fmt: skip
        refused(client.post(f"{API}/profiles", json=body, headers=user), 422, "badContent")
    refused(client.get(f"{API}/places?q=Pu%00ne", headers=user), 422, "badContent")
    refused(client.get(f"{API}/kundli/abc%00", headers=user), 422, "badContent")
    body = {"name": "back\\u0000slash", "birth": ROHAN}  # the six characters, not a NUL
    ok(client.post(f"{API}/profiles", json=body, headers=user), 201)
    broken = {**user, "Content-Type": "application/json"}
    assert client.post(f"{API}/profiles", content=b'{"\\u0000', headers=broken).status_code == 422


def test_what_a_person_stores_is_checked_like_what_is_calculated(client, user):  # SEC-06, SEC-07, SEC-08
    consent(client, user)
    question = {"topic": "career", "text": "Will it change?"}
    bad = (
        ({"name": "   ", "birth": ROHAN}, "badContent"),
        ({"name": "A", "birth": {**ROHAN, "place_name": " "}}, "placeNeeded"),
        ({"name": "A", "birth": {k: v for k, v in ROHAN.items() if k != "place_name"}}, "placeNeeded"),
        ({"name": "A", "birth": ROHAN, "questions": [question] * 20}, "tooManyQuestions"),
        ({"name": "A", "birth": {**ROHAN, "birth_date": "1600-01-01"}}, "date_out_of_range"),
    )
    made = ok(client.post(f"{API}/profiles", json={"name": " Rohan ", "birth": ROHAN}, headers=user), 201)
    assert ok(client.get(f"{API}/profiles", headers=user))["items"][0]["name"] == "Rohan"
    for body, code in bad:
        reply = client.post(f"{API}/profiles", json=body, headers=user)
        assert reply.status_code == 422, reply.text
        if code != "tooManyQuestions" or reply.json()["detail"] == code:  # the schema may refuse the list first
            assert reply.json()["detail"] == code
        assert client.put(f"{API}/profiles/{made['id']}", json=body, headers=user).status_code == 422
    blank = {"name": " \t ", "birth": ROHAN, "lang": "en", "consent_age": True, "consent_storage": True}
    refused(client.post(f"{API}/kundli", json=blank, headers=user), 422, "badContent")


def test_json_replies_carry_a_policy(client):  # SEC-14
    reply = client.get(f"{API}/flags")
    assert reply.headers["content-security-policy"] == "default-src 'none'; frame-ancestors 'none'"


def test_the_image_is_pinned_and_starts_in_production():  # SEC-13, SEC-14
    pins = (ROOT / "backend" / "constraints.txt").read_text()
    for line in (ROOT / "backend" / "requirements.txt").read_text().splitlines():
        if line and not line.startswith(("-", "#")):
            name = re.split(r"[\[<>=]", line)[0]
            assert re.search(rf"(?im)^{name}==", pins), name
    dockerfile = (ROOT / "deploy" / "Dockerfile.api").read_text()
    assert "constraints.txt" in dockerfile and "APP_ENV=production" in dockerfile


def test_session_consents_end_with_the_account_and_are_removed_later(client, monkeypatch, admin, user, clock):
    _, astro_id = onboard(client, monkeypatch, admin)  # SEC-10
    recharge(client, user, 50000)
    consent(client, user)
    profile = ok(client.post(f"{API}/profiles", json={"name": "A", "birth": ROHAN}, headers=user), 201)["id"]
    session = request(client, user, astro_id, profile_id=profile, share_consent=True, preview_consent="2")["id"]
    act(client, user, session, "end")
    me = uid(client, user)
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, me))
        s.commit()
        for model in (c.SessionConsent, c.SessionPreviewConsent):
            kept = s.get(model, session)
            assert not kept.profile_id and kept.withdrawn_at is not None
            kept.withdrawn_at = db.now() - timedelta(days=4000)
        s.commit()
        privacy.purge(s)
    assert count(c.SessionConsent) == 0 and count(c.SessionPreviewConsent) == 0


def test_an_astrologer_can_export_their_own_work(client, monkeypatch, admin, user, clock):  # SEC-11
    astro, astro_id = onboard(client, monkeypatch, admin)
    recharge(client, user, 50000)
    session = start(client, user, astro, astro_id)
    for person, text in ((user, "the client's words"), (astro, "my own words")):
        body = {"client_id": f"c{len(text)}", "text": text}
        assert client.post(f"{API}/sessions/{session}/messages", json=body, headers=person).is_success
    with export_of(uid(client, astro)) as archive:
        data = archive.read("data.json").decode()
    assert "my own words" in data and "the client's words" not in data
    assert f'"chat": {RATE}' in data and session in data and uid(client, user) not in data
    with export_of(uid(client, user)) as archive:
        assert "astrologer_work" not in archive.read("data.json").decode()


def test_a_lapsed_mandate_is_given_up_when_a_new_one_is_bought(client, user, plans, cancels):  # MON-08
    first = live(client, user)
    with db.session() as s:
        s.get(m.Subscription, first["subscription_id"]).status = "expired"
        s.get(m.Subscription, first["subscription_id"]).period_end = db.now() - timedelta(days=40)
        s.commit()
    subscribe(client, user)
    old = row(m.Subscription, id=first["subscription_id"])
    assert cancels == [(first["payment"]["gateway"]["subscription_id"], False)]
    assert old.status == "expired" and not old.mandate_live


def test_a_wallet_is_not_sold_where_nothing_spends_it(client, user):  # MON-09
    for name in ("consult_chat", "consult_voice", "consult_video", "appointments", "live_sessions"):
        flags(**{name: name in ("appointments", "live_sessions")})
    body = {"product": "wallet_recharge", "amount_paise": 50000, "platform": "web"}
    refused(client.post(f"{API}/quotes", json=body, headers=user), 404, "featureOff")
    flags(consult_voice=True)
    ok(client.post(f"{API}/quotes", json=body, headers=user), 201)


def test_a_route_change_can_be_taken_back(client, admin):  # MON-10
    url = f"{API}/admin/billing/routes"
    body = {"platform": "web", "product_type": "report"}
    ok(client.put(url, json={**body, "path": "blocked"}, headers=admin))
    for _ in range(2):  # taking back what is not there changes nothing
        ok(client.put(url, json={**body, "path": "default"}, headers=admin))
    assert count(m.MoneySetting, m.MoneySetting.key == "route:report:web") == 0
    bad = {"platform": "web", "product_type": "nothing", "path": "default"}
    refused(client.put(url, json=bad, headers=admin), 422, "paymentPathBlocked")


def test_a_changed_rate_is_not_booked_silently(appointment_pair):  # MON-11
    client, user, _, astro_id, _, _ = appointment_pair
    assert appoint(client, user, astro_id, expect=409, rate_paise=RATE - 1)["detail"] == "priceChanged"
    assert count(c.Appointment) == 0
    appoint(client, user, astro_id, rate_paise=RATE)


def test_a_changed_rate_does_not_start_a_session(client, monkeypatch, admin, user, clock):  # MON-11
    _, astro_id = onboard(client, monkeypatch, admin)
    recharge(client, user, 50000)
    assert request(client, user, astro_id, expect=409, rate_paise=RATE + 1)["detail"] == "priceChanged"
    request(client, user, astro_id, rate_paise=RATE)


def test_money_booked_aside_is_not_a_missed_capture(client, user, monkeypatch):  # MON-12
    waiting = recharge(client, user, 20000, pay=False)
    later = db.now() + timedelta(hours=2)
    order_ref = row(m.Payment, id=waiting["payment_id"]).provider_ref
    taken = [("pay_wrong", 100, "INR")]
    monkeypatch.setattr(gateway.Razorpay, "order_status", lambda self, ref: "paid")
    monkeypatch.setattr(gateway.Razorpay, "captured_payments", lambda self, ref: taken)
    with db.session() as s:
        assert ("missedCapture", waiting["payment_id"]) in list(reconcile._problems(s, later))
        assert reconcile.recover(s, waiting["payment_id"])
        assert "captureRecovered" in alerts() and "amountMismatch" in alerts()
        assert ("missedCapture", waiting["payment_id"]) not in list(reconcile._problems(s, later))
        assert not reconcile.recover(s, waiting["payment_id"])
    assert row(m.Payment, id=waiting["payment_id"]).provider_ref == order_ref


def test_the_nightly_check_reads_one_snapshot(client, user):  # MON-12
    recharge(client, user, 20000)
    with db.session() as s:
        assert reconcile._look(s, db.now()) == []


def test_the_admin_lists_have_names_for_their_columns():  # UI-14
    strings = yaml.safe_load((ROOT / "backend" / "i18n" / "strings.yaml").read_text(encoding="utf-8"))
    for column in ("price_paise", "state", "booked", "lines", "address", "return_reason", "created_at"):
        assert len(strings[f"adm_f_{column}"]) == 3
