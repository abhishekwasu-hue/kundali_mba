"""Module B: free astrology endpoints, the alerts job, consent, export and deletion (no network, stub texts)."""

import io
import json
import threading
import time
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend.app import alerts, config, db, free, free_profiles, heavy, privacy, security
from backend.app.main import create_app
from backend.i18n import t as translate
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
    free.month_cache.clear()
    free.calendar_cache.clear()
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
    assert facts.lagna is None and facts.dasha is None and facts.date.weekday() == 0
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
    assert facts.lagna is not None and facts.dasha and facts.pratyantar and facts.bav
    # relative to the day the first reply used, not to import time: the run may cross midnight in India
    first_day = stub_narrator.CALLS[-1][1].date
    client.get(f"{url}&date={first_day + timedelta(days=1)}", headers=me)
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


VEHICLE = {"kind": "vehicle", "from": "2027-01-01", "to": "2027-01-10",
           "place": {"latitude": 18.52, "longitude": 73.86}}  # fmt: skip


def test_muhurta_range_charge_and_busy(client, monkeypatch):
    me = user(client)
    too_long = client.post(f"{API}/muhurta", json={**VEHICLE, "to": "2027-04-01"}, headers=me)
    assert too_long.json()["detail"] == "dateRange"  # 91 days
    monkeypatch.setenv("MUHURTA_DAYS_PER_HOUR", "15")
    config.get_settings.cache_clear()
    with heavy.slot(), heavy.slot():
        reply = client.post(f"{API}/muhurta", json=VEHICLE, headers=me)
        assert reply.status_code == 503 and reply.json()["detail"] == "busy"
        assert client.get(f"{API}/festivals?year=2026").json()["detail"] == "busy"
        assert client.get(f"{API}/panchang/month?year=2026&month=2").json()["detail"] == "busy"
    assert client.post(f"{API}/muhurta", json=VEHICLE, headers=me).status_code == 200  # busy was not charged
    assert client.post(f"{API}/muhurta", json=VEHICLE, headers=me).status_code == 429  # 10 + 10 days > 15


def test_public_calculations_are_charged_only_on_a_miss(client, monkeypatch):
    monkeypatch.setenv("PUBLIC_COMPUTE_LIMIT_PER_HOUR", "2")
    config.get_settings.cache_clear()
    month = f"{API}/panchang/month?year=2026&month=2"
    assert client.get(month).status_code == 200
    assert client.get(f"{API}/festivals?year=2026&lat=18.52&lon=73.86").status_code == 200
    assert client.get(month).status_code == 200  # cached
    assert client.get(f"{API}/festivals?year=2026&lat=18.9&lon=74.2").status_code == 200  # same grid cell
    assert client.get(f"{API}/festivals?year=2027").status_code == 429


def test_identical_requests_calculate_once():
    shared, release, calls, out = heavy.Shared(4), threading.Event(), [], []

    def compute():
        calls.append(1)
        release.wait(5)
        return "value"

    threads = [threading.Thread(target=lambda: out.append(shared.get("k", lambda: None, compute))) for _ in range(5)]
    for t in threads:
        t.start()
    time.sleep(0.2)
    release.set()
    for t in threads:
        t.join(5)
    assert out == ["value"] * 5 and len(calls) == 1


def alerts_of(profile_id: str) -> list:
    found = [security.decrypt(n.payload_enc)["params"] for n in rows(db.Notification) if n.kind == "alerts"]
    return [p for p in found if p["profile_id"] == profile_id]


def run_alerts(at=None) -> None:
    with db.session() as s:
        while alerts.run_one(s, at):
            pass


def test_profile_delete_and_erase_remove_searches_and_alerts(client, monkeypatch):
    monkeypatch.setattr(alerts, "NOTICE_DAYS", 400)
    me = user(client)
    first, second = profile(client, me), profile(client, me)
    used = client.post(f"{API}/muhurta", json={**VEHICLE, "profile_ids": [first]}, headers=me).json()["id"]
    kept = client.post(f"{API}/muhurta", json=VEHICLE, headers=me).json()["id"]
    run_alerts()
    assert alerts_of(first) and alerts_of(second)
    assert client.delete(f"{API}/profiles/{first}", headers=me).status_code == 204
    assert [r.id for r in rows(db.MuhurtaSearch)] == [kept] and used != kept
    assert not alerts_of(first) and alerts_of(second)
    client.delete(f"{API}/me/consents/storage?erase=true", headers=me)
    assert not alerts_of(second)


def test_birth_edit_clears_what_was_made_from_it(client):
    me = user(client)
    pid = profile(client, me)
    client.get(f"{API}/horoscope?profile={pid}", headers=me)
    run_alerts()
    assert rows(db.HoroscopeCache) and rows(db.SentenceSeen) and rows(db.AlertState)
    client.put(f"{API}/profiles/{pid}", json={"name": "Asha", "birth": OTHER}, headers=me)
    assert not rows(db.HoroscopeCache) and not rows(db.SentenceSeen) and not rows(db.AlertState)


def test_profile_horoscope_is_charged_on_a_miss(client, monkeypatch):
    me = user(client)
    pid = profile(client, me)
    monkeypatch.setenv("COMPUTE_LIMIT_PER_HOUR", "1")
    config.get_settings.cache_clear()
    url = f"{API}/horoscope?profile={pid}"
    assert client.get(url, headers=me).status_code == 200
    assert client.get(url, headers=me).status_code == 200  # cached
    assert client.get(f"{url}&period=week", headers=me).status_code == 429


def test_bad_zone_names_and_default_date(client):
    for tz in ("a" * 64, "Asia", "../x"):
        assert client.get(f"{API}/panchang", params={"tz": tz}).json()["detail"] == "badTime"
    there = datetime.now(ZoneInfo("Pacific/Kiritimati")).date()
    reply = client.get(f"{API}/panchang?tz=Pacific/Kiritimati&lat=1.87&lon=-157.4").json()
    assert reply["panchang"]["date"] == there.isoformat()


def test_varshaphal_without_a_year_is_the_running_one(client, monkeypatch):
    me = user(client)
    pid = profile(client, me)  # born 23 March
    monkeypatch.setattr(free_profiles, "today_ist", lambda: date(2027, 2, 1))
    monkeypatch.setattr(free_profiles, "now", lambda: datetime(2027, 2, 1))
    assert client.get(f"{API}/profiles/{pid}/varshaphal", headers=me).json()["varshaphal"]["year"] == 2026


def test_alert_worker_claims_and_survives_bad_rows(client, monkeypatch):
    monkeypatch.setattr(alerts, "NOTICE_DAYS", 400)
    me = user(client)
    pid = profile(client, me)
    tomorrow = db.now() + timedelta(days=1)
    with db.session() as s:
        row = s.get(db.Profile, pid)
        good, row.data_enc = row.data_enc, "broken"
        s.commit()
    run_alerts()  # ends: the bad profile is marked as looked at
    assert rows(db.AlertState) and not alerts_of(pid)
    with db.session() as s:
        s.get(db.Profile, pid).data_enc = good
        s.commit()
    day = (tomorrow + timedelta(minutes=330)).date()
    with db.session() as one, db.session() as two:
        assert alerts._claim(one, pid, "u", day)
        assert not alerts._claim(two, pid, "u", day)


def test_n1_n7_without_a_birth_time_no_dasha_and_no_noon_lagna(client):
    me = user(client)
    birth = {**BIRTH, "time_accuracy": "unknown"}
    pid = client.post(f"{API}/profiles", json={"name": "B", "birth": birth}, headers=me).json()["id"]
    base = f"{API}/profiles/{pid}"
    for page in ("dasha", "dasha?system=yogini", "dasha?system=char", "varshaphal?year=2027"):
        assert client.get(f"{base}/{page}", headers=me).json()["detail"] == "birthTimeNeeded", page
    # AST2-2: a divisional placement changes with the hour, so only the sign chart (D1) is given
    for division in (2, 9, 10, 60):
        refused = client.get(f"{base}/vargas/{division}", headers=me)
        assert refused.status_code == 422 and refused.json()["detail"] == "birthTimeNeeded", division
    assert client.get(f"{base}/vargas/1", headers=me).json()["lagna_sign"] is None
    flag("kp", True)
    assert client.get(f"{base}/kp", headers=me).json()["lagna_sign"] is None
    preview = client.post(f"{API}/charts/preview", json={"birth": birth}).json()
    assert preview["time_unknown"] and preview["lagna_sign"] is None and preview["lagna_degree"] is None
    assert preview["near_border"] is False


def test_matching_warns_when_the_birth_star_is_not_certain(client):
    me = user(client)
    sure = client.post(f"{API}/matching", json={"a": PERSON, "b": PERSON}, headers=me).json()
    assert sure["star_uncertain"] == [False, False]
    unknown = {**PERSON, "birth": {**BIRTH, "time": None, "time_accuracy": "unknown"}}
    made = client.post(f"{API}/matching", json={"a": PERSON, "b": unknown}, headers=me).json()
    assert made["star_uncertain"] == [False, True]
    for lang in ("mr", "hi", "en"):
        sections = client.get(f"{API}/matching/{made['id']}?lang={lang}", headers=me).json()["text"]["sections"]
        assert sections[0]["items"] == [translate("matchingStarUncertain", lang)]
