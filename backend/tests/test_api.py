"""API tests on SQLite with the rules narrator (no network, no LLM)."""

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert, select

from backend import i18n
from backend.app import config, db, gazetteer, routes, security, service
from backend.app.main import create_app
from backend.app.pdf import pdf_filename, render_html

BODY = {
    "name": "स्नेहा पाटील", "lang": "mr", "consent_age": True, "consent_storage": True,
    "birth": {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "पुणे", "latitude": 18.52,
              "longitude": 73.86},
    "questions": [{"category": "career", "text": "कामात प्रगतीसाठी मी काय करावे?"}],
}  # fmt: skip


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("RUN_WORKER_IN_API", "false")
    monkeypatch.setenv("ADMIN_EMAILS", "owner@example.com")
    monkeypatch.setenv("STAFF_TOTP", "0")  # the second step has its own tests
    config.get_settings.cache_clear()
    security.limiter.clear()
    factory = db.init_engine(f"sqlite:///{tmp_path}/test.db")
    db.Base.metadata.create_all(factory.kw["bind"])
    with TestClient(create_app()) as test_client:
        yield test_client
    config.get_settings.cache_clear()


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def guest(client) -> dict:
    return auth(client.post("/api/v1/auth/guest").json()["token"])


def work() -> bool:
    with db.session() as s:
        return service.run_one_job(s)


def sign_in(client, monkeypatch, email, headers=None) -> dict:
    sent = []
    sender = type("Sender", (), {"send": lambda self, address, code: sent.append(code)})
    monkeypatch.setattr(routes, "get_sender", sender)
    assert client.post("/api/v1/auth/otp/request", json={"email": email}).status_code == 202
    wrong = "000000" if sent[0] != "000000" else "111111"
    assert client.post("/api/v1/auth/otp/verify", json={"email": email, "code": wrong}).status_code == 400
    reply = client.post("/api/v1/auth/otp/verify", json={"email": email, "code": sent[0]}, headers=headers or {})
    return auth(reply.json()["token"])


def test_kundli_part1_at_once_then_analysis(client):
    me = guest(client)
    created = client.post("/api/v1/kundli", json=BODY, headers=me)
    assert created.status_code == 202
    url = f"/api/v1/kundli/{created.json()['id']}"
    before = client.get(url, headers=me).json()
    assert before["status"] == "queued" and before["sections"] is None
    assert before["part1"]["sav"]["total"] == 337
    assert work() and not work()
    after = client.get(url, headers=me).json()
    assert after["status"] == "ready"
    assert {s["id"] for s in after["sections"]} >= {"career", "question_1", "plan_12m", "closing"}


def test_birth_details_and_questions_are_encrypted(client, tmp_path):
    client.post("/api/v1/kundli", json=BODY, headers=guest(client))
    raw = (tmp_path / "test.db").read_bytes()
    for secret in ("1989-03-23", "स्नेहा", "प्रगतीसाठी"):
        assert secret.encode() not in raw


def test_other_users_cannot_read_and_delete_removes_everything(client):
    me = guest(client)
    kundli = client.post("/api/v1/kundli", json=BODY, headers=me).json()["id"]
    assert client.get(f"/api/v1/kundli/{kundli}", headers=guest(client)).status_code == 404
    assert client.get(f"/api/v1/kundli/{kundli}").status_code == 401
    assert client.delete("/api/v1/me/data", headers=me).json() == {"deleted": True, "kundlis": 1}
    assert client.get(f"/api/v1/kundli/{kundli}", headers=me).status_code == 401
    with db.session() as s:
        assert not s.scalars(select(db.Kundli)).all() and not s.scalars(select(db.Job)).all()


def test_guest_data_is_purged_after_retention(client):
    client.post("/api/v1/kundli", json=BODY, headers=guest(client))
    with db.session() as s:
        assert service.purge_expired(s, db.now() + timedelta(days=6)) == 0
        assert service.purge_expired(s, db.now() + timedelta(days=8)) == 1


def test_sign_in_keeps_guest_kundli_and_admin_is_restricted(client, monkeypatch):
    me = guest(client)
    client.post("/api/v1/kundli", json=BODY, headers=me)
    owner = sign_in(client, monkeypatch, "owner@example.com", me)
    assert len(client.get("/api/v1/kundli", headers=owner).json()["kundlis"]) == 1
    with db.session() as s:
        assert service.purge_expired(s, db.now() + timedelta(days=30)) == 0
    work()
    stats = client.get("/api/v1/admin/stats", headers=owner).json()
    assert stats["reports"] == {"ready": 1} and stats["total_cost_inr"] == 0
    assert client.get("/api/v1/admin/stats", headers=guest(client)).status_code == 403


def test_failed_narration_keeps_part1_and_retries(client, monkeypatch):
    me = guest(client)
    kundli = client.post("/api/v1/kundli", json=BODY, headers=me).json()["id"]

    def broken(*args, **kwargs):
        raise RuntimeError("no report")

    monkeypatch.setattr(service.RulesNarrator, "narrate", broken)
    assert work()
    document = client.get(f"/api/v1/kundli/{kundli}", headers=me).json()
    assert document["status"] == "delayed" and document["part1"] and document["sections"] is None
    assert not work()  # not due yet
    with db.session() as s:
        assert s.scalars(select(db.Job)).one().run_after > db.now()


def test_input_errors_are_message_codes(client):
    me = guest(client)
    early = BODY | {"birth": BODY["birth"] | {"birth_date": "1700-01-01"}}
    assert client.post("/api/v1/kundli", json=early, headers=me).json() == {"detail": "date_out_of_range"}
    assert client.post("/api/v1/kundli", json=BODY | {"consent_age": False}, headers=me).status_code == 422
    impossible = BODY | {"birth": BODY["birth"] | {"birth_date": "1990-02-29"}}
    assert client.post("/api/v1/kundli", json=impossible, headers=me).status_code == 422
    assert client.post("/api/v1/kundli", content=b"x" * 40_000, headers=me).status_code == 413


def test_rate_limit_and_headers(client):
    replies = [client.post("/api/v1/kundli", json=BODY, headers=guest(client)).status_code for _ in range(11)]
    assert replies[:10] == [202] * 10 and replies[10] == 429
    assert client.get("/api/health").headers["x-content-type-options"] == "nosniff"


def test_preview_panchang_privacy(client):
    preview = client.post("/api/v1/charts/preview", json={"birth": BODY["birth"]}).json()
    assert preview["near_border"] and preview["timezone"] == "Asia/Kolkata"
    assert client.get("/api/v1/panchang/today?lang=hi").json()["tithi"]
    body = client.get("/api/v1/privacy?lang=en").json()["body"]
    assert "{email}" not in body and "privacy@example.com" in body


def test_place_search_in_both_scripts(client):
    with db.session() as s:
        s.execute(insert(db.Place), [{"id": 1, "name": "Pune", "name_mr": "पुणे", "country": "IN",
                                      "latitude": 18.52, "longitude": 73.86, "population": 3000000}])  # fmt: skip
        s.execute(insert(db.PlaceName), [{"name_norm": n, "place_id": 1} for n in ("pune", "पुणे")])
        s.commit()
    for q in ("pun", "पुण"):
        found = client.post(f"/api/v1/places/search?q={q}&lang=mr").json()["results"]
        assert found[0]["name"] == "पुणे" and found[0]["timezone"] == "Asia/Kolkata"
    assert gazetteer.transliterate("बारामती") == "baramati"


def test_pdf_html_and_filename(client):
    me = guest(client)
    kundli = client.post("/api/v1/kundli", json=BODY, headers=me).json()["id"]
    work()
    document = client.get(f"/api/v1/kundli/{kundli}", headers=me).json()
    html = render_html(document, "mr", "dark")
    assert "#0F1226" in html and "—" not in html and "–" not in html
    assert pdf_filename("स्नेहा पाटील", "mr") == "Sneha_Patil_Kundli_mr.pdf"
    assert pdf_filename('a"/../b', "en") == "a_b_Kundli_en.pdf"


def test_download_key_is_limited_to_one_kundli():
    key = security.make_download_key("abc")
    assert security.check_download_key(key, "abc")
    assert not security.check_download_key(key, "abd")
    assert not security.check_download_key(security.make_download_key("abc", -1), "abc")
    assert not security.check_download_key("junk", "abc")


@pytest.mark.parametrize("day", ["1700-01-01", "1849-12-31", "2150-01-01", "2300-05-05"])
def test_dates_outside_the_range_get_the_translatable_code(client, day):
    birth = {**BODY["birth"], "birth_date": day}
    me = guest(client)
    for reply in (
        client.post("/api/v1/charts/preview", json={"birth": birth}),
        client.post("/api/v1/kundli", json={**BODY, "birth": birth}, headers=me),
    ):
        assert (reply.status_code, reply.json()["detail"]) == (422, "date_out_of_range")
    for lang in ("mr", "hi", "en"):
        assert i18n.t("date_out_of_range", lang) != "date_out_of_range"


def test_income_plan_is_arithmetic_on_the_user_numbers(client):
    body = {
        "capital": 100000, "monthly_return": 0.02, "reinvest_share": 0.5, "months": 3, "start": "2027-01-01",
        "scenarios": [{"start": "2027-02-01", "end": "2027-03-01", "monthly_return": -0.01}],
    }  # fmt: skip
    plan = client.post("/api/v1/career/income-plan", json=body)
    assert plan.status_code == 200
    data = plan.json()
    assert data["is_prediction"] is False and data["basis"] == "user_numbers"
    assert [m["monthly_return"] for m in data["months"]] == [0.02, -0.01, 0.02]
    assert data["months"][0]["closing"] == 101000 and data["months"][1]["closing"] == 99990
    backwards = {"start": "2027-03-01", "end": "2027-02-01", "monthly_return": 0.01}
    for bad in ({"capital": -1}, {"monthly_return": 2}, {"months": 1000}, {"reinvest_share": "x"},
                {"start": "9999-12-01"}, {"scenarios": [backwards]}):
        assert client.post("/api/v1/career/income-plan", json={**body, **bad}).status_code == 422


def test_place_search_names_district_state_and_country_in_the_readers_language(client):
    base = {"country": "IN", "state": "Maharashtra", "district": "Pune", "latitude": 18.52, "longitude": 73.86}
    with db.session() as s:
        pune = {"id": 1, "name": "Pune", "name_mr": "पुणे", "population": 3000000}
        baramati = {"id": 2, "name": "Baramati", "name_mr": "बारामती", "population": 50000}
        s.execute(insert(db.Place), [base | pune, base | baramati])
        names = [("pune", 1), ("baramati", 2)]
        s.execute(insert(db.PlaceName), [{"name_norm": n, "place_id": i} for n, i in names])
        s.commit()
    found = client.post("/api/v1/places/search?q=bara&lang=mr").json()["results"][0]
    assert (found["district_local"], found["state_local"], found["country_local"]) == ("पुणे", "महाराष्ट्र", "भारत")
    # the stored names are unchanged, and English asks for nothing more
    assert found["district"] == "Pune" and found["state"] == "Maharashtra"
    assert "state_local" not in client.post("/api/v1/places/search?q=bara&lang=en").json()["results"][0]
