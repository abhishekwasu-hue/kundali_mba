# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""Defects of docs/review/independent2/security/REPORT.md (SECURITY2-1..9)."""

import json
import re
import shutil
import socket
import subprocess
import threading
import time as clock_time
from datetime import date, time, timedelta
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from sqlalchemy import func, select

from backend.app import db, main, otp, privacy, service
from backend.app.db import MuhurtaSearch, OtpCode
from backend.app.money import events, gateway
from backend.app.money import models as m
from backend.app.schemas import KundliRequest
from backend.app.security import decrypt
from backend.narrator.llm import payload
from backend.narrator.redact import Private, redact
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    client,
    recharge,
    row,
    sign_in,
    user,
)

ROOT = Path(__file__).resolve().parents[2]
API = "/api/v1"
BIRTH = {"birth_date": "1990-08-15", "birth_time": "10:30", "place_name": "Pune, Maharashtra", "latitude": 18.5204,
         "longitude": 73.8567}  # fmt: skip


# -- SECURITY2-1, 5: nginx -----------------------------------------------------------------------------------


class _Upstream(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("content-length", 0)))
        self.send_response(201)
        self.send_header("content-length", "0")
        self.end_headers()

    do_GET = do_POST

    def log_message(self, *args):
        pass


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def nginx(tmp_path):
    """The shared-mode server block in a real nginx, in front of a stand-in for the API."""
    if not shutil.which("nginx"):
        pytest.skip("nginx is not installed")
    upstream = ThreadingHTTPServer(("127.0.0.1", 0), _Upstream)
    threading.Thread(target=upstream.serve_forever, daemon=True).start()
    port, address = _free_port(), f"127.0.0.1:{upstream.server_address[1]}"
    server = (ROOT / "deploy/nginx/shared.conf.template").read_text(encoding="utf-8")
    for old, new in (("kundli-shared-api:8000", address), ("kundli-shared-web:80", address), ("${DOMAIN}", "x"),
                     ("${EDGE_KEY}", "k"), ("listen 80;", f"listen 127.0.0.1:{port};"),
                     ("/var/log/nginx/", f"{tmp_path}/"),
                     ("/etc/nginx/kundli/locations.inc", str(ROOT / "deploy/nginx/locations.inc"))):  # fmt: skip
        server = server.replace(old, new)
    temps = "".join(f"{n}_temp_path {tmp_path}/{n}; " for n in ("client_body", "proxy", "fastcgi", "uwsgi", "scgi"))
    conf = tmp_path / "nginx.conf"
    conf.write_text(f"user root; pid {tmp_path}/pid; error_log {tmp_path}/main.log; daemon off; events {{}}\n"
                    f"http {{ {temps}\n{server}\n}}\n", encoding="utf-8")  # fmt: skip
    process = subprocess.Popen(["nginx", "-c", str(conf), "-p", str(tmp_path)])

    def send(method: str, path: str, size: int = 0) -> int:
        connection = HTTPConnection("127.0.0.1", port, timeout=10)
        connection.request(method, path, body=b"x" * size, headers={"x-edge-key": "k"})
        status = connection.getresponse().status
        connection.close()
        return status

    for _ in range(50):
        try:
            send("GET", "/api/health")
            break
        except OSError:
            clock_time.sleep(0.1)
    yield send, tmp_path
    process.terminate()
    process.wait(10)
    upstream.shutdown()


def test_only_the_upload_route_takes_a_large_body(nginx):  # SECURITY2-1
    send, _ = nginx
    plan = f"{API}/vastu/properties/abc/plans/0/image"
    assert main.UPLOAD_PATH.fullmatch(plan)
    assert send("POST", plan, 300_000) == 201
    assert send("POST", plan, 5 * 1024 * 1024) == 201
    assert send("POST", plan, 7 * 1024 * 1024) == 413
    assert send("POST", f"{API}/vastu/properties/abc/plans/0", 100_000) == 413
    assert send("POST", f"{API}/profiles", 100_000) == 413
    assert send("POST", f"{API}/uploads", 5 * 1024 * 1024) == 201
    assert send("POST", f"{API}/uploads", 7 * 1024 * 1024) == 413
    assert send("POST", f"{API}/uploads/reading", 100_000) == 413


def test_the_error_log_holds_no_query_string(nginx):  # SECURITY2-5
    send, folder = nginx
    statuses = {send("GET", f"{API}/kundli/a/pdf?key=SECRETKEY") for _ in range(80)}
    assert 503 in statuses  # the rate limit was passed
    logs = "".join(p.read_text(encoding="utf-8") for p in folder.glob("*.log"))
    assert "SECRETKEY" not in logs and "/kundli/a/pdf" in logs


def test_both_nginx_servers_write_only_critical_errors():  # SECURITY2-5
    for name in ("proxy.conf.template", "shared.conf.template"):
        text = (ROOT / "deploy/nginx" / name).read_text(encoding="utf-8")
        assert text.count("error_log /var/log/nginx/error.log crit;") == text.count("server_name ${DOMAIN};")


# -- SECURITY2-2: what the model is sent ----------------------------------------------------------------------


def test_names_birth_and_contact_details_are_not_sent():
    data = KundliRequest(
        name="Deshpande Rohan", lang="en", consent_age=True, consent_storage=True, birth=BIRTH,
        karma={"job_title": "Engineer, call +91 98765 43210", "goals": ["goal_career", "mail rohan.d@example.com"],
               "responsibilities": "I am Rohan Deshpande, born 15-08-1990 10:30 in Pune",
               "other_activities": ["Rohan Deshpande at rohan@okaxis"], "goals_text": "९८७६५४३२१० or (022) 2345.6789"},
        questions=[{"text": "माझं नाव रोहन देशपांडे, जन्म १५ ऑगस्ट १९९० सकाळी १०.३० वाजता पुणे येथे. बढती मिळेल का?"},
                   {"text": "Born on 15th August at 10.30 am, will March 2028 be better?"}],
    )  # fmt: skip
    chart, transits, report = service.compute(data.birth, date(2026, 12, 25))
    person = service.person_of(data)
    person.private_places += ("पुणे",)
    sent = payload(chart, transits, report, person)
    words = json.dumps({"person": sent["person"], "questions": sent["questions"]}, ensure_ascii=False)
    for secret in ("Rohan", "Deshpande", "रोहन", "देशपांडे", "1990", "१९९०", "10:30", "१०.३०", "10.30", "15th", "Pune",
                   "पुणे", "98765", "९८७६५", "2345", "example.com", "okaxis"):  # fmt: skip
        assert secret not in words, secret
    assert sent["person"]["first_name"] == "[[name]]" and sent["person"]["goals"][0] == "goal_career"
    assert "private_name" not in sent["person"] and "March 2028" in words and "बढती मिळेल का" in words


def test_ordinary_questions_are_left_alone():
    private = Private("Asha Kale", ("Pune", "पुणे"), date(1989, 3, 23), time(7, 45))
    for text in ("Will I be promoted in March 2028 or 15 months from now?", "माझ्या करिअरमध्ये २०२७ साली पण काय होईल?",
                 "Should I buy 2 houses between 2026-2030 with 45 lakh?", ""):  # fmt: skip
        assert redact(text, private) == text


# -- SECURITY2-4: retention -----------------------------------------------------------------------------------


def test_gateway_events_keys_and_codes_do_not_stay_for_ever(client, user):
    assert recharge(client, user, 20000)
    body = json.dumps({"event": "payment.captured", "payload": {"payment": {"entity": {
        "id": "pay_ret1", "order_id": "order_unknown", "amount": 100, "currency": "INR",
        "email": "rohan@example.com", "contact": "+919800000001", "vpa": "rohan@okaxis"}}}}).encode()  # fmt: skip
    g = gateway.get_gateway()
    headers = {"x-razorpay-signature": g.sign(body), "x-razorpay-event-id": "ret1"}
    with db.session() as s:
        otp.issue(s, "f" * 64)
        events.receive(s, "razorpay", g.parse_webhook(headers, body), body)
        kept = decrypt(s.scalar(select(m.WebhookEvent.raw_enc).where(m.WebhookEvent.event_id == "ret1")))
        assert "pay_ret1" in kept and not re.search("rohan|9800000001", kept)

        def count(model):
            return s.scalar(select(func.count()).select_from(model))

        money = {model: count(model) for model in (m.Invoice, m.LedgerEntry, m.Payment)}
        assert all(money.values()) and count(m.IdempotencyKey)
        seen = count(m.WebhookEvent)
        privacy.purge(s, db.now() + timedelta(days=20))
        assert count(OtpCode) == 0 and count(m.IdempotencyKey)
        assert s.scalar(select(m.WebhookEvent.raw_enc).where(m.WebhookEvent.event_id == "ret1"))
        privacy.purge(s, db.now() + timedelta(days=400))
        s.expire_all()
        assert count(m.IdempotencyKey) == 0 and count(m.WebhookEvent) == seen
        assert set(s.scalars(select(m.WebhookEvent.raw_enc))) == {""}
        assert {model: count(model) for model in money} == money
        assert events.receive(s, "razorpay", g.parse_webhook(headers, body), body) is False  # still recognised


# -- SECURITY2-6 ----------------------------------------------------------------------------------------------


def test_a_muhurta_search_without_storage_consent_is_not_kept(client, user):
    body = {"kind": "griha_pravesh", "from": "2026-12-26", "to": "2027-01-20",
            "place": {"name": "Pune", "latitude": 18.52, "longitude": 73.85}}  # fmt: skip
    reply = client.post(f"{API}/muhurta", json=body, headers=user)
    assert reply.status_code == 200 and reply.json()["id"] is None
    with db.session() as s:
        assert s.scalar(select(func.count()).select_from(MuhurtaSearch)) == 0


# -- SECURITY2-7, 8, 9 ----------------------------------------------------------------------------------------


def test_the_file_with_the_edge_key_is_private():
    script = (ROOT / "deploy/setup_shared.sh").read_text(encoding="utf-8")
    assert 'chmod 600 "$new"' in script and '(umask 077 && cat >"$new")' in script
    assert 'chown "$caddy_uid" "$new"' in script and "chmod 644" not in script


@pytest.mark.parametrize("lang, words", [("en", ("Vastu", "Anthropic")), ("mr", ("वास्तू", "Anthropic")),
                                         ("hi", ("वास्तु", "Anthropic"))])  # fmt: skip
def test_the_privacy_texts_name_vastu_and_the_ai_service(client, lang, words):
    page = client.get(f"{API}/legal/privacy", params={"lang": lang}).text
    strings = json.loads((ROOT / f"backend/i18n/{lang}.json").read_text(encoding="utf-8"))
    for word in words:
        assert word in page and word in strings["privacyBody"]
    assert "{webhook_days}" not in page


def test_staff_lists_are_at_most_100_and_paged(client, user, admin):
    for _ in range(3):
        recharge(client, user, 20000)
    who = client.get(f"{API}/me", headers=user).json()["id"]
    for path, params in (("money/payments", {}), ("money/invoices", {}), ("money/ledger", {"user_id": who}),
                         ("audit", {}), ("money/refunds", {})):  # fmt: skip
        url = f"{API}/admin/{path}"
        assert client.get(url, params=params | {"limit": 101}, headers=admin).status_code == 422
        whole = client.get(url, params=params, headers=admin).json()["items"]
        first = client.get(url, params=params | {"limit": 2}, headers=admin).json()
        if len(whole) <= 2:
            assert first["next_cursor"] is None
            continue
        rest = client.get(url, params=params | {"limit": 100, "cursor": first["next_cursor"]}, headers=admin).json()
        if path != "audit":  # reading the audit log adds to it
            assert first["items"] + rest["items"] == whole
