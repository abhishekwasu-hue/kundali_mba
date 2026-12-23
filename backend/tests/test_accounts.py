"""Module A and the M1 part of H: sign-in, profiles, consents, export, deletion, devices and inbox (no network)."""

import base64
import io
import json
import logging
import time
import zipfile
from datetime import timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select

from backend.app import accounts, config, db, deps, notify, privacy, security, service
from backend.app.main import create_app
from backend.tools import gen_openapi

PHONE = "+919800000001"
BIRTH = {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "पुणे", "latitude": 18.52,
         "longitude": 73.86}  # fmt: skip
PROFILE = {"name": "स्नेहा पाटील", "birth": BIRTH}
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def jwks() -> str:
    numbers = KEY.public_key().public_numbers()
    return json.dumps({"keys": [{"kid": "k1", "n": b64(numbers.n.to_bytes(256, "big")),
                                 "e": b64(numbers.e.to_bytes(3, "big"))}]})  # fmt: skip


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RUN_WORKER_IN_API", "false")
    monkeypatch.setenv("ADMIN_EMAILS", "owner@example.com")
    monkeypatch.setenv("EXPORT_DIR", str(tmp_path / "exports"))
    for provider in ("GOOGLE", "APPLE"):
        monkeypatch.setenv(f"{provider}_CLIENT_IDS", "our-app")
        monkeypatch.setenv(f"{provider}_JWKS", jwks())
    config.get_settings.cache_clear()
    security.limiter.clear()
    factory = db.init_engine(f"sqlite:///{tmp_path}/test.db")
    db.Base.metadata.create_all(factory.kw["bind"])
    with db.session() as s:
        for name in ("signin_phone", "signin_google", "signin_apple", "push"):
            s.add(db.FeatureFlag(name=name, enabled=True))
        s.commit()
    with TestClient(create_app()) as test_client:
        yield test_client
    config.get_settings.cache_clear()


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def guest(client) -> dict:
    return auth(client.post("/api/v1/auth/guest").json()["token"])


def phone_sign_in(client, monkeypatch, phone=PHONE, headers=None, link=False):
    sent = []
    sender = type("Sender", (), {"send": lambda self, address, code: sent.append(code)})
    monkeypatch.setattr(accounts, "get_sms_sender", sender)
    assert client.post("/api/v1/auth/phone/request", json={"phone": phone}).status_code == 202
    return client.post("/api/v1/auth/phone/verify", json={"phone": phone, "code": sent[0], "link": link},
                       headers=headers or {})  # fmt: skip


def signed_in(client, monkeypatch, **kwargs) -> dict:
    return auth(phone_sign_in(client, monkeypatch, **kwargs).json()["token"])


def id_token(client, provider="google", **changes) -> dict:
    nonce = client.post("/api/v1/auth/nonce").json()["nonce"]
    claims = {"iss": "https://accounts.google.com" if provider == "google" else "https://appleid.apple.com",
              "aud": "our-app", "exp": time.time() + 600, "sub": "sub-1", "nonce": nonce,
              "email": "a@example.com", "email_verified": "true", **changes}  # fmt: skip
    head = b64(json.dumps({"alg": "RS256", "kid": "k1"}).encode())
    body = b64(json.dumps(claims).encode())
    signature = KEY.sign(f"{head}.{body}".encode(), padding.PKCS1v15(), hashes.SHA256())
    return {"id_token": f"{head}.{body}.{b64(signature)}", "nonce": nonce}


def test_phone_sign_in_keeps_guest_data_and_logs_nothing_secret(client, monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    me = guest(client)
    client.post("/api/v1/profiles", json=PROFILE, headers=me)
    client.post("/api/v1/me/consents", json={"purpose": "storage", "version": "1"}, headers=me)
    user = signed_in(client, monkeypatch, headers=me)
    assert client.get("/api/v1/me", headers=user).json()["phone"] == PHONE
    assert len(client.get("/api/v1/profiles", headers=user).json()["items"]) == 1
    assert len(client.get("/api/v1/me/consents", headers=user).json()["items"]) == 1
    assert PHONE not in caplog.text and user["Authorization"][7:] not in caplog.text


def test_wrong_codes_stop_after_five_attempts(client, monkeypatch):
    sent = []
    sender = type("Sender", (), {"send": lambda self, address, code: sent.append(code)})
    monkeypatch.setattr(accounts, "get_sms_sender", sender)
    client.post("/api/v1/auth/phone/request", json={"phone": PHONE})
    wrong = "000000" if sent[0] != "000000" else "111111"
    for _ in range(5):
        assert client.post("/api/v1/auth/phone/verify", json={"phone": PHONE, "code": wrong}).status_code == 400
    assert client.post("/api/v1/auth/phone/verify", json={"phone": PHONE, "code": sent[0]}).status_code == 400


def test_flags_off_answer_feature_off_and_meta_lists_them(client):
    with db.session() as s:
        s.get(db.FeatureFlag, "signin_google").enabled = False
        s.commit()
    reply = client.post("/api/v1/auth/google", json=id_token(client))
    assert (reply.status_code, reply.json()) == (404, {"detail": "featureOff"})
    features = client.get("/api/v1/meta").json()["features"]
    assert "accounts" in features and "signin_phone" in features and "signin_google" not in features


def test_google_and_apple_tokens_are_checked_and_join_on_verified_email(client):
    for bad in ({"aud": "someone-else"}, {"iss": "https://evil.example"}, {"exp": time.time() - 1}, {"nonce": "x"}):
        assert client.post("/api/v1/auth/google", json=id_token(client, **bad)).json() == {"detail": "badIdToken"}
    body = id_token(client)
    forged = body | {"id_token": body["id_token"][:-6] + "AAAAAA"}
    assert client.post("/api/v1/auth/google", json=forged).status_code == 401
    first = client.post("/api/v1/auth/google", json=body)
    assert first.status_code == 200
    assert client.post("/api/v1/auth/google", json=body).status_code == 401  # the nonce is used up
    second = client.post("/api/v1/auth/apple", json=id_token(client, "apple", sub="apple-sub"))
    one = client.get("/api/v1/me", headers=auth(first.json()["token"])).json()
    two = client.get("/api/v1/me", headers=auth(second.json()["token"])).json()
    assert one["id"] == two["id"] and two["google"] and two["apple"]
    unverified = client.post("/api/v1/auth/apple", json=id_token(client, "apple", sub="other", email_verified=False))
    assert client.get("/api/v1/me", headers=auth(unverified.json()["token"])).json()["id"] != one["id"]


def test_linking_is_explicit_and_refuses_a_number_in_use(client, monkeypatch):
    google = auth(client.post("/api/v1/auth/google", json=id_token(client)).json()["token"])
    linked = signed_in(client, monkeypatch, headers=google, link=True)
    me = client.get("/api/v1/me", headers=linked).json()
    assert me["phone"] == PHONE and me["google"]
    other = auth(client.post("/api/v1/auth/google", json=id_token(client, sub="s2", email="b@example.com"))
                 .json()["token"])  # fmt: skip
    assert phone_sign_in(client, monkeypatch, headers=other, link=True).json() == {"detail": "identityInUse"}
    assert phone_sign_in(client, monkeypatch, phone="+919800000009", headers=guest(client),
                         link=True).json() == {"detail": "signInFirst"}  # fmt: skip


def test_logout_revokes_every_token_and_staff_sessions_are_short(client, monkeypatch):
    user = signed_in(client, monkeypatch)
    again = signed_in(client, monkeypatch)
    assert client.post("/api/v1/auth/logout", headers=user).status_code == 204
    assert client.get("/api/v1/me", headers=again).status_code == 401
    fresh = signed_in(client, monkeypatch)
    later = time.time() + deps.STAFF_SECONDS + 60
    monkeypatch.setattr(deps.time, "time", lambda: later)
    assert client.get("/api/v1/me", headers=fresh).status_code == 200
    with db.session() as s:
        s.add(db.UserRole(user_id=s.scalars(select(db.User)).one().id, role="support"))
        s.commit()
    assert client.get("/api/v1/me", headers=fresh).status_code == 401


def test_profiles_need_permission_for_others_and_keep_history(client):
    me = guest(client)
    other = PROFILE | {"relation": "child"}
    assert client.post("/api/v1/profiles", json=other, headers=me).json() == {"detail": "needPermission"}
    pid = client.post("/api/v1/profiles", json=other | {"permission_confirmed": True}, headers=me).json()["id"]
    changed = other | {"birth": BIRTH | {"birth_time": "08:00"}, "daily_horoscope": True}
    assert client.put(f"/api/v1/profiles/{pid}", json=changed, headers=me).status_code == 200
    history = client.get(f"/api/v1/profiles/{pid}/history", headers=me).json()["items"]
    assert [h["birth"]["birth_time"] for h in history] == ["07:45:00"]
    assert client.patch("/api/v1/me", json={"horoscope_profile_id": pid, "lang": "mr", "age_confirmed": True},
                        headers=me).json()["age_confirmed"]  # fmt: skip
    stranger = guest(client)
    assert client.get(f"/api/v1/profiles/{pid}/history", headers=stranger).status_code == 404
    assert client.patch("/api/v1/me", json={"horoscope_profile_id": pid}, headers=stranger).status_code == 404
    assert client.delete(f"/api/v1/profiles/{pid}", headers=me).status_code == 204
    assert client.get("/api/v1/me", headers=me).json()["horoscope_profile_id"] is None


def test_consents_are_given_once_and_withdrawn(client):
    me = guest(client)
    for _ in range(2):
        client.post("/api/v1/me/consents", json={"purpose": "improve", "version": "1"}, headers=me)
    assert len(client.get("/api/v1/me/consents", headers=me).json()["items"]) == 1
    assert client.delete("/api/v1/me/consents/improve", headers=me).status_code == 204
    assert client.get("/api/v1/me/consents", headers=me).json()["items"][0]["withdrawn_at"]
    assert client.delete("/api/v1/me/consents/improve", headers=me).status_code == 404


def test_export_holds_the_data_and_is_encrypted_on_disk(client, monkeypatch, tmp_path):
    monkeypatch.setattr(privacy, "render_pdf", lambda *args: b"%PDF-test")
    user = signed_in(client, monkeypatch)
    client.post("/api/v1/profiles", json=PROFILE, headers=user)
    kundli = PROFILE | {"lang": "mr", "consent_age": True, "consent_storage": True}
    assert client.post("/api/v1/kundli", json=kundli, headers=user).status_code == 202
    job = client.post("/api/v1/me/export", headers=user).json()
    assert client.get(f"/api/v1/me/export/{job['id']}", headers=user).json()["status"] == "queued"
    with db.session() as s:
        service.run_one_job(s)
        assert privacy.run_one_export(s) and not privacy.run_one_export(s)
    stored = next((tmp_path / "exports").iterdir()).read_bytes()
    assert not stored.startswith(b"PK")
    reply = client.get(f"/api/v1/me/export/{job['id']}", headers=user)
    archive = zipfile.ZipFile(io.BytesIO(reply.content))
    data = json.loads(archive.read("data.json"))
    assert data["users"][0]["phone"] == PHONE and data["profiles"][0]["data"]["name"] == PROFILE["name"]
    assert any(name.endswith(".pdf") for name in archive.namelist())
    assert client.get(f"/api/v1/me/export/{job['id']}", headers=guest(client)).status_code == 404
    assert client.get("/api/v1/notifications", headers=user).json()["items"][0]["code"] == "exportReady"


def test_export_and_deletion_need_a_recent_sign_in(client, monkeypatch):
    user = signed_in(client, monkeypatch)
    later = time.time() + deps.RECENT_SECONDS + 60
    monkeypatch.setattr(deps.time, "time", lambda: later)
    for reply in (client.post("/api/v1/me/export", headers=user), client.post("/api/v1/me/delete", headers=user),
                  client.delete("/api/v1/me/data", headers=user)):  # fmt: skip
        assert (reply.status_code, reply.json()) == (403, {"detail": "recentSignInNeeded"})


def test_deletion_waits_for_the_cooling_off_and_then_removes_everything(client, monkeypatch):
    user = signed_in(client, monkeypatch)
    client.post("/api/v1/profiles", json=PROFILE, headers=user)
    client.post("/api/v1/me/consents", json={"purpose": "terms", "version": "1"}, headers=user)
    client.post("/api/v1/devices", json={"token": "device-token-1", "platform": "android"}, headers=user)
    assert client.post("/api/v1/me/delete", headers=user).status_code == 202
    assert client.delete("/api/v1/me/delete", headers=user).status_code == 204
    assert client.delete("/api/v1/me/data", headers=user).json()["deleted"] is False
    with db.session() as s:
        privacy.purge(s)
        assert s.scalars(select(db.User)).all()
        privacy.purge(s, db.now() + timedelta(days=8))
        for model in privacy.personal_models():
            rows = s.scalars(select(model)).all()
            assert len(rows) == (1 if model is db.Consent else 0), model.__name__
    assert client.get("/api/v1/me", headers=user).status_code == 401


def test_every_personal_table_can_be_exported_and_deleted():
    for model in privacy.personal_models():
        assert model is db.User or hasattr(model, "user_id"), model.__name__


def test_devices_inbox_and_settings(client, monkeypatch):
    me = guest(client)
    pushed = []
    provider = type("Push", (), {"send": lambda self, *args: pushed.append(args)})
    monkeypatch.setattr(notify, "get_push", provider)
    client.post("/api/v1/devices", json={"token": "device-token-1", "platform": "android"}, headers=me)
    settings = {"categories": {"offers": False, "account": False}, "quiet_hours": {"from": "22:00", "to": "07:00"}}
    saved = client.put("/api/v1/me/notification-settings", json=settings, headers=me).json()
    assert saved["categories"]["account"] and not saved["categories"]["offers"]
    assert saved["quiet_hours"] == {"from": "22:00", "to": "07:00"}
    client.put("/api/v1/me/notification-settings", json={"categories": {"offers": False}}, headers=me)
    uid = client.get("/api/v1/me", headers=me).json()["id"]
    with db.session() as s:
        for category in ("offers", "reports", "reports"):
            notify.notify(s, uid, category, "testCode")
        s.commit()
    assert len(pushed) == 2
    page = client.get("/api/v1/notifications?limit=2", headers=me).json()
    rest = client.get(f"/api/v1/notifications?limit=2&cursor={page['next_cursor']}", headers=me).json()
    assert len(page["items"]) == 2 and len(rest["items"]) == 1 and rest["next_cursor"] is None
    one = page["items"][0]["id"]
    assert client.post(f"/api/v1/notifications/{one}/read", headers=guest(client)).status_code == 404
    assert client.post(f"/api/v1/notifications/{one}/read", headers=me).status_code == 204


def test_quiet_hours_cross_midnight():
    settings = db.NotificationSettings(quiet_from="22:00", quiet_to="07:00", utc_offset_minutes=0)
    day = db.now().replace(minute=0)
    assert notify.quiet(settings, day.replace(hour=23)) and not notify.quiet(settings, day.replace(hour=12))


def test_migrations_match_the_models(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path}/migrated.db"
    monkeypatch.setenv("DATABASE_URL", url)
    config.get_settings.cache_clear()
    command.upgrade(Config(str(Path(__file__).resolve().parents[2] / "alembic.ini")), "head")
    with create_engine(url).connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), db.Base.metadata) == []
    config.get_settings.cache_clear()


def test_openapi_file_is_current():
    assert gen_openapi.PATH.read_text(encoding="utf-8") == gen_openapi.document()
