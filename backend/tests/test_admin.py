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
from backend.app.money import core
from backend.app.money import models as m
from backend.app.staff import models as s
from backend.app.staff import totp
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    books_agree,
    client,
    count,
    key,
    needs_pg,
    recharge,
    sign_in,
    together,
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


def test_role_refusals_and_revoking(client, admin, user):
    person = uid(client, user)
    token = ok(client.post(f"{API}/auth/guest"))["token"]
    guest = uid(client, {"Authorization": f"Bearer {token}"})
    body = {"role": "support", "grant": True, "reason": "joins support"}
    refused(client.put(f"{API}/admin/users/{guest}/roles", json=body, headers=admin), 409,
            "emailSignInNeeded")  # fmt: skip
    ok(client.put(f"{API}/admin/users/{person}/roles", json=body, headers=admin))
    ok(client.put(f"{API}/admin/users/{person}/roles", json=body | {"grant": False}, headers=admin))
    with db.session() as s:
        assert s.get(db.UserRole, (person, "support")) is None
    ok(client.put(f"{API}/admin/users/{person}/roles", json=body | {"grant": False}, headers=admin))  # nothing to do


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


def _gateway(monkeypatch, result):
    from backend.app.money import gateway

    def refund_(self, payment, amount, idem):
        if callable(result):
            return result()
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(type(gateway.get_gateway()), "refund", refund_)


def _paid(client, admin, user) -> str:
    recharge(client, user, 50000)
    return ok(client.get(f"{API}/admin/money/payments", headers=admin))["items"][0]["id"]


def _ask(client, admin, payment_id, amount=20000) -> dict:
    body = {"payment_id": payment_id, "amount_paise": amount, "reason": "asked"}
    return ok(client.post(f"{API}/admin/refunds", json=body, headers=admin | key()), 201)


def _never_sent(client, admin, user) -> str:
    """Reserved, but the process stopped before the provider was asked."""
    payment_id = _paid(client, admin, user)
    with db.session() as session:
        refund = core.reserve_refund(session, session.get(m.Payment, payment_id), 20000, "x")
        session.commit()
        return refund.id


def _change(refund_id: str, days: int = 0, **values) -> None:
    with db.session() as session:
        refund = session.get(m.Refund, refund_id)
        refund.created_at -= timedelta(days=days)
        for name, value in values.items():
            setattr(refund, name, value)
        session.commit()


def _close(client, admin, refund_id, outcome="paid_outside", reference="UTR 12345", headers=None):
    body = {"outcome": outcome, "reference": reference, "reason": "provider cannot pay"}
    return client.post(f"{API}/admin/refunds/{refund_id}/close", json=body, headers=headers or admin | key())


@pytest.mark.parametrize(("outcome", "status", "balance"), [("not_made", "failed", 50000),
                                                           ("paid_outside", "done", 30000)])  # fmt: skip
def test_a_stuck_refund_is_closed_by_hand_once(client, admin, user, outcome, status, balance):
    refund_id = _never_sent(client, admin, user)
    refused(_close(client, admin, refund_id, outcome), 409, "refundNotStuck")
    assert _close(client, admin, refund_id, outcome, headers=user | key()).status_code == 403
    _change(refund_id, days=8)
    once = admin | key()
    assert ok(_close(client, admin, refund_id, outcome, headers=once))["status"] == status
    assert ok(_close(client, admin, refund_id, outcome, headers=once))["status"] == status  # a repeat books nothing
    refused(_close(client, admin, refund_id, outcome), 409, "refundNotPending")
    ledger = ok(client.get(f"{API}/admin/money/ledger", params={"user_id": uid(client, user)}, headers=admin))
    assert ledger["balance_paise"] == ledger["ledger_sum_paise"] == balance
    books_agree()
    assert count(m.AuditLog, m.AuditLog.action == "refund_close") == 1


def test_refund_close_refusals(client, admin, user):
    refused(_close(client, admin, "nothing"), 404, "not found")
    refund_id = _never_sent(client, admin, user)
    _change(refund_id, days=8, provider_refund_id="rf_1")
    refused(_close(client, admin, refund_id), 409, "refundInFlight")
    _change(refund_id, provider_refund_id=None, claimed_until=db.now() + timedelta(minutes=5))
    refused(_close(client, admin, refund_id), 409, "refundInFlight")
    _change(refund_id, claimed_until=db.now() - timedelta(minutes=5), answer_unknown=True)
    refused(_close(client, admin, refund_id), 409, "refundAnswerUnknown")
    _change(refund_id, claimed_until=None, answer_unknown=False, user_id=uid(client, admin))
    refused(_close(client, admin, refund_id), 403, "notYourself")


def test_owed_money_cannot_be_written_off_and_a_reference_is_used_once(client, admin, user):
    refund_id = _never_sent(client, admin, user)
    payment_id = ok(client.get(f"{API}/admin/money/refunds", headers=admin))["items"][0]["payment_id"]
    _change(refund_id, auto=True, rejections=1)
    refused(_close(client, admin, refund_id, "not_made"), 409, "refundOwed")
    _change(refund_id, auto=False, days=8)
    with db.session() as session:
        session.get(m.Payment, payment_id).ungranted = True
        session.commit()
    refused(_close(client, admin, refund_id, "not_made"), 409, "refundOwed")
    with db.session() as session:
        session.get(m.Payment, payment_id).ungranted = False
        session.add(m.Refund(id="earlier", user_id="x", payment_id="y", amount_paise=1, status="done",
                             provider_refund_id="manual:UTR 1"))  # fmt: skip
        session.commit()
    refused(_close(client, admin, refund_id, reference="UTR 1"), 409, "referenceUsed")


def test_no_close_while_the_provider_is_asked_and_the_answer_unknown(client, admin, user, monkeypatch):
    """The first send and a retry both claim the refund; a lost answer must be asked about again."""
    payment_id, seen = _paid(client, admin, user), []

    def during():
        refund_id = count_id()
        _change(refund_id, days=8)
        seen.append(_close(client, admin, refund_id).json()["detail"])
        with db.session() as session:  # a second send while the first runs asks nobody
            core.send_refund(session, refund_id)
        raise TimeoutError

    def count_id() -> str:
        with db.session() as session:
            return session.scalar(select(m.Refund.id))

    _gateway(monkeypatch, during)
    refund_id = _ask(client, admin, payment_id)["refund_id"]
    refused(_close(client, admin, refund_id), 409, "refundAnswerUnknown")
    retry = f"{API}/admin/refunds/{refund_id}/retry"
    ok(client.post(retry, headers=admin | key()))
    assert seen == ["refundInFlight", "refundInFlight"]
    _gateway(monkeypatch, ("rf_ok", "processed"))
    assert ok(client.post(retry, headers=admin | key()))["status"] == "done"
    books_agree()


@pytest.mark.parametrize(("holder", "kept"), [(None, "rf_late"), ("same", "rf_late"), ("another", None)])
def test_a_late_answer_is_kept_and_reported(client, admin, user, monkeypatch, holder, kept):
    payment_id = _paid(client, admin, user)

    def closed_meanwhile():
        with db.session() as session:
            refund = session.scalar(select(m.Refund))
            refund.status = "failed"
            if holder == "same":  # a webhook stored the id first: nothing new to report
                refund.provider_refund_id = "rf_late"
            elif holder == "another":  # an external refund row already holds it
                session.add(m.Refund(id="ext", user_id="x", payment_id="y", amount_paise=1, status="done",
                                     provider_refund_id="rf_late"))  # fmt: skip
            session.commit()
        return "rf_late", "processed"

    _gateway(monkeypatch, closed_meanwhile)
    _ask(client, admin, payment_id)
    with db.session() as session:
        assert session.scalar(select(m.Refund.provider_refund_id).where(m.Refund.id != "ext")) == kept
    reported = count(m.ReconciliationAlert, m.ReconciliationAlert.code == "lateRefundAnswer")
    assert reported == (0 if holder == "same" else 1)


@needs_pg
def test_two_closes_at_once_book_once(client, admin, user):
    refund_id = _never_sent(client, admin, user)
    _change(refund_id, days=8)
    results = together(*[lambda: _close(client, admin, refund_id, reference=f"R-{time.monotonic_ns()}")] * 3)
    assert sorted(r.status_code for r in results) == [200, 409, 409]
    books_agree()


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


def test_second_step_reset_ends_sessions_and_allows_a_new_secret(client, monkeypatch, admin, user):
    person = uid(client, user)
    reason = {"reason": "lost phone"}
    ok(client.put(f"{API}/admin/users/{person}/roles", json={"role": "support", "grant": True, **reason},
                  headers=admin))  # fmt: skip
    agent = sign_in(client, monkeypatch, "user@example.com")
    first = ok(client.post(f"{API}/admin/auth/totp/enroll", headers=agent))["secret"]
    ok(client.post(f"{API}/admin/auth/totp", json={"code": totp.code_at(first, int(time.time() // 30))},
                   headers=agent))  # fmt: skip
    url = f"{API}/admin/users/{person}/second-step-reset"
    assert client.post(url, json=reason, headers=agent).status_code == 403
    refused(client.post(f"{API}/admin/users/{uid(client, admin)}/second-step-reset", json=reason, headers=admin),
            403, "notYourself")  # fmt: skip
    ok(client.post(url, json=reason, headers=admin))
    assert client.get(f"{API}/admin/me", headers=agent).status_code == 401
    assert count(s.StaffTotp) == 0 and count(m.AuditLog, m.AuditLog.action == "totp_reset") == 1
    ok(client.post(url, json=reason, headers=admin))  # nothing enrolled: still ends the sessions
    agent = sign_in(client, monkeypatch, "user@example.com")
    assert ok(client.post(f"{API}/admin/auth/totp/enroll", headers=agent))["secret"] != first


def test_staff_cancel_only_their_own_deletion_requests(client, admin, user):
    person, reason = uid(client, user), {"reason": "asked by email"}
    cancel = f"{API}/admin/users/{person}/delete/cancel"
    refused(client.post(cancel, json=reason, headers=admin), 409, "notStaffRequest")
    ok(client.post(f"{API}/me/delete", headers=user), 202)
    refused(client.post(cancel, json=reason, headers=admin), 409, "notStaffRequest")
    ok(client.post(f"{API}/admin/users/{person}/delete", json=reason, headers=admin), 202)  # does not take it over
    refused(client.post(cancel, json=reason, headers=admin), 409, "notStaffRequest")
    assert client.delete(f"{API}/me/delete", headers=user).status_code == 204
    ok(client.post(f"{API}/admin/users/{person}/delete", json=reason, headers=admin), 202)
    ok(client.post(f"{API}/me/delete", headers=user), 202)  # the person asks too: now it is theirs
    refused(client.post(cancel, json=reason, headers=admin), 409, "notStaffRequest")
    client.delete(f"{API}/me/delete", headers=user)
    ok(client.post(f"{API}/admin/users/{person}/delete", json=reason, headers=admin), 202)
    ok(client.post(cancel, json=reason, headers=admin))
    assert "deletionCancelledByStaff" in client.get(f"{API}/notifications", headers=user).text


def test_nobody_handles_their_own_ticket_or_grievance(client, admin):
    body = {"category": "grievance", "subject": "Mine", "body": "My own."}
    ticket = ok(client.post(f"{API}/tickets", json=body, headers=admin), 201)
    base = f"{API}/admin/tickets/{ticket['id']}"
    refused(client.post(f"{base}/messages", json={"body": "ok"}, headers=admin), 403, "notYourself")
    refused(client.post(f"{base}/status", json={"status": "closed"}, headers=admin), 403, "notYourself")
    row = ok(client.get(f"{API}/admin/grievances", headers=admin))["items"][0]
    refused(client.post(f"{API}/admin/grievances/{row['id']}", json={"status": "acknowledged"}, headers=admin),
            403, "notYourself")  # fmt: skip


def test_grievances_list_unresolved_oldest_first_in_pages(client, admin):
    ids = [ok(client.post(f"{API}/admin/grievances", json={"source": "letter", "summary": f"case {i}"},
                          headers=admin), 201)["id"] for i in range(3)]  # fmt: skip
    ok(client.post(f"{API}/admin/grievances/{ids[0]}", json={"status": "resolved", "note": "done"}, headers=admin))
    page = ok(client.get(f"{API}/admin/grievances", params={"limit": 2}, headers=admin))
    assert [g["id"] for g in page["items"]] == ids[1:] and page["total"] == 3
    rest = ok(client.get(f"{API}/admin/grievances", params={"limit": 2, "offset": 2}, headers=admin))
    assert [g["id"] for g in rest["items"]] == ids[:1]
    with db.session() as session:
        privacy.purge(session, db.now() + timedelta(days=config.get_settings().grievance_retention_days + 1))
    assert count(s.Grievance) == 2  # only the resolved one is old enough to go


def test_tickets_close_when_idle_or_the_account_goes(client, admin, user):
    body = {"category": "other", "subject": "Hello", "body": "A question."}
    answered = ok(client.post(f"{API}/tickets", json=body, headers=user), 201)["id"]
    ok(client.post(f"{API}/tickets", json=body, headers=user), 201)
    ok(client.post(f"{API}/admin/tickets/{answered}/messages", json={"body": "Hi"}, headers=admin), 201)
    with db.session() as session:
        privacy.purge(session, db.now() + timedelta(days=config.get_settings().ticket_idle_days + 1))
    assert count(s.Ticket, s.Ticket.status == "closed") == 1 and count(s.Ticket, s.Ticket.status == "open") == 1
    person = uid(client, user)
    with db.session() as session:
        privacy.delete_account(session, session.get(db.User, person))
    assert count(s.Ticket, s.Ticket.status == "closed") == 2


def test_reads_and_breach_changes_are_audited(client, admin):
    for path in ("reconciliation", "astrologers", "payouts", "audit"):
        ok(client.get(f"{API}/admin/{path}", headers=admin))
    with db.session() as session:
        actions = set(session.scalars(select(m.AuditLog.action)))
    assert {"money_read", "astrologers_read", "payouts_read", "audit_read"} <= actions
    body = {"detected_at": "2026-12-20T10:00:00Z", "summary": "A test entry."}
    row = ok(client.post(f"{API}/admin/breaches", json=body, headers=admin), 201)
    change = {"actions": "secret words", "status": "closed", "board_notified_at": "2026-12-21T10:00:00Z"}
    ok(client.post(f"{API}/admin/breaches/{row['id']}", json=change, headers=admin))
    with db.session() as session:
        entry = session.scalar(select(m.AuditLog).where(m.AuditLog.action == "breach_update"))
    before, after = json.loads(entry.before), json.loads(entry.after)
    assert (before["status"], after["status"]) == ("open", "closed") and after["board_notified_at"]
    assert not before["actions_written"] and after["actions_written"] and "secret" not in entry.after
