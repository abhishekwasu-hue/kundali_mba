"""Health, metrics and error records hold no personal data."""

import logging

import pytest
from fastapi.testclient import TestClient

from backend.app import config, db, monitoring
from backend.app.main import create_app

SECRET = "asha@example.com 1989-03-23"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RUN_WORKER_IN_API", "false")
    monkeypatch.setenv("METRICS_TOKEN", "")
    config.get_settings.cache_clear()
    factory = db.init_engine(f"sqlite:///{tmp_path}/m.db")
    with TestClient(create_app()) as test_client:
        yield test_client
    factory.kw["bind"].dispose()
    config.get_settings.cache_clear()


def test_ready_and_metrics(client, monkeypatch):
    assert client.get("/api/health/ready").json() == {"ok": True}
    assert client.get("/api/metrics").status_code == 404  # off without a token
    monkeypatch.setenv("METRICS_TOKEN", "t0ken")
    config.get_settings.cache_clear()
    assert client.get("/api/metrics").status_code == 401
    client.get("/api/v1/kundli/abc123secret")
    client.get("/no/such/abc123secret")
    text = client.get("/api/metrics", headers={"Authorization": "Bearer t0ken"}).text
    assert 'route="/api/v1/kundli/{kundli_id}"' in text and 'route="unmatched"' in text
    assert "kundli_database_up 1" in text and "abc123secret" not in text


def test_ready_says_503_without_a_database(client, monkeypatch):
    def broken():
        raise OSError(SECRET)

    monkeypatch.setattr(db, "session", broken)
    reply = client.get("/api/health/ready")
    assert reply.status_code == 503 and reply.json() == {"ok": False}


def test_error_records_keep_the_place_and_drop_the_message(caplog):
    old = logging.getLogRecordFactory()
    monitoring._scrubbing = False
    try:
        monitoring.scrub_logs()
        try:
            try:
                raise KeyError(SECRET)
            except KeyError as cause:
                raise ValueError(SECRET) from cause
        except ValueError:
            logging.getLogger("anything").exception("request %s failed", 7)
    finally:
        logging.setLogRecordFactory(old)
        monitoring._scrubbing = False
    text = caplog.text
    assert "request 7 failed [ValueError at" in text and "caused by KeyError" in text
    assert "test_monitoring.py" in text and SECRET not in text and "asha" not in text
    assert any(kind == "ValueError" for kind, _ in monitoring.errors)
