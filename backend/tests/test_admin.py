# ruff: noqa: F811 - fixtures imported from test_money are parameter names here
"""M6: the second sign-in step, roles, user support, the manual refund close, flags, settings, tickets, legal
pages, grievance and breach records, and the admin web files."""

import json
import re
import time
from datetime import timedelta
from pathlib import Path

import pytest
import yaml
from sqlalchemy import select

from backend import i18n
from backend.app import config, db, privacy
from backend.app.money import models as m
from backend.app.staff import models as s
from backend.app.staff import totp
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    books_agree,
    client,
    count,
    key,
    recharge,
    sign_in,
    uid,
    user,
)

API = "/api/v1"
ROOT = Path(__file__).resolve().parents[2]


def ok(reply, status=200):
    assert reply.status_code == status, reply.text
    return reply.json()


def refused(reply, status, code):
    assert (reply.status_code, reply.json()["detail"]) == (status, code), reply.text


def test_totp_matches_the_rfc_vector():
    secret = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"  # RFC 6238 appendix B, SHA-1
    assert totp.code_at(secret, 59 // 30) == "287082"
    assert totp.match(secret, "287082", 0, at=59) == 1
    assert totp.match(secret, "287082", 1, at=59) is None  # used already


def test_staff_routes_need_the_second_step(client, monkeypatch, admin):
    monkeypatch.setenv("STAFF_TOTP", "1")
    config.get_settings.cache_clear()
    refused(client.get(f"{API}/admin/dashboard", headers=admin), 403, "secondStepNeeded")
    assert ok(client.get(f"{API}/admin/me", headers=admin))["second_step"] == {"required": True, "enrolled": False}
    secret = ok(client.post(f"{API}/admin/auth/totp/enroll", headers=admin))["secret"]
    refused(client.post(f"{API}/admin/auth/totp", json={"code": "000000"}, headers=admin), 403, "badCode")
    code = totp.code_at(secret, int(time.time() // 30))
    session = ok(client.post(f"{API}/admin/auth/totp", json={"code": code}, headers=admin))["session"]
    refused(client.post(f"{API}/admin/auth/totp", json={"code": code}, headers=admin), 403, "badCode")  # once only
    both = admin | {"X-Admin-Session": session}
    ok(client.get(f"{API}/admin/dashboard", headers=both))
    ok(client.get(f"{API}/admin/reconciliation", headers=both))  # the older staff routes too
    refused(client.get(f"{API}/admin/reconciliation", headers=admin), 403, "secondStepNeeded")
    refused(client.post(f"{API}/admin/auth/totp/enroll", headers=admin), 409, "secondStepExists")
    other = sign_in(client, monkeypatch, "plain@example.com")
    refused(client.get(f"{API}/admin/dashboard", headers=other | {"X-Admin-Session": session}), 403, "admin only")
    refused(client.get(f"{API}/admin/me", headers=other), 403, "forbidden")
    for _ in range(5):
        client.post(f"{API}/admin/auth/totp", json={"code": "000000"}, headers=admin)
    refused(client.post(f"{API}/admin/auth/totp", json={"code": "000000"}, headers=admin), 429, "rateLimited")


def test_production_cannot_switch_the_second_step_off(monkeypatch):
    from fastapi import HTTPException

    from backend.app import deps

    monkeypatch.setenv("STAFF_TOTP", "0")
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "x" * 32)
    config.get_settings.cache_clear()
    try:
        with pytest.raises(HTTPException):
            deps.need_second_step(db.User(id="a", token_version=0), "")
    finally:
        config.get_settings.cache_clear()


def test_roles_are_least_privilege_and_audited(client, monkeypatch, admin, user):
    person = uid(client, user)
    body = {"role": "support", "grant": True, "reason": "joins support"}
    refused(client.put(f"{API}/admin/users/{person}/roles", json=body, headers=user), 403, "admin only")
    refused(client.put(f"{API}/admin/users/{uid(client, admin)}/roles", json=body, headers=admin), 403,
            "notYourself")  # fmt: skip
    ok(client.put(f"{API}/admin/users/{person}/roles", json=body, headers=admin))
    assert client.get(f"{API}/me", headers=user).status_code == 401  # tokens of the old roles end
    agent = sign_in(client, monkeypatch, "user@example.com")
    found = ok(client.get(f"{API}/admin/users", params={"q": "owner@example.com"}, headers=agent))["items"]
    assert found[0]["email"] == "o***@example.com" and "owner@" not in json.dumps(found)
    for path in ("dashboard", "audit", "flags", "money/payments", "breaches", "settings"):
        assert client.get(f"{API}/admin/{path}", headers=agent).status_code == 403, path
    refused(client.post(f"{API}/admin/users/{found[0]['id']}/sign-out", json={"reason": "test"}, headers=agent),
            403, "forbidden")  # support may not act on an admin  # fmt: skip
    actions = [a["action"] for a in ok(client.get(f"{API}/admin/audit", headers=admin))["items"]]
    assert "role_grant" in actions and "user_search" in actions


def test_support_actions_on_a_user(client, admin, user):
    person = uid(client, user)
    view = ok(client.get(f"{API}/admin/users/{person}", headers=admin))
    assert view["email"] == "u***@example.com" and view["balance_paise"] == 0
    reason = {"reason": "asked by email"}
    ok(client.post(f"{API}/admin/users/{person}/export", json=reason, headers=admin), 202)
    ok(client.post(f"{API}/admin/users/{person}/delete", json=reason, headers=admin), 202)
    requests = ok(client.get(f"{API}/admin/requests", headers=admin))
    assert requests["deletions"][0]["user_id"] == person and requests["exports"][0]["user_id"] == person
    ok(client.post(f"{API}/admin/users/{person}/delete/cancel", json=reason, headers=admin))
    assert client.get(f"{API}/me", headers=user).json()["delete_after"] is None
    ok(client.post(f"{API}/admin/users/{person}/sign-out", json=reason, headers=admin))
    assert client.get(f"{API}/me", headers=user).status_code == 401


def _stuck_refund(client, admin, user, monkeypatch) -> str:
    """A recharge refund the provider never confirms."""
    from backend.app.money import gateway

    recharge(client, user, 50000)
    payment = ok(client.get(f"{API}/admin/money/payments", headers=admin))["items"][0]

    def lost(*args, **kwargs):
        raise TimeoutError

    monkeypatch.setattr(type(gateway.get_gateway()), "refund", lost)
    body = {"payment_id": payment["id"], "amount_paise": 20000, "reason": "asked"}
    return ok(client.post(f"{API}/admin/refunds", json=body, headers=admin | key()), 201)["refund_id"]


def _age(refund_id: str, days: int) -> None:
    with db.session() as session:
        session.get(m.Refund, refund_id).created_at -= timedelta(days=days)
        session.commit()


@pytest.mark.parametrize(("outcome", "status", "balance"), [("not_made", "failed", 50000),
                                                           ("paid_outside", "done", 30000)])  # fmt: skip
def test_a_stuck_refund_is_closed_by_hand_once(client, monkeypatch, admin, user, outcome, status, balance):
    refund_id = _stuck_refund(client, admin, user, monkeypatch)
    url = f"{API}/admin/refunds/{refund_id}/close"
    body = {"outcome": outcome, "reference": "UTR 12345", "reason": "provider cannot pay"}
    refused(client.post(url, json=body, headers=admin | key()), 409, "refundNotStuck")
    assert client.post(url, json=body, headers=user | key()).status_code == 403
    _age(refund_id, 8)
    once = admin | key()
    assert ok(client.post(url, json=body, headers=once))["status"] == status
    assert ok(client.post(url, json=body, headers=once))["status"] == status  # a repeat books nothing
    refused(client.post(url, json=body, headers=admin | key()), 409, "refundNotPending")
    ledger = ok(client.get(f"{API}/admin/money/ledger", params={"user_id": uid(client, user)}, headers=admin))
    assert ledger["balance_paise"] == ledger["ledger_sum_paise"] == balance
    books_agree()
    assert count(m.AuditLog, m.AuditLog.action == "refund_close") == 1


def test_tax_csv_has_no_buyer_details(client, admin, user):
    recharge(client, user, 50000)
    reply = client.get(f"{API}/admin/money/tax.csv", params={"start": "2000-01-01", "end": "2100-01-01"},
                       headers=admin)  # fmt: skip
    lines = reply.text.strip().splitlines()
    assert len(lines) == 2 and lines[1].startswith("invoice,") and "example.com" not in reply.text


def test_flags_and_settings(client, admin, user):
    flag = {"enabled": False, "reason": "pause"}
    refused(client.put(f"{API}/admin/flags/admin", json=flag, headers=admin), 409, "wouldLockAdmin")
    refused(client.put(f"{API}/admin/flags/nothing", json=flag, headers=admin), 404, "not found")
    assert client.put(f"{API}/admin/flags/support", json=flag, headers=user).status_code == 403
    ok(client.put(f"{API}/admin/flags/support", json=flag, headers=admin))
    refused(client.get(f"{API}/tickets", headers=user), 404, "featureOff")
    assert client.get(f"{API}/legal/privacy").status_code == 200  # legal pages have no switch
    refused(client.put(f"{API}/admin/settings/site", json={"key": "company_name", "value": 5}, headers=admin), 422,
            "badSetting")  # fmt: skip
    ok(client.put(f"{API}/admin/settings/site", json={"key": "company_name", "value": "Example LLP"},
                  headers=admin))  # fmt: skip
    assert "Example LLP" in client.get(f"{API}/legal/terms", params={"lang": "en"}).text


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_legal_pages_are_drafts_with_nothing_invented(client, lang):
    for page in ("terms", "privacy", "refunds", "astrologer-terms", "disclaimer", "grievance", "contact"):
        body = ok(client.get(f"{API}/legal/{page}", params={"lang": lang}))
        assert body["draft"] and body["notice"] and body["sections"]
        assert not re.search(r"\{[a-z_]+\}", json.dumps(body)), page
    grievance = ok(client.get(f"{API}/legal/grievance", params={"lang": lang}))
    assert i18n.t("toBeFilled", lang) in grievance["sections"][0]["text"]


def test_the_owner_company_is_named_and_nothing_else_is_assumed(client):
    terms = client.get(f"{API}/legal/terms", params={"lang": "en"}).json()
    text = json.dumps(terms)
    assert terms["company"] == "Northbound Private Technologies" and "GSTIN: [to be filled]" in text
    assert "to be reviewed by a lawyer" in terms["notice"]


def test_content_has_the_same_shape_in_every_language():
    def shape(folder, lang):
        data = yaml.safe_load((ROOT / "content" / folder / f"{lang}.yaml").read_text(encoding="utf-8"))
        if folder == "help":
            return len(data["items"])
        return {k: (len(v["sections"]), sorted(re.findall(r"\{\w+\}", json.dumps(v))))
                for k, v in data["pages"].items()}  # fmt: skip

    for folder in ("help", "legal"):
        assert shape(folder, "mr") == shape(folder, "hi") == shape(folder, "en"), folder


def test_tickets_grievances_and_their_life(client, monkeypatch, admin, user):
    body = {"category": "grievance", "subject": "Charged twice", "body": "Please look at my payment."}
    ticket = ok(client.post(f"{API}/tickets", json=body, headers=user), 201)
    other = sign_in(client, monkeypatch, "other@example.com")
    assert client.get(f"{API}/tickets/{ticket['id']}", headers=other).status_code == 404
    assert client.get(f"{API}/admin/tickets", headers=other).status_code == 403
    register = ok(client.get(f"{API}/admin/grievances", headers=admin))["items"]
    assert register[0]["ticket_id"] == ticket["id"] and register[0]["resolve_by"] is None  # no period assumed
    ok(client.post(f"{API}/admin/tickets/{ticket['id']}/messages", json={"body": "We are checking."},
                   headers=admin), 201)  # fmt: skip
    thread = ok(client.get(f"{API}/tickets/{ticket['id']}", headers=user))
    assert thread["status"] == "answered" and [x["from_staff"] for x in thread["messages"]] == [False, True]
    notices = client.get(f"{API}/notifications", headers=user).text
    assert "ticketAnswered" in notices
    step = f"{API}/admin/grievances/{register[0]['id']}"
    ok(client.post(step, json={"status": "acknowledged"}, headers=admin))
    refused(client.post(step, json={"status": "resolved"}, headers=admin), 422, "noteNeeded")
    assert ok(client.post(step, json={"status": "resolved", "note": "Refunded."}, headers=admin))["resolved_at"]
    with db.session() as session:
        stored = session.scalars(select(s.TicketMessage)).first().body_enc
        person = uid(client, user)
        exported = privacy.build_zip(session, person)
        assert "payment" not in stored and exported
        privacy.delete_account(session, session.get(db.User, person))
    assert count(s.Ticket) == 1 and count(s.Ticket, s.Ticket.user_id == person) == 0  # kept without the person
    ok(client.post(f"{API}/admin/tickets/{ticket['id']}/status", json={"status": "closed"}, headers=admin))
    with db.session() as session:
        privacy.purge(session, db.now() + timedelta(days=config.get_settings().ticket_retention_days + 1))
    assert count(s.Ticket) == 0 and count(s.TicketMessage) == 0


def test_guest_tickets_move_with_the_account(client, monkeypatch, admin):
    guest = {"Authorization": f"Bearer {client.post(f'{API}/auth/guest').json()['token']}"}
    body = {"category": "other", "subject": "Hello", "body": "A question."}
    ok(client.post(f"{API}/tickets", json=body, headers=guest), 201)
    from backend.app import routes

    sent = []
    monkeypatch.setattr(routes, "get_sender", lambda: type("S", (), {"send": lambda self, to, c: sent.append(c)})())
    client.post(f"{API}/auth/otp/request", json={"email": "new@example.com"})
    token = client.post(f"{API}/auth/otp/verify", json={"email": "new@example.com", "code": sent[0]},
                        headers=guest).json()["token"]  # fmt: skip
    assert len(ok(client.get(f"{API}/tickets", headers={"Authorization": f"Bearer {token}"}))["items"]) == 1


def test_breach_records(client, admin, user):
    body = {"detected_at": "2026-12-20T10:00:00+05:30", "summary": "A test entry.", "affected_count": 0}
    assert client.post(f"{API}/admin/breaches", json=body, headers=user).status_code == 403
    row = ok(client.post(f"{API}/admin/breaches", json=body, headers=admin), 201)
    assert row["detected_at"] == "2026-12-20T04:30:00Z"
    done = ok(client.post(f"{API}/admin/breaches/{row['id']}", json={"actions": "Closed it.", "status": "closed"},
                          headers=admin))  # fmt: skip
    assert done["status"] == "closed" and done["actions"] == "Closed it."
    assert ok(client.get(f"{API}/admin/dashboard", headers=admin))["users"] == 2


def test_web_files_and_their_strings(client, admin):
    page = client.get("/admin")
    assert page.status_code == 200 and "script-src" not in page.headers["content-security-policy"]
    assert "default-src 'self'" in page.headers["content-security-policy"]
    script = client.get("/admin/assets/admin.js")
    assert script.status_code == 200 and "innerHTML" not in script.text
    assert client.get("/admin/assets/index.html").status_code == 404
    strings = client.get("/admin/strings", params={"lang": "mr"}).json()
    assert strings["adm_title"] and all(k.startswith("adm_") for k in strings)
    for name in re.findall(r"^  (\w+): \[", script.text, re.M):  # every page has a title
        assert f"adm_p_{name}" in strings, name
    arb = (ROOT / "app/lib/l10n/app_en.arb").read_text(encoding="utf-8")
    assert "adm_" not in arb
