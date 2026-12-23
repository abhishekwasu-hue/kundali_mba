"""Health, metrics and error records hold no personal data."""

import logging
import os
import threading

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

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


def scrape(client) -> str:
    """The metrics, in a thread of its own: a deadlock fails the test instead of hanging it."""
    out = []
    thread = threading.Thread(
        target=lambda: out.append(client.get("/api/metrics", headers={"Authorization": "Bearer t0ken"}).text),
        daemon=True,
    )
    thread.start()
    thread.join(20)
    stuck = not out
    if stuck and monitoring._lock.locked():
        monitoring._lock.release()  # let the stuck request end, so that the teardown does not hang too
        thread.join(5)
    assert not stuck, "GET /api/metrics did not answer: deadlock"
    return out[0]


@pytest.fixture
def scrubbing(monkeypatch):
    old = logging.getLogRecordFactory()
    monkeypatch.setattr(monitoring, "_scrubbing", False)
    monkeypatch.setenv("METRICS_TOKEN", "t0ken")
    config.get_settings.cache_clear()
    monitoring.scrub_logs()
    yield
    logging.setLogRecordFactory(old)


def test_metrics_answer_when_the_database_check_logs_an_error(client, scrubbing, monkeypatch):
    def logs_and_fails():
        try:
            raise OSError(SECRET)
        except OSError:
            logging.getLogger("sqlalchemy.pool").exception("Exception during reset or similar")
        return False

    monkeypatch.setattr(monitoring, "_database_up", logs_and_fails)
    assert "kundli_database_up 0" in scrape(client)
    assert "kundli_database_up 0" in scrape(client)


def test_metrics_answer_after_the_pooled_connection_was_killed(client, scrubbing):
    url = os.environ.get("MONEY_TEST_PG_URL", "postgresql+pg8000://postgres:postgres@localhost:5432/m3check")
    other = create_engine(url, isolation_level="AUTOCOMMIT")
    try:
        other.connect().close()
    except Exception:
        pytest.skip("PostgreSQL is not available")
    factory = db.init_engine(url)
    try:
        assert "kundli_database_up 1" in scrape(client)  # leaves a connection in the pool
        with factory() as s:
            pid = s.scalar(text("select pg_backend_pid()"))
        with other.connect() as c:
            c.execute(text("select pg_terminate_backend(:p)"), {"p": pid})
        assert "kundli_database_up" in scrape(client)
        assert "kundli_database_up 1" in scrape(client)
    finally:
        factory.kw["bind"].dispose()
        other.dispose()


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
