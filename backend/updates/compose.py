"""S2: composition, merge and cap, digest, birthday PDF, review gate. Owner: agent B.

The worker calls run_one() until it answers False: it keeps the templates registered, releases held messages whose
templates were approved, and plans one eligible profile a day (planner.plan_month, messages.Writer)."""

import html
import logging
import uuid
from datetime import date, datetime, timedelta
from functools import lru_cache

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app import alerts, pdf
from backend.app.db import Profile, User, now
from backend.app.flags import enabled
from backend.app.money.models import Entitlement
from backend.app.schemas import BirthData
from backend.app.security import decrypt, encrypt
from backend.audience import reader_of_profile
from backend.updates import contract, whatsapp
from backend.updates.contract import LANGS, MESSAGE_KINDS, Event, Message
from backend.updates.messages import Writer, disclaimer, validate
from backend.updates.models import UpdateMessage, UpdateSend, UpdateState, UpdateTemplate
from backend.updates.planner import month_end, plan_month
from engine import BirthInput, compute_chart

log = logging.getLogger(__name__)
CATCH_UP_DAYS = 3  # a send day the worker missed is still served this long
STALE_DAYS = 14  # a held message older than this is dropped, not sent late


# -- templates (S2.7) ------------------------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _templates() -> tuple[dict, ...]:
    table = contract._texts("compose")
    out = []
    for kind in MESSAGE_KINDS:
        for lang in LANGS:
            keys = [k for k in table if k.startswith((f"{kind}.", "shared.", "short."))]
            body = "\n".join(f"{k}: {table[k][lang]}" for k in keys) + f"\ndisclaimer: {disclaimer(lang)}"
            out.append({"id": f"update_{kind}", "lang": lang, "body": body, "hash": contract.text_hash(body)})
    return tuple(out)


def templates() -> list[dict]:
    """[{"id", "lang", "body", "hash"}] of every text the owner approves: one message template per kind and language,
    and the WhatsApp templates of config/whatsapp_templates.yaml (ids "wa:<name>")."""
    return [dict(t) for t in _templates()] + whatsapp.review_rows()


def register(db: Session) -> None:
    """New and changed texts wait for review."""
    known = {(r.template_id, r.lang): r.body_hash for r in db.scalars(select(UpdateTemplate))}
    changed = [t for t in templates() if known.get((t["id"], t["lang"])) != t["hash"]]
    if not changed:
        return
    for t in changed:
        contract.register_template(db, t["id"], t["lang"], t["body"])
    try:
        db.commit()
    except IntegrityError:  # another worker registered them
        db.rollback()


def _approved(db: Session, message: Message) -> bool:
    hashes = {t["id"]: t["hash"] for t in _templates() if t["lang"] == message.lang}
    return contract.approved(db, message.templates, message.lang, hashes)


def _send(db: Session, row: UpdateMessage, at: datetime) -> None:
    """Queue a message whose templates are approved. The caller commits."""
    row.status = "planned"
    db.flush()
    channels = contract.enqueue(db, row.id, at)
    if row.status == "planned":
        row.status = "queued" if channels else "skipped"


def _release(db: Session, today: date, at: datetime) -> bool:
    """Held messages whose templates are now approved."""
    query = select(UpdateTemplate).where(UpdateTemplate.status == "approved")
    ready = {(r.template_id, r.lang) for r in db.scalars(query)}
    old = db.execute(update(UpdateMessage).where(
        UpdateMessage.status == "held", UpdateMessage.send_on < today - timedelta(days=STALE_DAYS))
        .values(status="skipped")).rowcount  # fmt: skip
    if old:
        db.commit()
    if not ready:
        return False
    pairs = [and_(UpdateMessage.kind == i.removeprefix("update_"), UpdateMessage.lang == lang) for i, lang in ready]
    query = select(UpdateMessage).where(UpdateMessage.status == "held", UpdateMessage.send_on <= today, or_(*pairs))
    for row in db.scalars(query.order_by(UpdateMessage.send_on, UpdateMessage.id)):
        try:
            message = Message.model_validate(decrypt(row.data_enc))
        except Exception as error:
            log.warning("a held message could not be read: %s", type(error).__name__)
            row.status = "skipped"
            db.commit()
            return True
        if _approved(db, message):  # a merged message needs the templates of all its events
            _send(db, row, at)
            db.commit()
            return True
    return False


# -- planning --------------------------------------------------------------------------------------------------


def _due(db: Session, today: date, at: datetime) -> Profile | None:
    """A profile of an account with updates that was not looked at today."""
    holders = select(Entitlement.user_id).where(
        Entitlement.key == "updates", Entitlement.expires_at > at, Entitlement.revoked_at.is_(None))  # fmt: skip
    query = (select(Profile).outerjoin(UpdateState, UpdateState.profile_id == Profile.id)
             .where(Profile.user_id.in_(holders),
                    or_(UpdateState.profile_id.is_(None), UpdateState.checked_on < today))
             .order_by(Profile.id).limit(1))  # fmt: skip
    return db.scalars(query).first()


def _claim(db: Session, profile_id: str, user_id: str, today: date, eligible: bool) -> bool:
    """Mark the profile as looked at today before any work, so that only one worker plans it. `since` is the first
    day it was planned as eligible: nothing before it is sent."""
    state = db.get(UpdateState, profile_id)
    if state is None:
        data = {"since": today.isoformat() if eligible else "", "used": []}
        db.add(UpdateState(profile_id=profile_id, user_id=user_id, checked_on=today, data_enc=encrypt(data)))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return False
        return True
    taken = db.execute(update(UpdateState).where(UpdateState.profile_id == profile_id, UpdateState.checked_on < today)
                       .values(checked_on=today)).rowcount  # fmt: skip
    db.commit()
    return taken == 1


def _plan(db: Session, profile_id: str, user_id: str, relation: str, data_enc: str, today: date,
          at: datetime) -> None:  # fmt: skip
    state = db.get(UpdateState, profile_id, populate_existing=True)
    user = db.get(User, user_id)
    prefs = contract.preferences(db, user_id)
    if state is None or user.delete_after is not None or prefs.paused(at):
        return
    if not contract.has_consent(db, user_id, "storage"):
        return
    memory = decrypt(state.data_enc)
    if not memory.get("since"):
        memory["since"] = today.isoformat()
    profile = decrypt(data_enc)
    chart = compute_chart(BirthInput(**BirthData(**profile["birth"]).model_dump()))
    start = max(today.replace(day=1), date.fromisoformat(memory["since"]))
    horizon = contract.config()["messages"]["horizon_days"]
    events = alerts.upcoming(chart, start, horizon, detailed=True, topics=tuple(prefs.topics),
                             mercury=prefs.mercury_station)  # fmt: skip
    if "birthday" not in contract.grants(db, user_id, at):  # the annual chart is part of the higher plans
        events = [e for e in events if e.kind != "birthday"]
    name = str(profile.get("name", ""))
    named = relation != "self" or "family" in contract.grants(db, user_id, at)
    writer = Writer(chart, prefs.lang, name, seed=profile_id, person=name if named else "",
                    reader=reader_of_profile(profile, today))  # fmt: skip
    month = (UpdateMessage.profile_id == profile_id, UpdateMessage.send_on >= today.replace(day=1),
             UpdateMessage.send_on <= month_end(today))  # fmt: skip
    used = set(memory["used"])
    merge = timedelta(days=contract.config()["messages"]["merge_within_days"])
    for slot in plan_month(events, start, prefs.max_per_month):
        if not today - timedelta(days=CATCH_UP_DAYS) <= slot.send_on <= today:
            continue
        fresh = [(k, d) for k, d in slot.dues if f"{k}@{d.isoformat()}" not in used]
        slot.events = [e for e in slot.events if any(k == e.key for k, _ in fresh)]
        digest_key = f"digest@{slot.send_on:%Y-%m}"
        slot.digest = slot.digest and digest_key not in used
        if not (slot.events or slot.digest):
            continue
        keys = [f"{k}@{d.isoformat()}" for k, d in fresh] + ([digest_key] if slot.digest else [])
        count = db.scalar(select(func.count()).where(*month))
        last = db.scalar(select(func.max(UpdateMessage.send_on)).where(UpdateMessage.profile_id == profile_id))
        if count >= prefs.max_per_month or (last is not None and slot.send_on < last + merge):
            continue  # the cap, and no two messages closer than the merge window, across months too
        message_id = uuid.uuid4().hex
        message = writer.message(slot, events, message_id)
        if problems := validate(message):
            log.error("a composed message failed its checks: %s", problems[:3])
            continue
        row = UpdateMessage(id=message_id, user_id=user_id, profile_id=profile_id, kind=message.kind,
                            dedup_key=message.dedup_key, send_on=message.send_on, importance=message.importance,
                            lang=message.lang, status="held",
                            data_enc=encrypt(message.model_dump(mode="json")))  # fmt: skip
        if db.scalar(select(UpdateMessage.id).where(UpdateMessage.profile_id == profile_id,
                                                    UpdateMessage.dedup_key == row.dedup_key)):  # fmt: skip
            continue
        db.add(row)
        db.flush()
        if _approved(db, message):
            _send(db, row, at)
        used.update(keys)
    # keys of past months are of no more use
    memory["used"] = sorted(k for k in used if k.rsplit("@", 1)[1][:7] >= f"{today:%Y-%m}")
    state.data_enc = encrypt(memory)


def run_one(db: Session, at: datetime | None = None) -> bool:
    """Register templates, release one held message or plan one profile for today. False when nothing is left."""
    if not enabled(db, "subscriptions"):
        return False
    at = at or now()
    today = (at + timedelta(minutes=330)).date()  # India
    register(db)
    if _release(db, today, at):
        return True
    profile = _due(db, today, at)
    if profile is None:
        return False
    profile_id, user_id, data_enc = profile.id, profile.user_id, profile.data_enc
    relation = profile.relation
    eligible = profile_id in contract.eligible_profiles(db, user_id, at)
    if not _claim(db, profile_id, user_id, today, eligible) or not eligible:
        return True
    try:
        _plan(db, profile_id, user_id, relation, data_enc, today, at)
        db.commit()
    except Exception as error:  # one bad profile must not stop the others
        db.rollback()
        log.warning("updates could not be planned for one profile: %s", type(error).__name__)
    return True


# -- changed birth details ----------------------------------------------------------------------------------


def forget_unsent(db: Session, profile_id: str) -> None:
    """The birth details changed: what was not yet sent is composed again. What was sent stays, with the planner's
    memory of it, so that the month's cap is not opened again and nothing goes twice."""
    state = db.get(UpdateState, profile_id)
    unsent = db.scalars(select(UpdateMessage).where(UpdateMessage.profile_id == profile_id,
                                                    UpdateMessage.status != "sent")).all()  # fmt: skip
    freed = set()
    for message in unsent:
        data = decrypt(message.data_enc)
        month = f"{message.send_on:%Y-%m}"
        freed |= {f"{Event(**e).key}@{month}" for e in data.get("events", [])}  # every lead day of the month
        if message.send_on.day == contract.config()["messages"]["digest_day"]:
            freed.add(f"digest@{month}")
        db.execute(update(UpdateSend).where(UpdateSend.message_id == message.id, UpdateSend.status == "queued")
                   .values(status="skipped", error="birthChanged", params_enc=None))  # fmt: skip
        db.delete(message)
    if state:
        memory = decrypt(state.data_enc)
        memory["used"] = [k for k in memory["used"] if not any(k.startswith(f) for f in freed)]
        state.data_enc = encrypt(memory)


# -- the birthday PDF (S2.6) -----------------------------------------------------------------------------------


def html_of(message: Message) -> str:
    body = [f"<h1>{html.escape(message.title)}</h1>"]
    for b in (b for b in message.blocks if not b.private):  # the PDF leaves by email (S2.3)
        if b.heading:
            body.append(f"<h2>{html.escape(b.heading)}</h2>")
        source = f" <small>({html.escape(b.source)})</small>" if b.source else ""
        body.append(f'<p class="{b.part}">{html.escape(b.text)}{source}</p>')
    face = {"mr": "'Tiro mr'", "hi": "'Tiro hi'", "en": "'Inter'"}[message.lang]
    style = (f"{pdf._font_css()}@page{{size:A4;margin:18mm}}body{{font-family:{face},'Mukta',sans-serif;"
             "font-size:11.5pt;line-height:1.55;color:#1d1b20}h1{font-size:19pt}h2{font-size:13pt;margin-top:14pt}"
             "small{color:#5d5a63}.disclaimer{border-top:1px solid #ccc;padding-top:8pt;color:#5d5a63}")  # fmt: skip
    head = f'<head><meta charset="utf-8"><title>{html.escape(message.title)}</title><style>{style}</style></head>'
    return f'<!doctype html><html lang="{message.lang}">{head}<body>{"".join(body)}</body></html>'


def pdf_of(message: Message) -> bytes:
    """The PDF of a birthday message (contract.Message with pdf=True)."""
    return pdf.html_to_pdf(html_of(message), outline=True)
