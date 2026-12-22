"""One-time code delivery behind a provider interface. Email by SMTP now; a phone provider can be added later."""

import logging
import smtplib
from email.message import EmailMessage
from typing import Protocol

from backend.app.config import get_settings

log = logging.getLogger(__name__)


class OtpSender(Protocol):
    def send(self, address: str, code: str) -> None: ...


class SmtpSender:
    def send(self, address: str, code: str) -> None:
        s = get_settings()
        message = EmailMessage()
        message["Subject"] = f"{s.app_name}: {code}"
        message["From"] = s.smtp_from or s.smtp_user
        message["To"] = address
        message.set_content(f"{code}\n\nThis code is valid for 10 minutes.")
        with smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=20) as server:
            server.starttls()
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
    if s.production:
        raise RuntimeError("SMTP_HOST is not configured")
    return ConsoleSender()
