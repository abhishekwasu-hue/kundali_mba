"""S7 admin API: the dashboard, the owner's template review, a user's send history and the channel kill switches.

None of it is behind the module flags: the owner reviews the templates before anything is switched on."""

from datetime import timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.db import Consent, User, now
from backend.app.deps import DB, require
from backend.app.flags import enabled
from backend.app.money import core
from backend.app.money.billing import audit
from backend.app.money.models import Payment, Refund, Subscription
from backend.updates import compose, contract
from backend.updates.models import (
    ChannelState,
    EmailSuppression,
    FreeSample,
    UpdateSend,
    UpdateTemplate,
    WhatsAppContact,
    WhatsAppUsage,
    WrittenQuestion,
)

router = APIRouter(prefix="/api/v1/admin/updates", tags=["updates"])
Manager = Annotated[User, require("admin", "updates.manage")]
Support = Annotated[User, require("support", "updates.view")]

# Estimated store and gateway fees for the dashboard (S4.6): web gateway about 2%, Play 15% on auto-renewing
# subscriptions, Apple 30% until the Small Business Program is enrolled. Invoices of the stores are the truth.
FEE_BPS = {"gateway": 200, "play": 1500, "storekit": 3000}
PAGE = 50


def _at(value) -> str | None:
    return value.isoformat() + "Z" if value else None


def _count(db: Session, column, *where) -> int:
    return db.scalar(select(func.count(column)).where(*where)) or 0


def _subscribers(db: Session) -> list[dict]:
    live = (Subscription.status == "active", Subscription.period_end > now())
    found = db.execute(select(Subscription.plan_id, Subscription.cancel_at_period_end, func.count())
                       .where(*live).group_by(Subscription.plan_id, Subscription.cancel_at_period_end))  # fmt: skip
    plans: dict[str, dict] = {}
    for plan_id, stopping, n in found:
        row = plans.setdefault(plan_id, {"plan_id": plan_id, "subscribers": 0, "cancelling": 0})
        row["subscribers"] += n
        row["cancelling"] += n if stopping else 0
    return [plans[key] for key in sorted(plans)]


def _sends(db: Session, since) -> list[dict]:
    table = {c: {"channel": c, **{s: 0 for s in contract.SEND_STATES}} for c in contract.SEND_CHANNELS}
    found = db.execute(select(UpdateSend.channel, UpdateSend.status, func.count())
                       .where(UpdateSend.created_at >= since)
                       .group_by(UpdateSend.channel, UpdateSend.status))  # fmt: skip
    for channel, status, n in found:
        if channel in table and status in table[channel]:
            table[channel][status] = n
    return list(table.values())


def _revenue(db: Session, since) -> list[dict]:
    paid = (Payment.product_type == "subscription", Payment.status.in_(core.PAID), Payment.created_at >= since)
    collected = dict(db.execute(select(Payment.path, func.sum(Payment.amount_paise)).where(*paid)
                                .group_by(Payment.path)).all())  # fmt: skip
    refunded = dict(db.execute(select(Payment.path, func.sum(Refund.amount_paise))
                               .join(Refund, Refund.payment_id == Payment.id)
                               .where(*paid, Refund.status == "done").group_by(Payment.path)).all())  # fmt: skip
    rows = []
    for path in sorted(collected):
        kept = int(collected[path]) - int(refunded.get(path) or 0)
        fee = kept * FEE_BPS.get(path, 0) // 10_000
        rows.append({"path": path, "collected_paise": int(collected[path]),
                     "refunded_paise": int(refunded.get(path) or 0), "est_fee_paise": fee,
                     "est_net_paise": kept - fee})  # fmt: skip
    return rows


def _opt_outs(db: Session) -> dict:
    out = {"whatsapp_stop": _count(db, WhatsAppContact.phone_hash, WhatsAppContact.stopped_at.is_not(None))}
    for reason in ("bounce", "complaint"):
        out[f"email_{reason}"] = _count(db, EmailSuppression.email_hash, EmailSuppression.reason == reason)
    for purpose in contract.CONSENT_OF.values():
        standing = select(Consent.user_id).where(Consent.purpose == purpose, Consent.withdrawn_at.is_(None))
        out[f"{purpose}_withdrawn"] = _count(
            db, Consent.user_id.distinct(), Consent.purpose == purpose, Consent.withdrawn_at.is_not(None),
            Consent.user_id.not_in(standing))  # fmt: skip
    return out


def _channel(db: Session, channel: str) -> dict:
    row = db.get(ChannelState, channel)
    limit = row.daily_limit if row else None
    if channel == "whatsapp" and limit is None:
        limit = contract.config()["whatsapp"]["daily_unique_users"]
    flag = contract.CHANNEL_FLAG.get(channel)
    return {"channel": channel, "module_on": enabled(db, flag) if flag else True,
            "killed": bool(row and row.killed), "marketing_paused": bool(row and row.marketing_paused),
            "quality": row.quality if row else "", "daily_limit": limit}  # fmt: skip


@router.get("/dashboard")
def dashboard(db: DB, staff: Manager, days: int = Query(30, ge=1, le=366)):
    since = now() - timedelta(days=days)
    month = now().strftime("%Y-%m")
    used = db.execute(select(func.sum(WhatsAppUsage.service_replies), func.sum(WhatsAppUsage.charged_replies))
                      .where(WhatsAppUsage.month == month)).one()  # fmt: skip
    questions = dict(db.execute(select(WrittenQuestion.status, func.count())
                                .where(WrittenQuestion.created_at >= now() - timedelta(days=365))
                                .group_by(WrittenQuestion.status)).all())  # fmt: skip
    return {
        "days": days,
        "subscribers": _subscribers(db),
        "free_months": _count(db, FreeSample.id, FreeSample.ends_at > now()),
        "sends": _sends(db, since),
        "whatsapp": _channel(db, "whatsapp") | {"service_replies": used[0] or 0, "charged_replies": used[1] or 0},
        "opt_outs": _opt_outs(db),
        "questions": {"total": sum(questions.values()), **{s: questions.get(s, 0) for s in contract.QUESTION_STATES}},
        "revenue": _revenue(db, since),
    }


# -- template review (S2.7) --------------------------------------------------------------------------------------


class ReviewIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    template_id: str = Field(max_length=80)
    lang: Literal["mr", "hi", "en"]
    status: Literal["approved", "rejected", "review_pending"]
    hash: str = Field(max_length=64)  # of the text the reviewer read


@router.get("/templates")
def templates(db: DB, staff: Manager, status: Literal["", "review_pending", "approved", "rejected"] = ""):
    """Every template the repository holds now. A new or changed text is registered here as waiting for review."""
    items = []
    for t in compose.templates():
        contract.register_template(db, t["id"], t["lang"], t["body"])
        row = db.get(UpdateTemplate, (t["id"], t["lang"]))
        if not status or row.status == status:
            items.append({"template_id": t["id"], "lang": t["lang"], "status": row.status,
                          "reviewed_at": _at(row.reviewed_at), "meta_status": row.meta_status,
                          "body": t["body"], "hash": t["hash"]})  # fmt: skip
    db.commit()
    return {"items": items}


@router.post("/templates/review")
def review(body: ReviewIn, db: DB, staff: Manager):
    found = next((t for t in compose.templates() if (t["id"], t["lang"]) == (body.template_id, body.lang)), None)
    if found is None:
        raise HTTPException(404, "not found")
    if found["hash"] != body.hash:
        raise HTTPException(409, "templateChanged")
    contract.register_template(db, body.template_id, body.lang, found["body"])
    before = db.get(UpdateTemplate, (body.template_id, body.lang)).status
    contract.review_template(db, body.template_id, body.lang, body.status, staff.id)
    audit(db, staff.id, "template_review", f"{body.template_id}:{body.lang}", before, body.status)
    db.commit()
    return {"status": body.status}


# -- send history (S7.3) -----------------------------------------------------------------------------------------


@router.get("/users/{user_id}/sends")
def sends(user_id: str, db: DB, staff: Support, cursor: int | None = Query(None, ge=1)):
    """What went to one account: channel, code, state and times. No text, no address."""
    query = select(UpdateSend).where(UpdateSend.user_id == user_id)
    if cursor:
        query = query.where(UpdateSend.id < cursor)
    rows = db.scalars(query.order_by(UpdateSend.id.desc()).limit(PAGE + 1)).all()
    audit(db, staff.id, "send_history_read", user_id)
    db.commit()
    return {
        "items": [
            {
                "at": _at(r.created_at),
                "channel": r.channel,
                "category": r.category,
                "code": r.code,
                "lang": r.lang,
                "status": r.status,
                "error": r.error,
                "attempts": r.attempts,
                "sent_at": _at(r.sent_at),
            }
            for r in rows[:PAGE]
        ],
        "next_cursor": str(rows[PAGE - 1].id) if len(rows) > PAGE else None,
    }


# -- channels and kill switches (S7.4) ---------------------------------------------------------------------------


class ChannelIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    killed: bool | None = None
    marketing_paused: bool | None = None
    daily_limit: int | None = Field(None, ge=0, le=1_000_000)  # sent as null: back to the configured one
    reason: str = Field(min_length=3, max_length=300)


@router.get("/channels")
def channels(db: DB, staff: Manager):
    return {"items": [_channel(db, c) for c in contract.SEND_CHANNELS]}


@router.put("/channels/{channel}")
def set_channel(channel: str, body: ChannelIn, db: DB, staff: Manager):
    if channel not in contract.SEND_CHANNELS:
        raise HTTPException(404, "not found")
    before = _channel(db, channel)
    row = db.get(ChannelState, channel)
    if row is None:
        row = ChannelState(channel=channel)
        db.add(row)
    for name in ("killed", "marketing_paused"):
        if getattr(body, name) is not None:
            setattr(row, name, getattr(body, name))
    if "daily_limit" in body.model_fields_set:
        row.daily_limit = body.daily_limit
    row.updated_by, row.updated_at = staff.id, now()
    db.flush()
    after = _channel(db, channel)
    audit(db, staff.id, "update_channel", channel, before, after | {"reason": body.reason})
    db.commit()
    return after
