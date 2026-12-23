"""Inbox and push. Messages are a code with parameters; the app writes the words."""

import json
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend import i18n
from backend.app.config import get_settings
from backend.app.db import Consent, Device, Notification, NotificationSettings, User, now
from backend.app.flags import enabled
from backend.app.mail import send_notice
from backend.app.security import decrypt, encrypt, new_id

log = logging.getLogger(__name__)

# "account" (security and privacy messages) cannot be switched off
CATEGORIES = ("account", "reports", "horoscope", "alerts", "consultations", "offers")


class PushProvider(Protocol):
    def send(self, device_token: str, platform: str, category: str, code: str) -> None: ...


class LogPush:
    def send(self, device_token: str, platform: str, category: str, code: str) -> None:
        log.info("push (log provider, not sent): %s to one %s device", category, platform)


def get_push() -> PushProvider:
    return LogPush()


class WhatsAppProvider(Protocol):
    def send(self, phone: str, lang: str, text: str) -> None: ...


class LogWhatsApp:
    """No provider is chosen yet (docs/OPEN_QUESTIONS.md): nothing is sent and the number is not logged."""

    def send(self, phone: str, lang: str, text: str) -> None:
        log.info("whatsapp (log provider, not sent): one message")


def get_whatsapp() -> WhatsAppProvider:
    return LogWhatsApp()


def template(code: str, lang: str) -> str:
    """The email and WhatsApp text of a message code: no personal detail, the app holds the rest."""
    table = i18n.strings()[lang]
    return f"{table.get(code, table['otherMessage'])}\n\n{table['openTheApp']}"


_mailer = ThreadPoolExecutor(max_workers=2, thread_name_prefix="notice-mail")


def _quietly(send, *args) -> None:
    try:
        send(*args)
    except Exception as error:  # an address must not reach the log
        log.warning("notice channel failed: %s", type(error).__name__)


def channels(db: Session, user_id: str, code: str) -> None:
    """Email (flag `email_notices`) and WhatsApp (flag `whatsapp`, with the user's consent). Sent off the request."""
    user = db.get(User, user_id)
    if user is None:
        return
    lang = user.lang or "mr"
    if user.email_enc and enabled(db, "email_notices") and get_settings().smtp_host:
        _mailer.submit(_quietly, send_notice, decrypt(user.email_enc), i18n.t("appName", lang), template(code, lang))
    opted = db.scalar(select(Consent.id).where(
        Consent.user_id == user_id, Consent.purpose == "whatsapp", Consent.withdrawn_at.is_(None)).limit(1))
    if user.phone_enc and opted and enabled(db, "whatsapp"):
        _quietly(get_whatsapp().send, decrypt(user.phone_enc), lang, template(code, lang))


def quiet(settings: NotificationSettings | None, at: datetime) -> bool:
    if not settings or not settings.quiet_from or not settings.quiet_to:
        return False
    clock = (at + timedelta(minutes=settings.utc_offset_minutes)).strftime("%H:%M")
    start, end = settings.quiet_from, settings.quiet_to
    return start <= clock < end if start <= end else clock >= start or clock < end


def notify(db: Session, user_id: str, category: str, code: str, params: dict | None = None) -> Notification:
    """Add to the inbox and push when allowed. The caller commits."""
    row = Notification(id=new_id(), user_id=user_id, kind=category,
                       payload_enc=encrypt({"code": code, "params": params or {}}))  # fmt: skip
    db.add(row)
    settings = db.get(NotificationSettings, user_id)
    wanted = category == "account" or (json.loads(settings.categories) if settings else {}).get(category, True)
    if not wanted or quiet(settings, now()):
        return row
    channels(db, user_id, code)
    if enabled(db, "push"):
        for device in db.scalars(select(Device).where(Device.user_id == user_id)):
            try:
                get_push().send(decrypt(device.token_enc), device.platform, category, code)
            except Exception as error:  # the inbox row must be kept whatever the provider does
                log.warning("push failed: %s", type(error).__name__)
    return row
