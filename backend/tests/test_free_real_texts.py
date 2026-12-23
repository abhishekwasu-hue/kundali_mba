"""The free-feature API against the real text code (no stub), in all three languages."""

import sys
from datetime import date

import pytest

from backend.app import alerts
from backend.app.schemas import BirthData
from backend.narrator import free_texts
from backend.tests.test_free import API, BIRTH, client, flag, profile, user  # noqa: F401  (client is a fixture)
from engine import BirthInput, compute_chart

OTHER = {**BIRTH, "birth_date": "1992-11-03"}


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_every_text_endpoint_answers(client, monkeypatch, lang):  # noqa: F811
    for name in ("horoscope", "free_texts"):  # drop the stubs the fixture installs
        monkeypatch.delitem(sys.modules, f"backend.narrator.{name}")
    headers = user(client)
    mine = profile(client, headers, relation="self")

    def check(reply):
        assert reply.status_code in (200, 201), f"{reply.request.url}: {reply.status_code} {reply.text[:200]}"
        return reply.json()

    place = "lat=18.52&lon=73.86"
    for period in ("day", "week", "month", "year"):
        for who in (f"profile={mine}", "moon_sign=3"):
            body = check(client.get(f"{API}/horoscope?{who}&period={period}&lang={lang}", headers=headers))
            assert body["text"]["sections"]
    check(client.get(f"{API}/panchang?date=2026-03-01&{place}&lang={lang}"))
    check(client.get(f"{API}/festivals?year=2026&tradition=mr&{place}&lang={lang}"))
    flag("kp", True)
    match = check(client.post(f"{API}/matching?lang={lang}", headers=headers, json={
        "a": {"profile_id": mine},
        "b": {"name": "Ravi", "birth": OTHER, "permission_confirmed": True},
    }))
    assert match
    found = check(client.post(f"{API}/muhurta?lang={lang}", headers=headers, json={
        "kind": "vehicle", "from": "2026-03-01", "to": "2026-03-31", "place": {"latitude": 18.52, "longitude": 73.86},
    }))
    saved = check(client.get(f"{API}/muhurta/{found['id']}?lang={lang}", headers=headers))
    assert saved["text"] == found["text"]
    for path in ("varshaphal?year=2026&", "alerts?", "dasha?system=yogini&", "dasha?system=char&"):
        check(client.get(f"{API}/profiles/{mine}/{path}lang={lang}", headers=headers))
    assert check(client.get(f"{API}/learn?lang={lang}"))["items"]


def test_the_texts_know_every_alert_kind():
    chart = compute_chart(BirthInput(**BirthData(**BIRTH).model_dump()))
    events = alerts.upcoming(chart, date(2026, 12, 23), 400)
    assert "antardasha" in {e["kind"] for e in events}
    assert free_texts.alerts(events, "mr")["sections"]
