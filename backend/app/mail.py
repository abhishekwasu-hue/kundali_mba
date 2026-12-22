"""One-time code delivery behind a provider interface. Email by SMTP now; a phone provider can be added later."""

import logging
import smtplib
import ssl
from email.message import EmailMessage
from typing import Protocol

from backend import i18n
from backend.app.config import get_settings

log = logging.getLogger(__name__)


class OtpSender(Protocol):
    def send(self, address: str, code: str) -> None: ...


class SmtpSender:
    def send(self, address: str, code: str) -> None:
        s = get_settings()
        message = EmailMessage()
        message["Subject"] = f"{i18n.t('appName', 'en')}: {code}"
        message["From"] = s.smtp_from or s.smtp_user
        message["To"] = address
        message.set_content(f"{code}\n\nThis code is valid for 10 minutes.")
        tls = ssl.create_default_context()  # verifies the relay's certificate
        implicit = s.smtp_port == 465
        connect = smtplib.SMTP_SSL if implicit else smtplib.SMTP
        with connect(s.smtp_host, s.smtp_port, timeout=20, **({"context": tls} if implicit else {})) as server:
            if not implicit:
                server.starttls(context=tls)
            if s.smtp_user:
                server.login(s.smtp_user, s.smtp_password)
            server.send_message(message)


class ConsoleSender:
    """Development only: the code is written to the log."""

    def send(self, address: str, code: str) -> None:
        log.warning("development sign-in code: %s", code)


def get_sender() -> OtpSender:
    s = get_settings()
    if s.smtp_host:
        return SmtpSender()
    if s.app_env == "development":
        return ConsoleSender()
    raise RuntimeError("SMTP_HOST is not configured")
