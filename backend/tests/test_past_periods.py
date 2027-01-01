"""S8: questions about past periods, their answers and the ranking of birth times. All births are invented."""

import io
import json
import zipfile

import pytest
from sqlalchemy import select

from backend.app import db, privacy, service
from backend.tests.test_api import BODY, client, guest  # noqa: F401

KNOWN = {**BODY["birth"], "time_accuracy": "exact"}
UNSURE = {**KNOWN, "birth_time": "05:00", "time_accuracy": "approximate_15min"}
NO_TIME = {**KNOWN, "time_accuracy": "unknown"}


def make(client, birth, me=None):  # noqa: F811
    me = me or guest(client)
    created = client.post("/api/v1/kundli", json={**BODY, "birth": birth}, headers=me)
    assert created.status_code == 202, created.text
    return me, f"/api/v1/kundli/{created.json()['id']}"


def rows():
    with db.session() as s:
        return s.scalars(select(db.PastPeriodAnswers)).all()


def test_questions_answers_and_idempotence(client):  # noqa: F811
    me, url = make(client, KNOWN)
    view = client.get(f"{url}/past-periods", headers=me).json()
    assert view["lang"] == BODY["lang"] and view["questions"] and view["answered"] == 0
    assert view["ranking"] == [] and all(q["happened"] is None and "{" not in q["text"] for q in view["questions"])
    english = client.get(f"{url}/past-periods?lang=en", headers=me).json()
    assert english["questions"][0]["text"].startswith("The chart points to")
    first, second = (q["id"] for q in view["questions"][:2])
    body = {"answers": {first: True, second: False}}
    once = client.put(f"{url}/past-periods", json=body, headers=me)
    assert once.status_code == 200 and once.json()["answered"] == 2
    assert once.json()["ranking"] == []  # too few answers for a list of birth times (B322)
    assert client.put(f"{url}/past-periods", json=body, headers=me).json() == once.json()
    taken_back = client.put(f"{url}/past-periods", json={"answers": {first: None}}, headers=me).json()
    assert taken_back["answered"] == 1 and len(rows()) == 1


def test_only_the_owner_and_only_real_periods(client):  # noqa: F811
    me, url = make(client, KNOWN)
    period = client.get(f"{url}/past-periods", headers=me).json()["questions"][0]["id"]
    body = {"answers": {period: True}}
    other = guest(client)
    assert client.get(f"{url}/past-periods", headers=other).status_code == 404
    assert client.put(f"{url}/past-periods", json=body, headers=other).status_code == 404
    assert client.get(f"{url}/past-periods").status_code == 401
    for bad, status in (({"pp.x.y.2000-01-01": True}, 404), ({}, 422), ({period: "yes"}, 422), ({"x" * 61: True}, 422)):
        assert client.put(f"{url}/past-periods", json={"answers": bad}, headers=me).status_code == status
    assert not rows()


@pytest.mark.parametrize("birth", [UNSURE, NO_TIME], ids=["approximate", "unknown"])
def test_sensitive_time_is_ranked_and_never_changed(client, birth):  # noqa: F811
    me, url = make(client, birth)
    before = client.get(url, headers=me).json()["birth"]
    view = client.get(f"{url}/past-periods", headers=me).json()
    assert view["flagged"] and view["time_unknown"] == (birth is NO_TIME)
    answers = {q["id"]: i % 3 != 0 for i, q in enumerate(view["questions"])}
    ranked = client.put(f"{url}/past-periods", json={"answers": answers}, headers=me).json()
    matches = [r["match"] for r in ranked["ranking"]]
    assert 0 < len(matches) <= 5 and matches == sorted(matches, reverse=True)
    assert set(ranked["available"]) <= {"D1", "D9", "D10", "D12"}
    assert client.get(url, headers=me).json()["birth"] == before


def test_answers_leave_with_the_report_and_with_the_account(client):  # noqa: F811
    me, url = make(client, KNOWN)
    period = client.get(f"{url}/past-periods", headers=me).json()["questions"][0]["id"]
    assert client.put(f"{url}/past-periods", json={"answers": {period: True}}, headers=me).status_code == 200
    with db.session() as s:
        user_id = s.scalars(select(db.Kundli.user_id)).one()
        archive = zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, user_id)))
        assert json.loads(archive.read("data.json"))["past_period_answers"][0]["answers"] == {period: True}
    assert period.encode() not in rows()[0].answers_enc.encode()
    assert client.delete(url, headers=me).status_code == 204 and not rows()

    _, url = make(client, KNOWN, me)
    client.put(f"{url}/past-periods", json={"answers": {period: False}}, headers=me)
    assert client.delete("/api/v1/me/data", headers=me).json()["deleted"] and not rows()


def test_guest_purge_takes_the_answers(client):  # noqa: F811
    me, url = make(client, KNOWN)
    period = client.get(f"{url}/past-periods", headers=me).json()["questions"][0]["id"]
    client.put(f"{url}/past-periods", json={"answers": {period: True}}, headers=me)
    with db.session() as s:
        assert service.purge_expired(s, db.now().replace(year=db.now().year + 1)) == 1
    assert not rows()
