"""Module B: free astrology endpoints, the alerts job, consent, export and deletion (no network, stub texts)."""

import io
import json
import zipfile
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend.app import alerts, config, db, free, privacy, security
from backend.app.main import create_app
from backend.tests import stub_narrator
from backend.tools import gen_openapi

BIRTH = {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "पुणे", "latitude": 18.52,
         "longitude": 73.86}  # fmt: skip
OTHER = {**BIRTH, "birth_date": "1991-08-11", "birth_time": "21:10"}
PERSON = {"name": "Test Person", "birth": OTHER, "permission_confirmed": True}
TODAY = free.today_ist()
API = "/api/v1"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RUN_WORKER_IN_API", "false")
    monkeypatch.setenv("EXPORT_DIR", str(tmp_path / "exports"))
    config.get_settings.cache_clear()
    security.limiter.clear()
    stub_narrator.install(monkeypatch)
    factory = db.init_engine(f"sqlite:///{tmp_path}/test.db")
    db.Base.metadata.create_all(factory.kw["bind"])
    with TestClient(create_app()) as test_client:
        yield test_client
    config.get_settings.cache_clear()


def user(client, storage=True) -> dict:
    headers = {"Authorization": "Bearer " + client.post(f"{API}/auth/guest").json()["token"]}
    if storage:
        client.post(f"{API}/me/consents", json={"purpose": "storage", "version": "1"}, headers=headers)
    return headers


def profile(client, headers, **extra) -> str:
    reply = client.post(f"{API}/profiles", json={"name": "Asha", "birth": BIRTH, **extra}, headers=headers)
    assert reply.status_code == 201, reply.text
    return reply.json()["id"]


def rows(model) -> list:
    with db.session() as s:
        return list(s.scalars(select(model)))


def flag(name: str, on: bool) -> None:
    with db.session() as s:
        s.merge(db.FeatureFlag(name=name, enabled=on))
        s.commit()


def test_horoscope_by_moon_sign_is_cached(client):
    first = client.get(f"{API}/horoscope?moon_sign=3&period=week&lang=mr")
    assert first.status_code == 200 and first.json()["text"]["title"] == "horoscope"
    assert client.get(f"{API}/horoscope?moon_sign=3&period=week&lang=mr").json() == first.json()
    assert len(stub_narrator.CALLS) == 1
    facts = stub_narrator.CALLS[0][1]
    assert facts.lagna_sign is None and facts.dasha is None and facts.date.weekday() == 0
    assert client.get(f"{API}/horoscope").json()["detail"] == "profileNeeded"
    far = TODAY + timedelta(days=1000)
    assert client.get(f"{API}/horoscope?moon_sign=1&date={far}").json()["detail"] == "dateRange"


def test_horoscope_of_a_profile_tracks_sentences_and_checks_the_owner(client):
    me = user(client)
    pid = profile(client, me)
    url = f"{API}/horoscope?profile={pid}"
    assert client.get(url).status_code == 401
    assert client.get(url, headers=user(client)).status_code == 404
    assert client.get(url, headers=me).status_code == 200
    facts = stub_narrator.CALLS[-1][1]
    assert facts.lagna_sign is not None and len(facts.dasha) == 2 and facts.pratyantar and facts.bav
    client.get(f"{url}&date={TODAY + timedelta(days=1)}", headers=me)
    assert stub_narrator.CALLS[-1][2]  # yesterday's sentence is passed as seen
    assert len(rows(db.SentenceSeen)) == 2 and len(rows(db.HoroscopeCache)) == 2
    assert client.delete(f"{API}/profiles/{pid}", headers=me).status_code == 204
    assert not rows(db.SentenceSeen) and not rows(db.HoroscopeCache)


def test_panchang_festivals_and_flags(client):
    reply = client.get(f"{API}/panchang?date=2026-12-23&tz=Asia/Kolkata").json()
    assert reply["panchang"]["tithi"] and "basis" not in reply["panchang"] and reply["labels"] == {"lang": "en"}
    assert client.get(f"{API}/panchang?tz=Nowhere/City").json()["detail"] == "badTime"
    month = client.get(f"{API}/panchang/month?year=2026&month=2").json()
    assert len(month["days"]) == 28
    found = client.get(f"{API}/festivals?year=2026&tradition=hi").json()
    assert found["calendar"]["festivals"] and '"basis"' not in json.dumps(found["calendar"])
    for name, url in (("panchang", "/panchang"), ("calendar", "/festivals?year=2026"), ("horoscope", "/horoscope"),
                      ("learn", "/learn")):  # fmt: skip
        flag(name, False)
        assert client.get(API + url).json() == {"detail": "featureOff"}
    assert client.get(f"{API}/profiles/x/kp", headers=user(client)).json()["detail"] == "featureOff"


def test_matching_needs_consent_and_is_private(client):
    body = {"a": {"name": "A", "birth": BIRTH, "permission_confirmed": True}, "b": PERSON}
    assert client.post(f"{API}/matching", json=body, headers=user(client, storage=False)).json()["detail"] == (
        "needConsent"
    )
    me = user(client)
    unconfirmed = {**body, "b": {**PERSON, "permission_confirmed": False}}
    assert client.post(f"{API}/matching", json=unconfirmed, headers=me).json()["detail"] == "needPermission"
    made = client.post(f"{API}/matching", json={**body, "a": {"profile_id": profile(client, me)}}, headers=me)
    assert made.status_code == 201, made.text
    assert made.json()["ashtakoota"]["maximum"] == 36 and "basis" not in made.text
    mid = made.json()["id"]
    assert client.get(f"{API}/matching/{mid}?lang=hi", headers=me).json()["ashtakoota"] == made.json()["ashtakoota"]
    assert client.get(f"{API}/matching", headers=me).json()["items"][0]["b"] == "Test Person"
    other = user(client)
    for url in (f"{API}/matching/{mid}", f"{API}/matching/{mid}/pdf", f"{API}/matching/{mid}/pdf-key"):
        assert client.get(url, headers=other).status_code == 404
    assert client.get(f"{API}/matching/{mid}/pdf?key=bad").status_code == 401
    with db.session() as s:
        assert "Test Person" not in s.scalars(select(db.Matching.data_enc)).one()


def test_matching_pdf(client):
    me = user(client)
    mid = client.post(f"{API}/matching", json={"a": PERSON, "b": PERSON}, headers=me).json()["id"]
    key = client.get(f"{API}/matching/{mid}/pdf-key", headers=me).json()["key"]
    reply = client.get(f"{API}/matching/{mid}/pdf?key={key}")
    assert reply.status_code == 200 and reply.content.startswith(b"%PDF")


def test_muhurta_saves_only_with_consent_and_is_exported_and_erased(client):
    body = {"kind": "vehicle", "from": "2027-01-01", "to": "2027-01-20",
            "place": {"latitude": 18.52, "longitude": 73.86}}  # fmt: skip
    without = client.post(f"{API}/muhurta", json=body, headers=user(client, storage=False))
    assert without.status_code == 200 and without.json()["id"] is None and not rows(db.MuhurtaSearch)
    me = user(client)
    pid = profile(client, me)
    made = client.post(f"{API}/muhurta", json={**body, "profile_ids": [pid]}, headers=me).json()
    assert client.get(f"{API}/muhurta/{made['id']}", headers=me).json()["result"] == made["result"]
    assert client.get(f"{API}/muhurta/{made['id']}", headers=user(client)).status_code == 404
    assert client.post(f"{API}/muhurta", json={**body, "profile_ids": [pid]}, headers=user(client)).status_code == 404
    assert client.post(f"{API}/muhurta", json={**body, "to": "2029-01-01"}, headers=me).json()["detail"] == "dateRange"
    client.post(f"{API}/matching", json={"a": PERSON, "b": PERSON}, headers=me)
    client.get(f"{API}/horoscope?profile={pid}", headers=me)
    user_id = client.get(f"{API}/me", headers=me).json()["id"]
    with db.session() as s:
        archive = zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, user_id)))
    data = json.loads(archive.read("data.json"))
    assert data["matchings"][0]["data"]["a"]["name"] == "Test Person"
    assert data["muhurta_searches"] and data["horoscope_cache"] and data["horoscope_sentences_seen"]
    assert client.delete(f"{API}/me/consents/storage?erase=true", headers=me).status_code == 204
    for model in (db.Matching, db.MuhurtaSearch, db.HoroscopeCache, db.SentenceSeen):
        assert not rows(model)


def test_profile_pages(client):
    me = user(client)
    pid = profile(client, me)
    base = f"{API}/profiles/{pid}"
    year = client.get(f"{base}/varshaphal?year=2027", headers=me).json()
    assert year["varshaphal"]["year_lord"] and year["varshaphal"]["chart"]["planets_by_sign"]
    assert client.get(f"{base}/varshaphal?year=1900", headers=me).json()["detail"] == "dateRange"
    for system in ("vimshottari", "yogini", "char"):
        reply = client.get(f"{base}/dasha?system={system}&level=1", headers=me).json()
        assert reply["periods"] and "children" not in reply["periods"][0] and len(reply["running"]) == 1
    assert client.get(f"{base}/vargas/9", headers=me).json()["division"] == 9
    assert client.get(f"{base}/vargas/5", headers=me).status_code == 404
    assert len(client.get(f"{base}/chalit", headers=me).json()["midpoints"]) == 12
    flag("kp", True)
    assert len(client.get(f"{base}/kp", headers=me).json()["planets"]) == 9
    assert client.get(f"{base}/alerts", headers=me).json()["events"]
    for page in ("varshaphal", "alerts", "dasha", "vargas/9", "chalit", "kp"):
        assert client.get(f"{base}/{page}", headers=user(client)).status_code == 404
    unknown = client.post(f"{API}/profiles", headers=me,
                          json={"name": "B", "birth": {**BIRTH, "time_accuracy": "unknown"}}).json()["id"]  # fmt: skip
    reply = client.get(f"{API}/profiles/{unknown}/dasha?system=char", headers=me)
    assert reply.json()["detail"] == "birthTimeNeeded"


def test_alert_job_writes_once_and_respects_settings(client, monkeypatch):
    monkeypatch.setattr(alerts, "NOTICE_DAYS", 400)
    me = user(client)
    profile(client, me)
    quiet = user(client)
    client.put(f"{API}/me/notification-settings", json={"categories": {"alerts": False}}, headers=quiet)
    profile(client, quiet)
    with db.session() as s:
        while alerts.run_one(s):
            pass
    inbox = client.get(f"{API}/notifications?limit=100", headers=me).json()["items"]
    assert inbox and {i["code"] for i in inbox} == {"transitAlert"} and {i["category"] for i in inbox} == {"alerts"}
    assert not client.get(f"{API}/notifications", headers=quiet).json()["items"]
    count = len(rows(db.Notification))
    with db.session() as s:
        while alerts.run_one(s, db.now() + timedelta(days=1)):
            pass
    later = client.get(f"{API}/notifications?limit=100", headers=me).json()["items"]
    keys = [json.dumps(i["params"], sort_keys=True) for i in later]
    assert len(keys) == len(set(keys)) and len(rows(db.Notification)) >= count


def test_learn(client, tmp_path, monkeypatch):
    (tmp_path / "en").mkdir()
    (tmp_path / "en" / "tithi.md").write_text("# Tithi\n\nText.\n", encoding="utf-8")
    monkeypatch.setattr(free, "CONTENT", tmp_path)
    assert client.get(f"{API}/learn").json()["items"] == [{"slug": "tithi", "title": "Tithi"}]
    assert "Text." in client.get(f"{API}/learn/tithi").json()["body"]
    for slug in ("none", "..%2Ftithi", "Tithi"):
        assert client.get(f"{API}/learn/{slug}").status_code == 404


def test_openapi_file_is_current():
    assert gen_openapi.PATH_B.read_text(encoding="utf-8") == gen_openapi.document_b()
    assert Path(gen_openapi.PATH).read_text(encoding="utf-8") == gen_openapi.document()
