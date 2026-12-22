"""Where a sign-in code goes: the SMTP relay, or (development only) the server log."""

import logging

import pytest

from backend.app import config, mail


@pytest.fixture
def env(monkeypatch):
    def set_env(**values):
        for name in ("APP_ENV", "SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASSWORD", "SMTP_FROM"):
            monkeypatch.setenv(name, values.get(name, "587" if name == "SMTP_PORT" else ""))
        config.get_settings.cache_clear()

    yield set_env
    config.get_settings.cache_clear()


def test_development_without_a_relay_logs_the_code(env, caplog):
    env(APP_ENV="development")
    with caplog.at_level(logging.WARNING):
        mail.get_sender().send("a@example.com", "123456")
    assert "123456" in caplog.text


@pytest.mark.parametrize("app_env", ["production", "staging", ""])
def test_outside_development_the_code_is_never_logged(env, app_env):
    env(APP_ENV=app_env)
    with pytest.raises(RuntimeError):
        mail.get_sender()


@pytest.mark.parametrize(("port", "expected"), [(587, ["starttls", "login", "send"]), (465, ["login", "send"])])
def test_the_relay_is_used_with_verified_tls(env, monkeypatch, port, expected):
    env(APP_ENV="production", SMTP_HOST="smtp.example.com", SMTP_PORT=str(port), SMTP_USER="u", SMTP_PASSWORD="p",
        SMTP_FROM="Kundli <no-reply@example.com>")  # fmt: skip
    calls, contexts, sent = [], [], []

    class Relay:
        def __init__(self, host, port, timeout, context=None):
            contexts.extend([context] if context else [])

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def starttls(self, context):
            calls.append("starttls")
            contexts.append(context)

        def login(self, user, password):
            calls.append("login")

        def send_message(self, message):
            calls.append("send")
            sent.append(message)

    monkeypatch.setattr(mail.smtplib, "SMTP", Relay)
    monkeypatch.setattr(mail.smtplib, "SMTP_SSL", Relay)
    mail.get_sender().send("a@example.com", "123456")
    assert calls == expected and contexts[0].check_hostname
    assert sent[0]["From"] == "Kundli <no-reply@example.com>" and "123456" in sent[0].get_content()
