"""Regression tests for the independent review of 24-12-2026: SEC-01, SEC-02, RPT-08 and UI-02."""

import threading
import time
from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend import i18n
from backend.app import accounts, config, db, free, heavy, routes, site
from backend.tests.test_free import PERSON, client, flag, profile, user  # noqa: F401 - `client` is a fixture

API = "/api/v1"
KUNDLI = {"name": "Asha", "lang": "en", "consent_age": True, "consent_storage": True,
          "birth": PERSON["birth"]}  # fmt: skip


def uid(client, headers) -> str:  # noqa: F811
    return client.get(f"{API}/me", headers=headers).json()["id"]


def test_sec01_parallel_pdf_requests_are_turned_away_and_the_api_stays_up(client, monkeypatch):  # noqa: F811
    me = user(client)
    url = f"{API}/kundli/{client.post(f'{API}/kundli', json=KUNDLI, headers=me).json()['id']}/pdf"
    release, started, statuses = threading.Event(), threading.Semaphore(0), []

    def slow(*args):
        started.release()
        release.wait(10)
        return b"%PDF-test"

    monkeypatch.setattr(routes, "render_pdf", slow)
    running = [threading.Thread(target=lambda: statuses.append(client.get(url, headers=me).status_code))
               for _ in range(2)]  # fmt: skip
    for thread in running:
        thread.start()
    try:
        assert started.acquire(timeout=5) and started.acquire(timeout=5)
        others = [client.get(url, headers=me) for _ in range(5)]
        assert {(r.status_code, r.json()["detail"]) for r in others} == {(429, "rateLimited")}
        assert client.get(f"{API}/meta").status_code == 200
    finally:
        release.set()
        for thread in running:
            thread.join(5)
    assert statuses == [200, 200]


def test_sec01_pdf_hourly_limit_and_full_queue(client, monkeypatch):  # noqa: F811
    monkeypatch.setenv("PDF_LIMIT_PER_HOUR", "2")
    config.get_settings.cache_clear()
    monkeypatch.setattr(routes, "render_pdf", lambda *args: b"%PDF-test")
    me = user(client)
    url = f"{API}/kundli/{client.post(f'{API}/kundli', json=KUNDLI, headers=me).json()['id']}/pdf"
    full = [heavy.render(f"other{n}") for n in range(config.get_settings().pdf_workers + heavy.RENDER_QUEUE)]
    for held in full:
        held.__enter__()
    try:
        busy = client.get(url, headers=me)
        assert (busy.status_code, busy.json()["detail"]) == (503, "busy")
    finally:
        for held in full:
            held.__exit__(None, None, None)
    assert [client.get(url, headers=me).status_code for _ in range(3)] == [200, 200, 429]  # busy was not counted


def test_sec01_matching_pdf_and_report_calculations_have_a_cap(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(heavy, "CALC_WAIT_SECONDS", 0.05)
    me = user(client)
    made = client.post(f"{API}/matching", json={"a": {"profile_id": profile(client, me)}, "b": PERSON}, headers=me)
    mine = uid(client, me)
    with heavy.render(mine), heavy.render(mine):
        assert client.get(f"{API}/matching/{made.json()['id']}/pdf", headers=me).status_code == 429
    held = [heavy.calculation() for _ in range(heavy.CALCS_AT_ONCE)]
    for gate in held:
        gate.__enter__()
    try:
        reply = client.post(f"{API}/kundli", json=KUNDLI, headers=me)
        assert (reply.status_code, reply.json()["detail"]) == (503, "busy")
    finally:
        for gate in held:
            gate.__exit__(None, None, None)
    assert client.post(f"{API}/kundli", json=KUNDLI, headers=me).status_code == 202


def test_sec02_a_stranger_cannot_lock_the_owner_out(client, monkeypatch):  # noqa: F811
    sent = []
    sender = type("Sender", (), {"send": lambda self, address, code: sent.append(code)})
    monkeypatch.setattr(routes, "get_sender", sender)
    address = "owner@example.org"
    stranger = TestClient(client.app, client=("10.0.0.9", 1234))
    assert client.post(f"{API}/auth/otp/request", json={"email": address}).status_code == 202
    wrong = "000000" if sent[0] != "000000" else "111111"
    replies = [stranger.post(f"{API}/auth/otp/verify", json={"email": address, "code": wrong}).status_code
               for _ in range(12)]  # fmt: skip
    assert replies == [400] * 10 + [429] * 2  # the stranger is limited
    # even the right code is of no use to an address that has spent its tries
    assert stranger.post(f"{API}/auth/otp/verify", json={"email": address, "code": sent[0]}).status_code == 429
    assert client.post(f"{API}/auth/otp/verify", json={"email": address, "code": sent[0]}).status_code == 200


def test_sec02_one_code_survives_only_so_many_addresses(client, monkeypatch):  # noqa: F811
    sent = []
    sender = type("Sender", (), {"send": lambda self, address, code: sent.append(code)})
    monkeypatch.setattr(routes, "get_sender", sender)
    address = "second@example.org"
    client.post(f"{API}/auth/otp/request", json={"email": address})
    wrong = "000000" if sent[0] != "000000" else "111111"
    for n in range(4):  # 4 addresses x 5 tries = the 20 a code survives
        other = TestClient(client.app, client=(f"10.0.1.{n}", 1234))
        for _ in range(5):
            assert other.post(f"{API}/auth/otp/verify", json={"email": address, "code": wrong}).status_code == 400
    assert client.post(f"{API}/auth/otp/verify", json={"email": address, "code": sent[0]}).status_code == 400


def _before_sunrise(monkeypatch) -> date:
    # 04:30 IST on 24 December 2026, a Thursday; the Sun rises in Pune after 7
    monkeypatch.setattr(routes, "now", lambda: datetime(2026, 12, 23, 23, 0))
    monkeypatch.setattr(site, "today_ist", lambda: date(2026, 12, 24))
    return date(2026, 12, 24)


def test_rpt08_today_card_before_sunrise_agrees_with_the_full_page(client, monkeypatch):  # noqa: F811
    day = _before_sunrise(monkeypatch)
    card = client.get(f"{API}/panchang/today?lang=en").json()
    full = client.get(f"{API}/panchang?date={day}&lang=en").json()["panchang"]
    assert card["date"] == i18n.fmt_date(day, "en") and card["vara"] == i18n.name("weekdays", "thursday", "en")
    assert full["vara"] == "thursday"
    tithi = full["tithi"][0]["number"]
    assert card["tithi"] == i18n.name("tithis", (tithi - 1) % 15 + 1 if tithi != 30 else 30, "en")
    assert card["nakshatra"] == i18n.name("nakshatras", full["nakshatra"][0]["id"], "en")
    assert card["sunrise"] == full["sunrise"][11:16]


def test_ui02_public_panchang_page_shows_the_weekday_of_its_date(client, monkeypatch):  # noqa: F811
    day = _before_sunrise(monkeypatch)
    with db.session() as s:
        for name in ("public_site", "panchang"):
            s.merge(db.FeatureFlag(name=name, enabled=True))
        s.commit()
    page = client.get("/mr/panchang")
    assert page.status_code == 200
    full = free.panchang_of(day, 18.52, 73.86, None)
    assert i18n.name("weekdays", "thursday", "mr") in page.text and i18n.fmt_date(day, "mr") in page.text
    assert i18n.name("nakshatras", full["nakshatra"][0]["id"], "mr") in page.text
    assert full["vara"] == "thursday"


# -- the verification review of the fixes ------------------------------------------------------------------


def test_kundlis_asked_for_together_wait_their_turn(client, monkeypatch):  # noqa: F811
    people = [user(client) for _ in range(6)]
    # admission only: SQLite, unlike the server's PostgreSQL, refuses writers that come together
    made = type("Made", (), {"id": "k", "status": "queued"})
    monkeypatch.setattr(routes.service, "create_kundli", lambda *args: made)
    monkeypatch.setattr(routes.notices, "record_kundli", lambda *args: None)
    held = [heavy.calculation() for _ in range(heavy.CALCS_AT_ONCE)]
    for gate in held:
        gate.__enter__()
    statuses = []
    running = [threading.Thread(target=lambda h=h: statuses.append(
        client.post(f"{API}/kundli", json=KUNDLI, headers=h).status_code)) for h in people]  # fmt: skip
    try:
        for thread in running:
            thread.start()
        deadline = time.monotonic() + 10
        while heavy._calc_waiting < 6 and time.monotonic() < deadline:
            time.sleep(0.01)
        assert heavy._calc_waiting == 6 and not statuses
    finally:
        for gate in held:
            gate.__exit__(None, None, None)
        for thread in running:
            thread.join(20)
    assert statuses == [202] * 6 and heavy._calc_waiting == 0


def test_the_wait_for_a_calculation_is_bounded(client, monkeypatch):  # noqa: F811
    me = user(client)
    held = [heavy.calculation() for _ in range(heavy.CALCS_AT_ONCE)]
    for gate in held:
        gate.__enter__()
    try:
        for waiters, wait in ((0, 30), (1, 0.05)):  # no room to wait; waited in vain
            monkeypatch.setattr(heavy, "CALC_WAITERS", waiters)
            monkeypatch.setattr(heavy, "CALC_WAIT_SECONDS", wait)
            began = time.monotonic()
            reply = client.post(f"{API}/kundli", json=KUNDLI, headers=me)
            assert (reply.status_code, reply.json()["detail"]) == (503, "busy")
            assert time.monotonic() - began < 5 and heavy._calc_waiting == 0
    finally:
        for gate in held:
            gate.__exit__(None, None, None)


@pytest.mark.parametrize(("path", "body", "module", "name"), [
    ("otp", {"email": "owner@example.org"}, routes, "get_sender"),
    ("phone", {"phone": "+919800000001"}, accounts, "get_sms_sender"),
])  # fmt: skip
def test_a_stranger_cannot_use_up_the_owners_codes(client, monkeypatch, path, body, module, name):  # noqa: F811
    flag("signin_phone", True)
    sent = []
    monkeypatch.setattr(module, name, type("Sender", (), {"send": lambda self, to, code: sent.append(code)}))

    def ask(address: str) -> int:
        other = TestClient(client.app, client=(address, 1234))
        return other.post(f"{API}/auth/{path}/request", json=body).status_code

    assert [ask("10.0.0.9") for _ in range(6)] == [202] * 3 + [429] * 3
    assert ask("10.0.0.1") == 202  # the owner, from elsewhere
    # bombing stays bounded however many addresses are used
    statuses = [ask(f"10.0.2.{n}") for n in range(30) for _ in range(3)]
    assert statuses.count(202) == config.get_settings().otp_identity_limit_per_hour - 4
    assert len(sent) == config.get_settings().otp_identity_limit_per_hour


def test_a_code_that_had_all_its_tries_stays_dead_beside_a_newer_one(client, monkeypatch):  # noqa: F811
    sent = []
    monkeypatch.setattr(routes, "get_sender",
                        type("Sender", (), {"send": lambda self, to, code: sent.append(code)}))  # fmt: skip
    body = {"email": "third@example.org"}
    client.post(f"{API}/auth/otp/request", json=body)
    wrong = "000000" if sent[0] != "000000" else "111111"
    for n in range(4):
        other = TestClient(client.app, client=(f"10.0.3.{n}", 1234))
        for _ in range(5):
            other.post(f"{API}/auth/otp/verify", json={**body, "code": wrong})
    with db.session() as s:
        dead = s.scalars(select(db.OtpCode)).one()
        identity, code_hash, expires = dead.email_hash, dead.code_hash, dead.expires_at
    client.post(f"{API}/auth/otp/request", json=body)
    with db.session() as s:  # the old one again, as if it had its last try after the new one was made
        s.add(db.OtpCode(email_hash=identity, code_hash=code_hash, expires_at=expires, attempts=20))
        s.commit()
    assert client.post(f"{API}/auth/otp/verify", json={**body, "code": sent[0]}).status_code == 400
    assert client.post(f"{API}/auth/otp/verify", json={**body, "code": sent[1]}).status_code == 200


def test_guests_of_one_address_cannot_fill_the_render_queue(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(routes, "render_pdf", lambda *args: b"%PDF-test")

    def pdf_from(address: str) -> int:
        there = TestClient(client.app, client=(address, 1234))
        me = user(there)
        made = there.post(f"{API}/kundli", json=KUNDLI, headers=me).json()["id"]
        return there.get(f"{API}/kundli/{made}/pdf", headers=me).status_code

    with heavy.render("g1", "10.0.0.9"), heavy.render("g1", "10.0.0.9"), heavy.render("g2", "10.0.0.9"):
        assert pdf_from("10.0.0.9") == 429
        assert pdf_from("10.0.0.1") == 200
    assert pdf_from("10.0.0.9") == 200 and not heavy._addresses and not heavy._renders


def test_a_refused_pdf_link_shows_a_page_in_the_readers_language(client):  # noqa: F811
    me = user(client)
    made = client.post(f"{API}/kundli", json=KUNDLI, headers=me).json()["id"]
    key = client.get(f"{API}/kundli/{made}/pdf-key", headers=me).json()["key"]
    browser = {"Accept": "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Language": "hi-IN,hi;q=0.9"}
    full = [heavy.render(f"other{n}") for n in range(config.get_settings().pdf_workers + heavy.RENDER_QUEUE)]
    for held in full:
        held.__enter__()
    try:
        url = f"{API}/kundli/{made}/pdf?key={key}"
        for extra, lang in (("&lang=mr", "mr"), ("", "hi")):
            page = client.get(url + extra, headers=browser)
            assert page.status_code == 503 and page.headers["content-type"].startswith("text/html")
            assert i18n.t("busy", lang) in page.text and f'<html lang="{lang}">' in page.text
        assert client.get(url, headers=me).json() == {"detail": "busy"}  # the app still reads the code
    finally:
        for held in full:
            held.__exit__(None, None, None)
    expired = client.get(f"{API}/kundli/{made}/pdf?key=old&lang=en", headers=browser)
    assert expired.status_code == 401 and i18n.t("linkExpired", "en") in expired.text
