"""Inbox and push. Messages are a code with parameters; the app writes the words."""

import json
import logging
from datetime import datetime, timedelta
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db import Device, Notification, NotificationSettings, now
from backend.app.flags import enabled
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
    if wanted and enabled(db, "push") and not quiet(settings, now()):
        for device in db.scalars(select(Device).where(Device.user_id == user_id)):
            try:
                get_push().send(decrypt(device.token_enc), device.platform, category, code)
            except Exception as error:  # the inbox row must be kept whatever the provider does
                log.warning("push failed: %s", type(error).__name__)
    return row
