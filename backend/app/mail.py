"""One-time code delivery behind a provider interface. Email by SMTP now; a phone provider can be added later."""

import logging
import smtplib
import ssl
from email.message import EmailMessage
from email.policy import SMTP
from email.utils import parseaddr
from typing import Protocol

from backend import i18n
from backend.app.config import get_settings

log = logging.getLogger(__name__)


class OtpSender(Protocol):
    def send(self, address: str, code: str) -> None: ...


def build(sender: str, address: str, subject: str, body: str, headers: dict | None = None,
          attachments=None, html: str | None = None) -> EmailMessage:  # fmt: skip
    """`attachments`: objects with filename, content and mime (backend.updates.contract.Attachment)."""
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = address
    for name, value in (headers or {}).items():
        message[name] = value
    message.set_content(body)
    if html:
        message.add_alternative(html, subtype="html")
    for one in attachments or []:
        main, _, sub = one.mime.partition("/")
        message.add_attachment(one.content, maintype=main, subtype=sub, filename=one.filename)
    return message


def deliver(message: EmailMessage, host: str, port: int, user: str, password: str, want_reply: bool = False) -> str:
    """Send over TLS. With `want_reply` the relay's answer to the data is returned (Amazon SES names the message)."""
    tls = ssl.create_default_context()  # verifies the relay's certificate
    implicit = port == 465
    connect = smtplib.SMTP_SSL if implicit else smtplib.SMTP
    with connect(host, port, timeout=20, **({"context": tls} if implicit else {})) as server:
        if not implicit:
            server.starttls(context=tls)
        if user:
            server.login(user, password)
        if not want_reply:
            server.send_message(message)
            return ""
        server.ehlo_or_helo_if_needed()
        code, reply = server.mail(parseaddr(message["From"])[1])
        if code != 250:
            raise smtplib.SMTPSenderRefused(code, reply, message["From"])
        code, reply = server.rcpt(message["To"])
        if code not in (250, 251):
            raise smtplib.SMTPResponseException(code, reply)
        code, reply = server.data(message.as_bytes(policy=SMTP))
        if code != 250:
            raise smtplib.SMTPDataError(code, reply)
        return reply.decode(errors="replace")


def send_notice(address: str, subject: str, body: str, headers: dict | None = None, attachments=None,
                html: str | None = None) -> None:  # fmt: skip
    s = get_settings()
    message = build(s.smtp_from or s.smtp_user, address, subject, body, headers, attachments, html)
    deliver(message, s.smtp_host, s.smtp_port, s.smtp_user, s.smtp_password)


class SmtpSender:
    def send(self, address: str, code: str) -> None:
        send_notice(address, f"{i18n.t('appName', 'en')}: {code}", f"{code}\n\nThis code is valid for 10 minutes.")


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
