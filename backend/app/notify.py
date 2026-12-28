"""Inbox and push. Messages are a code with parameters; the app writes the words."""

import json
import logging
import re
from datetime import datetime, timedelta
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend import i18n
from backend.app.config import get_settings
from backend.app.consult.models import Appointment, ConsultSession
from backend.app.db import Consent, Device, Notification, NotificationSettings, Outbox, User, now
from backend.app.flags import enabled
from backend.app.mail import send_notice
from backend.app.security import decrypt, encrypt, new_id
from backend.app.trust import guard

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


# every code `notify` is called with has its own `mail_<code>` text
def message(code: str, params: dict, lang: str, offset_minutes: int = 330) -> str:
    """The email and WhatsApp text of a message code, with its date or time filled in; no other detail."""
    table = i18n.strings()[lang]
    text = table.get(f"mail_{code}", table["mail_other"])
    values = {}
    if day := params.get("delete_after"):
        values["date"] = i18n.fmt_date(_local(day, offset_minutes).date(), lang)
    if day := params.get("on"):
        values["date"] = i18n.fmt_date(datetime.fromisoformat(day).date(), lang)
    if at := params.get("at"):
        local = _local(at, offset_minutes)
        values["when"] = f"{i18n.fmt_date(local.date(), lang)}, {i18n.num(local.strftime('%H:%M'), lang)}"
    return re.sub(r"\{(\w+)\}", lambda m: values.get(m[1], "-"), text)


def _local(value: str, offset_minutes: int) -> datetime:
    return datetime.fromisoformat(value.removesuffix("Z")) + timedelta(minutes=offset_minutes)


def body_of(category: str, code: str, params: dict, lang: str, offset_minutes: int = 330) -> str:
    footer = "mail_footerAccount" if category == "account" else "mail_footer"
    text = message(code, params, lang, offset_minutes)
    base = get_settings().public_base_url.rstrip("/")
    if base and (rite := params.get("rite_key")):  # one tap to book; absent in a quiet period
        text += "\n" + i18n.t("mail_bookLink", lang).replace("{link}", f"{base}/#/rites/{rite}/book")
    return f"{text}\n\n{i18n.t(footer, lang)}"


RETRIES = 3  # more tries for an account message that could not be sent
RETRY_MINUTES = 5  # times the number of the try


def _quietly(send, *args) -> bool:
    try:
        send(*args)
    except Exception as error:  # no address, number or text in logs
        log.warning("notice failed: %s", type(error).__name__)
        return False
    return True


def _stale(db: Session, code: str, params: dict, current: datetime) -> bool:
    """A message held back (quiet hours) that no longer says something true."""
    if code == "consultRequest":
        session = db.get(ConsultSession, params.get("session_id"))
        return session is None or session.state != "requested"
    if code == "appointmentReminder":
        appointment = db.get(Appointment, params.get("appointment_id"))
        return (appointment is None or appointment.status != "booked" or appointment.start_at <= current)
    return False


def quiet(settings: NotificationSettings | None, at: datetime) -> bool:
    if not settings or not settings.quiet_from or not settings.quiet_to:
        return False
    clock = (at + timedelta(minutes=settings.utc_offset_minutes)).strftime("%H:%M")
    start, end = settings.quiet_from, settings.quiet_to
    return start <= clock < end if start <= end else clock >= start or clock < end


def quiet_end(settings: NotificationSettings, at: datetime) -> datetime:
    local = at + timedelta(minutes=settings.utc_offset_minutes)
    hour, minute = map(int, settings.quiet_to.split(":"))
    end = local.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if end <= local:
        end += timedelta(days=1)
    return end - timedelta(minutes=settings.utc_offset_minutes)


def _consented(db: Session, user_id: str, purpose: str) -> bool:
    return db.scalar(select(Consent.id).where(
        Consent.user_id == user_id, Consent.purpose == purpose, Consent.withdrawn_at.is_(None)).limit(1)) is not None


def _channels(db: Session, user: User) -> list[str]:
    out = []
    if user.email_enc and enabled(db, "email_notices") and get_settings().smtp_host:
        out.append("email")
    if user.phone_enc and enabled(db, "whatsapp") and _consented(db, user.id, "whatsapp"):
        out.append("whatsapp")
    return out


def _wanted(db: Session, user_id: str, category: str, settings: NotificationSettings | None) -> bool:
    if category == "account":  # security and privacy messages
        return True
    if category == "offers" and (not _consented(db, user_id, "marketing") or guard.marketing_quiet(db, user_id)):
        return False
    return (json.loads(settings.categories) if settings else {}).get(category, True)


def _push(db: Session, user_id: str, category: str, code: str) -> None:
    if not enabled(db, "push"):
        return
    for device in db.scalars(select(Device).where(Device.user_id == user_id)):
        try:
            get_push().send(decrypt(device.token_enc), device.platform, category, code)
        except Exception as error:  # the inbox row must be kept whatever the provider does
            log.warning("push failed: %s", type(error).__name__)


def notify(db: Session, user_id: str, category: str, code: str, params: dict | None = None) -> Notification:
    """Add to the inbox, push, and queue email and WhatsApp in the same transaction. The caller commits."""
    row = Notification(id=new_id(), user_id=user_id, kind=category,
                       payload_enc=encrypt({"code": code, "params": params or {}}))  # fmt: skip
    db.add(row)
    settings = db.get(NotificationSettings, user_id)
    user = db.get(User, user_id)
    if user is None or not _wanted(db, user_id, category, settings):
        return row
    after, channels = now(), _channels(db, user)
    if category != "account" and quiet(settings, after):
        after = quiet_end(settings, after)
        channels = ["push", *channels]
    else:
        _push(db, user_id, category, code)
    for channel in channels:
        db.add(Outbox(user_id=user_id, channel=channel, category=category, code=code,
                      params_enc=encrypt(params or {}), send_after=after))  # fmt: skip
    return row


def run_one(db: Session, at: datetime | None = None) -> bool:
    """Send one due message (worker). The row goes first, so that nothing is sent twice."""
    current = at or now()
    query = select(Outbox).where(Outbox.send_after <= current).order_by(Outbox.send_after, Outbox.id).limit(1)
    if db.bind.dialect.name == "postgresql":
        query = query.with_for_update(skip_locked=True)
    row = db.scalars(query).first()
    if row is None:
        db.rollback()
        return False
    user_id, channel, category, code = row.user_id, row.channel, row.category, row.code
    params, attempts, params_enc = decrypt(row.params_enc), row.attempts, row.params_enc
    db.delete(row)
    db.commit()
    user = db.get(User, user_id)
    settings = db.get(NotificationSettings, user_id)
    # flags, choices and consent as they are now
    if user is None or not _wanted(db, user_id, category, settings) or _stale(db, code, params, current):
        return True
    if channel == "push":
        _push(db, user_id, category, code)
    elif channel in _channels(db, user):
        lang = user.lang or "mr"
        text = body_of(category, code, params, lang, settings.utc_offset_minutes if settings else 330)
        if channel == "email":
            sent = _quietly(send_notice, decrypt(user.email_enc), i18n.t("appName", lang), text)
        else:
            sent = _quietly(get_whatsapp().send, decrypt(user.phone_enc), lang, text)
        if not sent and category == "account" and attempts < RETRIES:
            db.add(Outbox(user_id=user_id, channel=channel, category=category, code=code, params_enc=params_enc,
                          attempts=attempts + 1,
                          send_after=current + timedelta(minutes=RETRY_MINUTES * (attempts + 1))))  # fmt: skip
            db.commit()
    return True
