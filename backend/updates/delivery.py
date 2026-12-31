"""S3: the queue of `update_sends`, its channels, fallback, WhatsApp limits and what the providers report back.

A row is marked sent and committed before the provider is called: a crash may lose one message, never send two.
"""

import json
import logging
import re
from datetime import datetime, timedelta
from html import escape

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend import i18n
from backend.app import notify as notices
from backend.app.db import Consent, Device, NotificationSettings, User, UserRole, now
from backend.app.deps import admin_hashes
from backend.app.flags import enabled
from backend.app.security import decrypt, encrypt, keyed_hash, limiter
from backend.app.trust import guard
from backend.i18n.inflect import fill
from backend.updates import contract, email_providers, whatsapp
from backend.updates.contract import MESSAGE_CODE, Attachment, Message, ProviderError, config, send_key
from backend.updates.models import (
    ChannelState,
    ProviderEvent,
    UpdateMessage,
    UpdateSend,
    UpdateTemplate,
    WhatsAppContact,
    WhatsAppUsage,
)

log = logging.getLogger(__name__)
OUT = ("sent", "delivered", "read")
ORDER = {"queued": 0, "sent": 1, "delivered": 2, "read": 3}
MAX_AGE = timedelta(days=7)  # a row held back longer than this is no longer news
BLOCKED_META = ("rejected", "disabled", "paused", "low")
NOTICE_PAGE = {"paymentReceipt": "/invoices", "questionAnswered": "/updates/questions"}
CAPPED = "131049"  # Meta's per-user marketing limit, or a user unlikely to read


def _state(db: Session, channel: str) -> ChannelState | None:
    return db.get(ChannelState, channel)


def phone_key(phone: str) -> str:
    return keyed_hash("phone:" + phone)


def contact_of(db: Session, user_id: str, phone: str) -> WhatsAppContact:
    """The row of a number, made if missing. The caller commits."""
    key = phone_key(phone)
    row = db.get(WhatsAppContact, key)
    if row is None:
        row = WhatsAppContact(phone_hash=key, user_id=user_id)
        db.add(row)
        db.flush()
    elif row.user_id != user_id:  # the number moved to another account
        row.user_id, row.stopped_at, row.last_inbound_at, row.marketing_retry_after = user_id, None, None, None
        row.pending_enc = row.pending_at = None
    return row


def _wa_approved(db: Session, name: str, lang: str) -> bool:
    """The owner approved this text (S2.7) and Meta has not turned it down. An unseen text goes up for review."""
    body = whatsapp.templates()[name]["body"][lang]
    template_id = whatsapp.review_id(name)
    contract.register_template(db, template_id, lang, body)
    row = db.get(UpdateTemplate, (template_id, lang))
    return row.meta_status not in BLOCKED_META and contract.approved(
        db, [template_id], lang, {template_id: contract.text_hash(body)}
    )


def _message_approved(db: Session, message: Message) -> bool:
    from backend.updates import compose

    hashes = {t["id"]: t["hash"] for t in compose.templates() if t["lang"] == message.lang}
    return contract.approved(db, message.templates, message.lang, hashes)


# -- queueing --------------------------------------------------------------------------------------------------------


def _row(db: Session, message_id: str, channel: str) -> UpdateSend | None:
    return db.scalar(select(UpdateSend).where(UpdateSend.dedup_key == send_key(message_id, channel)))


def _queue(db: Session, stored: UpdateMessage, channel: str, at: datetime, *, fallback: bool = False) -> None:
    if _row(db, stored.id, channel) is not None:
        return
    db.add(UpdateSend(
        user_id=stored.user_id, message_id=stored.id, dedup_key=send_key(stored.id, channel), channel=channel,
        category="marketing", code=stored.kind, lang=stored.lang,
        params_enc=encrypt({"fallback": True}) if fallback else None, send_after=at, created_at=at))  # fmt: skip
    db.flush()


def enqueue(db: Session, message_id: str, at: datetime | None = None) -> list[str]:
    at = at or now()
    stored = db.get(UpdateMessage, message_id)
    if stored is None or stored.profile_id not in contract.eligible_profiles(db, stored.user_id, at):
        return []
    channels = contract.allowed_channels(db, stored.user_id, at)
    if "whatsapp" in channels and not decrypt(stored.data_enc).get("whatsapp_template"):
        # a digest or a birthday message with no change in it (S2.5, S2.6)
        channels = [c for c in channels if c != "whatsapp"]
    for channel in channels:
        _queue(db, stored, channel, at)
    if stored.status != "sent":
        stored.status = "queued" if channels else "skipped"
    return channels


def _may_email(db: Session, user: User, at: datetime) -> bool:
    """Email as a fallback: chosen or not, but never without its consent and an open channel."""
    return bool(
        user.email_enc
        and contract.channel_open(db, "email")
        and contract.has_consent(db, user.id, contract.CONSENT_OF["email"])
        and not email_providers.suppressed(db, decrypt(user.email_enc))
    )


def _standing(db: Session, user: User, at: datetime) -> bool:
    return bool(
        user.delete_after is None
        and "updates" in contract.grants(db, user.id, at)
        and not contract.preferences(db, user.id).paused(at)
        and contract.has_consent(db, user.id, "storage")
    )


def _fall_back(db: Session, row: UpdateSend, at: datetime) -> None:
    """S3.4: the same content in the app and by email. Never SMS."""
    stored = db.get(UpdateMessage, row.message_id) if row.message_id else None
    user = db.get(User, row.user_id)
    if stored is None or user is None or not _standing(db, user, at):
        return
    if row.channel != "app":
        _queue(db, stored, "app", at, fallback=True)
    if row.channel != "email" and _may_email(db, user, at):
        _queue(db, stored, "email", at, fallback=True)


# -- sending ---------------------------------------------------------------------------------------------------------


def _skip(db: Session, row: UpdateSend, reason: str) -> None:
    row.status, row.error = "skipped", reason
    db.commit()


def _defer(db: Session, row: UpdateSend, until: datetime) -> None:
    row.send_after = until
    db.commit()


def run_one(db: Session, at: datetime | None = None) -> bool:
    at = at or now()
    query = (select(UpdateSend).where(UpdateSend.status == "queued", UpdateSend.send_after <= at)
             .order_by(UpdateSend.send_after, UpdateSend.id).limit(1))  # fmt: skip
    if db.bind.dialect.name == "postgresql":
        query = query.with_for_update(skip_locked=True)
    row = db.scalars(query).first()
    if row is None:
        db.rollback()
        return False
    _process(db, row, at)
    return True


def _process(db: Session, row: UpdateSend, at: datetime) -> None:
    user = db.get(User, row.user_id)
    if user is None:
        return _skip(db, row, "gone")
    if at - row.created_at > MAX_AGE:
        return _skip(db, row, "expired")
    state = _state(db, row.channel)
    if state is not None and (
        state.killed or (row.channel == "whatsapp" and row.category == "marketing" and state.marketing_paused)
    ):
        return _defer(db, row, at + timedelta(hours=1))
    if row.message_id and not enabled(db, "subscriptions"):
        return _defer(db, row, at + timedelta(hours=1))
    settings = db.get(NotificationSettings, row.user_id)
    if row.category != "account" and row.message_id and notices.quiet(settings, at):
        return _defer(db, row, notices.quiet_end(settings, at))
    if row.message_id is None:
        return _notice(db, row, user, at)
    # A quiet period (distress): an update message is not sent out. It stays on the app page and in the inbox.
    if row.category == "marketing" and row.channel != "app" and guard.marketing_quiet(db, user.id):
        return _skip(db, row, "quiet")
    stored = db.get(UpdateMessage, row.message_id)
    if stored is None or user.delete_after is not None:
        return _skip(db, row, "gone")
    if stored.profile_id not in contract.eligible_profiles(db, user.id, at):
        return _skip(db, row, "notAllowed")
    fallback = bool(row.params_enc and decrypt(row.params_enc).get("fallback"))
    if fallback:
        allowed = _standing(db, user, at) and (row.channel == "app" or _may_email(db, user, at))
    else:
        allowed = row.channel in contract.allowed_channels(db, user.id, at)
    if not allowed:
        return _skip(db, row, "notAllowed")
    message = Message.model_validate(decrypt(stored.data_enc))
    if not _message_approved(db, message):
        return _defer(db, row, at + timedelta(hours=6))
    {"app": _app, "email": _email, "whatsapp": _whatsapp}[row.channel](db, row, user, stored, message, at)


def _claim(db: Session, row: UpdateSend, at: datetime) -> None:
    row.status, row.sent_at, row.error = "sent", at, ""
    row.attempts += 1
    db.commit()


def ref_key(ref: str) -> str | None:
    """A provider's message id is kept only as a keyed hash: WhatsApp's holds the phone number."""
    return keyed_hash("ref:" + ref) if ref else None


def owner_of(db: Session, ref: str) -> str | None:
    if not ref:
        return None
    return db.scalar(select(UpdateSend.user_id).where(UpdateSend.provider_ref == ref_key(ref)).limit(1))


def user_of(db: Session, sender: str) -> str | None:
    return db.scalar(select(User.id).where(User.phone_hash == phone_key("+" + sender.lstrip("+"))))


def _done(db: Session, row: UpdateSend, ref: str) -> None:
    row.provider_ref = ref_key(ref)
    stored = db.get(UpdateMessage, row.message_id) if row.message_id else None
    if stored is not None:
        stored.status = "sent"
    db.commit()


def _failed(db: Session, row: UpdateSend, error: ProviderError, at: datetime) -> None:
    log.warning("update send failed on %s: %s", row.channel, error.code)
    row.error, row.sent_at = error.code[:32], None
    if row.channel == "whatsapp" and error.code == CAPPED:
        _capped(db, row, at)
    elif not error.permanent and row.attempts < config()["send"]["retries"]:
        row.status, row.send_after = "queued", at + timedelta(minutes=config()["send"]["retry_minutes"] * row.attempts)
    else:
        row.status = "failed"
        _fall_back(db, row, at)
    db.commit()


def _capped(db: Session, row: UpdateSend, at: datetime) -> None:
    """Error 131049: nothing more of marketing to this user for 24 hours; app and email carry the content."""
    row.status, row.error = "fallback", CAPPED
    user = db.get(User, row.user_id)
    if user is not None and user.phone_enc:
        hours = config()["whatsapp"]["retry_block_hours"]
        contact_of(db, user.id, decrypt(user.phone_enc)).marketing_retry_after = at + timedelta(hours=hours)
    _fall_back(db, row, at)


def _app(db: Session, row: UpdateSend, user: User, stored: UpdateMessage, message: Message, at: datetime) -> None:
    params = {"message_id": stored.id, "profile_id": stored.profile_id}
    notices.notify(db, user.id, "alerts", MESSAGE_CODE, params, copies=(), push=False)
    _claim(db, row, at)
    _done(db, row, "")
    _push(db, user, stored, message, at)


def _push(db: Session, user: User, stored: UpdateMessage, message: Message, at: datetime) -> None:
    # Pending FCM keys (B813): the app does not register devices yet, and a push carries a general line only, without
    # Message.short, the message id or a link.
    settings = db.get(NotificationSettings, user.id)
    devices = list(db.scalars(select(Device).where(Device.user_id == user.id)))
    if guard.marketing_quiet(db, user.id):
        return
    if not devices or not contract.channel_open(db, "push") or _row(db, stored.id, "push") is not None:
        return
    if not notices._wanted(db, user.id, "alerts", settings):
        return
    row = UpdateSend(user_id=user.id, message_id=stored.id, dedup_key=send_key(stored.id, "push"), channel="push",
                     category="marketing", code=stored.kind, lang=stored.lang, attempts=0,
                     send_after=at, created_at=at)  # fmt: skip
    db.add(row)
    _claim(db, row, at)
    reached, error = 0, ""
    for device in devices:
        try:
            token = decrypt(device.token_enc)
            notices.get_push().send(token, device.platform, "alerts", message.push_code, stored.lang)
            reached += 1
        except ProviderError as refused:
            error = refused.code[:32]
            if refused.code == "unregistered":
                db.delete(device)
        except Exception as other:  # the inbox row is already kept
            error = type(other).__name__[:32]
    if not reached:
        row.status, row.sent_at, row.error = "failed", None, error
    db.commit()


def _bodies(message: Message, user_id: str, lang: str) -> tuple[str, str]:
    """Plain and HTML. Private blocks stay on the app page (S2.3)."""
    shown = [b for b in message.blocks if not b.private]
    plain, html = [], []
    for block in shown:
        parts = [p for p in (block.heading, block.text, block.source and f"({block.source})") if p]
        plain.append("\n".join(parts))
        heading = f"<h3>{escape(block.heading)}</h3>" if block.heading else ""
        source = f"<br><small>{escape(block.source)}</small>" if block.source else ""
        html.append(f"{heading}<p>{escape(block.text)}{source}</p>")
    if len(shown) < len(message.blocks):
        more = contract.text("delivery", "moreInApp", lang)
        plain.append(more)
        html.append(f"<p>{escape(more)}</p>")
    link, read = contract.app_link(message.link_path), contract.text("delivery", "readInApp", lang)
    stop = contract.text("delivery", "unsubscribeLink", lang)
    url = email_providers.unsubscribe_url(user_id, "updates")
    plain.append(f"{read}: {link}\n\n{stop}: {url}")
    html.append(f'<p><a href="{escape(link)}">{escape(read)}</a></p><p><small><a href="{escape(url)}">'
                f"{escape(stop)}</a></small></p>")  # fmt: skip
    head = f'<!doctype html><html lang="{lang}"><body><h2>{escape(message.title)}</h2>'
    return "\n\n".join([message.title, *plain]), head + "".join(html) + "</body></html>"


def _email(db: Session, row: UpdateSend, user: User, stored: UpdateMessage, message: Message, at: datetime) -> None:
    address = decrypt(user.email_enc)
    if email_providers.suppressed(db, address):
        row.status, row.error = "failed", "suppressed"
        _fall_back(db, row, at)
        return db.commit()
    if not message.link_path:
        message.link_path = f"/updates/{stored.id}"
    headers = email_providers.unsubscribe_headers(user.id, "updates")
    if headers is None:  # no update mail leaves without the one-click header
        return _skip(db, row, "noPublicUrl")
    plain, html = _bodies(message, user.id, stored.lang)
    _claim(db, row, at)
    try:
        attachments = None
        if message.pdf:
            from backend.updates import compose

            attachments = [Attachment(filename="varshaphal.pdf", content=compose.pdf_of(message))]
        ref = email_providers.provider().send(address, message.title, plain, html, headers, attachments)
    except ProviderError as error:
        return _failed(db, row, error, at)
    except Exception as error:  # no address or text in logs
        return _failed(db, row, ProviderError(type(error).__name__[:32]), at)
    _done(db, row, ref)


def _wa_wait(db: Session, row: UpdateSend, contact: WhatsAppContact, at: datetime) -> datetime | None:
    """When the limits allow this send; None = now."""
    limits, day = config()["whatsapp"], timedelta(hours=24)
    if row.category == "marketing":
        since = at - day
        if contact.last_inbound_at and contact.last_inbound_at > since:
            since = contact.last_inbound_at  # a reply opens the allowance again
        times = list(db.scalars(select(UpdateSend.sent_at).where(
            UpdateSend.user_id == row.user_id, UpdateSend.channel == "whatsapp", UpdateSend.category == "marketing",
            UpdateSend.status.in_(OUT), UpdateSend.sent_at > since).order_by(UpdateSend.sent_at)))  # fmt: skip
        if len(times) >= limits["marketing_per_user_24h"]:
            return times[0] + day
    state = _state(db, "whatsapp")
    limit = state.daily_limit if state is not None and state.daily_limit is not None else limits["daily_unique_users"]
    reached = set(db.scalars(select(UpdateSend.user_id).where(
        UpdateSend.channel == "whatsapp", UpdateSend.category != "service", UpdateSend.status.in_(OUT),
        UpdateSend.sent_at > at - day).distinct()))  # fmt: skip
    if row.user_id not in reached and len(reached) >= limit:
        return at + timedelta(hours=1)
    return None


def _stopped(db: Session, contact: WhatsAppContact) -> bool:
    """STOP stands until consent is given again."""
    if contact.stopped_at is None:
        return False
    return db.scalar(select(Consent.id).where(
        Consent.user_id == contact.user_id, Consent.purpose == "whatsapp_updates", Consent.withdrawn_at.is_(None),
        Consent.given_at > contact.stopped_at).limit(1)) is None  # fmt: skip


def _whatsapp(db: Session, row: UpdateSend, user: User, stored: UpdateMessage, message: Message,
              at: datetime) -> None:  # fmt: skip
    phone = decrypt(user.phone_enc)
    contact = contact_of(db, user.id, phone)
    if _stopped(db, contact):
        return _skip(db, row, "stopped")
    if contact.marketing_retry_after and contact.marketing_retry_after > at:
        row.status, row.error = "fallback", CAPPED
        _fall_back(db, row, at)
        return db.commit()
    name = message.whatsapp_template
    if name not in whatsapp.templates():
        return _skip(db, row, "noTemplate")
    if not _wa_approved(db, name, stored.lang):
        return _defer(db, row, at + timedelta(hours=6))
    if wait := _wa_wait(db, row, contact, at):
        return _defer(db, row, wait)
    values = dict(message.whatsapp_vars)
    values["link"] = contract.app_link(message.link_path or f"/updates/{stored.id}")
    variables = [values.get(v, "").strip() for v in whatsapp.templates()[name]["variables"]]
    row.code = whatsapp.review_id(name)
    _deliver(db, row, phone, name, variables, at)


def _deliver(db: Session, row: UpdateSend, phone: str, name: str, variables: list[str], at: datetime) -> None:
    provider = whatsapp.provider()
    _claim(db, row, at)
    try:
        if provider is None:
            raise ProviderError("notConfigured", permanent=True)
        if not all(variables):
            raise ProviderError("missingVariable", permanent=True)
        ref = provider.send_template(phone, name, row.lang, variables)
    except ProviderError as error:
        return _failed(db, row, error, at)
    except Exception as error:
        return _failed(db, row, ProviderError(type(error).__name__[:32]), at)
    _done(db, row, ref)


def _notice(db: Session, row: UpdateSend, user: User, at: datetime) -> None:
    """A utility WhatsApp of service_notice()."""
    if not (user.phone_enc and contract.channel_open(db, "whatsapp")
            and contract.has_consent(db, user.id, "whatsapp_updates")):  # fmt: skip
        return _skip(db, row, "notAllowed")
    phone = decrypt(user.phone_enc)
    contact = contact_of(db, user.id, phone)
    if _stopped(db, contact):
        return _skip(db, row, "stopped")
    name = f"notice_{row.code}"
    if name not in whatsapp.templates():
        return _skip(db, row, "noTemplate")
    if not _wa_approved(db, name, row.lang):
        return _defer(db, row, at + timedelta(hours=6))
    if wait := _wa_wait(db, row, contact, at):
        return _defer(db, row, wait)
    path = decrypt(row.params_enc)["path"] if row.params_enc else NOTICE_PAGE.get(row.code, "/updates")
    _deliver(db, row, phone, name, [contract.app_link(path)], at)


def service_notice(db: Session, user_id: str, code: str, params: dict, category: str) -> None:
    """Inbox, push and email by notify; the utility WhatsApp by this queue. The caller commits."""
    notices.notify(db, user_id, category, code, params, copies=("email",))
    user = db.get(User, user_id)
    if not (user and user.phone_enc and contract.channel_open(db, "whatsapp")
            and contract.has_consent(db, user_id, "whatsapp_updates")
            and notices._wanted(db, user_id, category, db.get(NotificationSettings, user_id))):  # fmt: skip
        return
    at, settings = now(), db.get(NotificationSettings, user_id)
    after = notices.quiet_end(settings, at) if category != "account" and notices.quiet(settings, at) else at
    invite = str(params.get("invite_url", "")).partition("#")[2]
    db.add(UpdateSend(user_id=user_id, channel="whatsapp", category="utility", code=code, lang=user.lang or "mr",
                      params_enc=encrypt({"path": invite}) if invite else None, send_after=after,
                      created_at=at))  # fmt: skip


# -- what the providers report ---------------------------------------------------------------------------------------


def seen(db: Session, provider: str, event_id: str, user_id: str | None = None) -> bool:
    """True when this event was handled; otherwise it is recorded with the caller's next commit."""
    key = (provider, keyed_hash("event:" + event_id))
    if db.get(ProviderEvent, key) is not None:
        return True
    db.add(ProviderEvent(provider=key[0], event_id=key[1], user_id=user_id))
    db.flush()
    return False


def delivery_status(db: Session, ref: str, status: str, error: str = "", at: datetime | None = None) -> None:
    """A provider's word on one send; it never moves a send backwards. The caller commits."""
    at = at or now()
    row = db.scalar(select(UpdateSend).where(UpdateSend.provider_ref == ref_key(ref)).limit(1)) if ref else None
    if row is None:
        return
    if status == "failed":
        if row.status not in ("queued", "sent"):
            return
        if error == CAPPED and row.channel == "whatsapp":
            _capped(db, row, at)
        else:
            row.status, row.error = "failed", error[:32]
            _fall_back(db, row, at)
    elif status in ORDER and row.status in ORDER and ORDER[status] > ORDER[row.status]:
        row.status = status


# -- WhatsApp: inbound -----------------------------------------------------------------------------------------------


SHORT_STOP = 4  # words


def _words(text: str) -> list[str]:
    return [w.casefold() for w in re.split(r"[\s.!,?।:;\"'“”*_()-]+", text) if w]


def _is_stop(text: str) -> bool:
    """A message that opens with a stop word ("STOP marriage messages"), or a short one that holds it ("please
    stop"). A short question ("will this stop?") is not one."""
    words, stop = _words(text), config()["whatsapp"]["stop_words"]
    if not words:
        return False
    return words[0] in stop or (len(words) <= SHORT_STOP and "?" not in text and any(w in stop for w in words))


def _is_confirm(text: str) -> bool:
    """"yes", "जी हाँ", "ok yes", "sure": a yes word, with nothing but polite words beside it."""
    words, cfg = _words(text), config()["whatsapp"]
    return any(w in cfg["confirm_words"] for w in words) and all(
        w in cfg["confirm_words"] or w in cfg["polite_words"] for w in words)  # fmt: skip


def _is_small_talk(text: str) -> bool:
    """Thanks, "ok", greetings, a yes or no, a lone emoji: not a question."""
    cfg = config()["whatsapp"]
    known = {w for key in ("confirm_words", "polite_words", "decline_words", "small_talk_words") for w in cfg[key]}
    return all(w in known or not any(c.isalnum() for c in w) for w in _words(text))


def _is_decline(text: str) -> bool:
    return bool(set(_words(text)) & set(config()["whatsapp"]["decline_words"])) and _is_small_talk(text)


def _send_text(db: Session, row: UpdateSend, phone: str, text: str) -> None:
    """A reply inside the 24-hour window, once: the row is committed before the call."""
    provider = whatsapp.provider()
    row.status, row.sent_at = "sent", row.created_at
    db.add(row)
    db.commit()
    try:
        if provider is None:
            raise ProviderError("notConfigured", permanent=True)
        row.provider_ref = ref_key(provider.send_text(phone, text))
    except ProviderError as error:
        row.status, row.error, row.sent_at = "failed", error.code[:32], None
    db.commit()


def _reply_row(user: User, code: str, at: datetime) -> UpdateSend:
    return UpdateSend(user_id=user.id, channel="whatsapp", category="service", code=code, lang=user.lang or "mr",
                      send_after=at, created_at=at)  # fmt: skip


def _count_reply(db: Session, phone: str, at: datetime) -> None:
    key = (phone_key(phone), at.strftime("%Y-%m"))
    row = db.get(WhatsAppUsage, key)
    if row is None:
        row = WhatsAppUsage(phone_hash=key[0], month=key[1], service_replies=0, charged_replies=0)
        db.add(row)
    row.service_replies += 1
    if row.service_replies > config()["whatsapp"]["service_free_replies_per_month"]:
        row.charged_replies += 1


def _stop(db: Session, user: User | None, phone: str, at: datetime) -> None:
    on = contract.channel_open(db, "whatsapp")
    if user is None:  # nothing of ours to turn off; still confirm, but not again and again
        db.commit()
        provider = whatsapp.provider()
        if provider is not None and on and limiter.allow(f"wa-stop:{phone_key(phone)}", 1):
            try:
                provider.send_text(phone, contract.text("delivery", "stopConfirm", "en"))
            except ProviderError as error:
                log.warning("stop confirmation failed: %s", error.code)
        return
    consents = list(db.scalars(select(Consent).where(
        Consent.user_id == user.id, Consent.purpose.in_(("whatsapp", "whatsapp_updates")),
        Consent.withdrawn_at.is_(None))))  # fmt: skip
    for consent in consents:
        consent.withdrawn_at = at
    contact = contact_of(db, user.id, phone)
    repeated = contact.stopped_at is not None and not consents
    contact.stopped_at = contact.last_inbound_at = at
    contact.pending_enc = contact.pending_at = None
    waiting = select(UpdateSend).where(UpdateSend.user_id == user.id, UpdateSend.channel == "whatsapp",
                                       UpdateSend.status == "queued")  # fmt: skip
    for queued in db.scalars(waiting):
        queued.status, queued.error = "skipped", "stopped"
    if repeated or not on:
        return db.commit()
    text = contract.text("delivery", "stopConfirm", user.lang or "mr")
    _send_text(db, _reply_row(user, "stopConfirm", at), phone, text)


def _throttled(db: Session, user_id: str, at: datetime) -> bool:
    sent = db.scalar(select(func.count()).select_from(UpdateSend).where(
        UpdateSend.user_id == user_id, UpdateSend.channel == "whatsapp", UpdateSend.category == "service",
        UpdateSend.created_at > at - timedelta(hours=1)))  # fmt: skip
    return sent >= config()["whatsapp"]["replies_per_hour"]


def _reply_to(db: Session, user: User, contact: WhatsAppContact, message_id: str, text: str,
              at: datetime, distress: bool) -> str:  # fmt: skip
    """The answer to one message; "" = none. A written question is counted only after the person says yes, and never
    in distress or in the quiet period after it: no question is spent and nothing is offered then."""
    questions = contract._part("subscription")
    care = i18n.t("careMessage", contract.preferences(db, user.id).lang)
    if distress or questions.in_distress(text):  # never held back, never counted
        contact.pending_enc = contact.pending_at = None
        return care
    window = timedelta(hours=config()["whatsapp"]["window_hours"])
    waiting = bool(contact.pending_enc) and contact.pending_at > at - window
    if guard.marketing_quiet(db, user.id):
        contact.pending_enc = contact.pending_at = None
        ignored = not waiting and _is_small_talk(text)
        return "" if ignored or _throttled(db, user.id, at) else care
    if _is_confirm(text):
        if not waiting:
            return ""
        asked = decrypt(contact.pending_enc)
        contact.pending_enc = contact.pending_at = None
        return contract.ask_question(db, user.id, asked["text"], key=asked["key"], channel="whatsapp")
    if waiting and _is_decline(text):
        contact.pending_enc = contact.pending_at = None
        return ""
    if not waiting and _is_small_talk(text):
        return ""
    if _throttled(db, user.id, at):
        return ""
    # A waiting question is never replaced: whatever else arrives, the same question is asked about again. To ask a
    # different one the person first says no.
    asked = decrypt(contact.pending_enc) if waiting else {"text": text, "key": message_id}
    left = questions.quota_of(db, user.id) - questions.used_questions(db, user.id)
    if left <= 0:  # nothing can be counted: the reply says why
        return contract.ask_question(db, user.id, asked["text"], key=message_id, channel="whatsapp")
    if not waiting:
        contact.pending_enc, contact.pending_at = encrypt(asked), at
    lang = contract.preferences(db, user.id).lang
    return fill(contract.text("delivery", "confirmQuestion", lang), lang, left=left, question=asked["text"][:200])


def inbound(db: Session, sender: str, message_id: str, text: str, at: datetime | None = None) -> None:
    """One message a person wrote to our number. Commits."""
    at = at or now()
    phone = "+" + sender.lstrip("+")
    user = db.scalar(select(User).where(User.phone_hash == phone_key(phone)))
    # every text of a customer is screened, whatever is open (a STOP too): distress starts the quiet period
    distress = user is not None and guard.screen_user_text(db, user.id, text).distress
    if _is_stop(text):
        _stop(db, user, phone, at)
        in_care = user is not None and (distress or contract._part("subscription").in_distress(text))
        if in_care and contract.channel_open(db, "whatsapp"):
            _count_reply(db, phone, at)
            care = i18n.t("careMessage", contract.preferences(db, user.id).lang)
            _send_text(db, _reply_row(user, "care", at), phone, care)
        return
    if user is None:
        return db.commit()
    contact = contact_of(db, user.id, phone)
    contact.last_inbound_at = at
    if distress:
        contact.pending_enc = contact.pending_at = None
    if not (text.strip() and enabled(db, "subscriptions") and contract.channel_open(db, "whatsapp")
            and contract.has_consent(db, user.id, "whatsapp_updates")):  # fmt: skip
        return db.commit()
    reply = _reply_to(db, user, contact, message_id, text.strip()[:1000], at, distress)
    if not reply:
        return db.commit()
    _count_reply(db, phone, at)
    _send_text(db, _reply_row(user, "answer", at), phone, reply)


# -- family invitations (S6.2) ---------------------------------------------------------------------------------------


def reaches(db: Session, contact: str) -> bool:
    """Whether the channel of this contact is on."""
    return contract.channel_open(db, "email" if "@" in contact else "whatsapp")


def _to_contact(db: Session, contact: str, subject: str, text: str, name: str, lang: str, value: str) -> None:
    """Straight to the person, who need have no account. Raises ProviderError."""
    if not reaches(db, contact):
        raise ProviderError("channelOff", permanent=True)
    if "@" in contact:
        if email_providers.suppressed(db, contact):
            raise ProviderError("suppressed", permanent=True)
        email_providers.provider().send(contact, subject, text)
        return
    provider = whatsapp.provider()
    if provider is None or (name != whatsapp.AUTH_TEMPLATE and not _wa_approved(db, name, lang)):
        raise ProviderError("notConfigured", permanent=True)
    provider.send_template(contact, name, lang, [value])


def send_invite(db: Session, contact: str, link: str, lang: str, inviter: str) -> None:
    subject = contract.text("delivery", "inviteSubject", lang)
    text = f"{fill(contract.text('delivery', 'inviteBody', lang), lang, inviter=inviter)}\n\n{link}"
    _to_contact(db, contact, subject, text, "notice_memberInvite", lang, link)


def send_invite_code(db: Session, contact: str, code: str, lang: str) -> None:
    subject = contract.text("delivery", "inviteSubject", lang)
    text = f"{contract.text('delivery', 'inviteCode', lang)} {code}"
    _to_contact(db, contact, subject, text, whatsapp.AUTH_TEMPLATE, lang, code)


# -- WhatsApp: the number --------------------------------------------------------------------------------------------

TIERS = {"TIER_50": 50, "TIER_250": 250, "TIER_1K": 1000, "TIER_2K": 2000, "TIER_10K": 10_000,
         "TIER_100K": 100_000, "TIER_UNLIMITED": 1_000_000_000}  # fmt: skip


def _alert_admins(db: Session, code: str) -> None:
    ids = set(db.scalars(select(UserRole.user_id).where(UserRole.role == "admin")))
    if hashes := admin_hashes():
        ids |= set(db.scalars(select(User.id).where(User.email_hash.in_(hashes), User.email_proven)))
    for user_id in ids:
        notices.notify(db, user_id, "account", code, copies=())


def number_update(db: Session, quality: str = "", tier: str = "") -> None:
    """Meta's quality rating (green, yellow, red) and messaging tier. Low quality pauses marketing until an admin
    lifts it. The caller commits."""
    row = _state(db, "whatsapp")
    if row is None:
        row = ChannelState(channel="whatsapp", killed=False, marketing_paused=False, quality="")
        db.add(row)
    if tier in TIERS:
        row.daily_limit = TIERS[tier]
    if quality:
        row.quality = quality
        if quality == "red" and not row.marketing_paused:
            row.marketing_paused = True
            log.error("WhatsApp quality is low: marketing sends are paused")
            _alert_admins(db, "whatsappQualityLow")
    row.updated_at = now()


def template_status(db: Session, name: str, lang: str, status: str) -> None:
    """Meta's answer on a submitted template. The caller commits."""
    if name not in whatsapp.templates() or lang not in contract.LANGS:
        return
    template_id = whatsapp.review_id(name)
    contract.register_template(db, template_id, lang, whatsapp.templates()[name]["body"][lang])
    db.get(UpdateTemplate, (template_id, lang)).meta_status = status.lower()[:16]


def unsubscribe(db: Session, user_id: str, scope: str) -> None:
    """Stop one kind of email. Commits. Works with every module off."""
    user = db.get(User, user_id)
    if user is None:
        return
    at = now()
    purpose = {"updates": "email_updates", "offers": "marketing"}.get(scope)
    if purpose:
        for consent in db.scalars(select(Consent).where(
                Consent.user_id == user_id, Consent.purpose == purpose, Consent.withdrawn_at.is_(None))):  # fmt: skip
            consent.withdrawn_at = at
    if scope == "updates":
        for queued in db.scalars(select(UpdateSend).where(
                UpdateSend.user_id == user_id, UpdateSend.channel == "email", UpdateSend.status == "queued",
                UpdateSend.message_id.is_not(None))):  # fmt: skip
            queued.status, queued.error = "skipped", "unsubscribed"
    else:
        settings = db.get(NotificationSettings, user_id)
        if settings is None:
            settings = NotificationSettings(user_id=user_id, categories="{}", utc_offset_minutes=330)
            db.add(settings)
        categories = json.loads(settings.categories)
        categories[scope] = False
        settings.categories = json.dumps(categories)
    db.commit()
