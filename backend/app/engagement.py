"""Module H (M1 part): devices, inbox and notification settings."""

import json
import secrets
from datetime import timedelta

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import and_, func, or_, select

from backend.app.config import get_settings
from backend.app.db import Device, Notification, NotificationSettings, Referral, ReferralCode, User, now
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import feature
from backend.app.notify import CATEGORIES
from backend.app.schemas import DeviceIn, NotificationSettingsIn, ReferralClaim
from backend.app.security import decrypt, encrypt, keyed_hash, limiter, new_id

router = APIRouter(prefix="/api/v1", tags=["H"])
MAX_DEVICES = 10


@router.post("/devices", status_code=201, dependencies=[feature("push"), write_limit])
def register_device(db: DB, me: Me, body: DeviceIn):
    digest = keyed_hash("device:" + body.token)
    row = db.scalars(select(Device).where(Device.token_hash == digest)).first()
    if row is None:
        row = Device(id=new_id(), token_hash=digest, token_enc=encrypt(body.token))
        db.add(row)
    row.user_id, row.platform, row.created_at = me.id, body.platform, now()  # a phone belongs to who used it last
    db.flush()
    for old in db.scalars(select(Device).where(Device.user_id == me.id)
                          .order_by(Device.created_at.desc()).offset(MAX_DEVICES)):  # fmt: skip
        db.delete(old)
    db.commit()
    return {"id": row.id}


@router.get("/notifications")
def inbox(db: DB, me: Me, cursor: str | None = None, limit: int = Query(30, ge=1, le=100)):
    query = select(Notification).where(Notification.user_id == me.id)
    if cursor:
        last = db.get(Notification, cursor)
        if last is None or last.user_id != me.id:
            raise HTTPException(404, "not found")
        same_time = and_(Notification.created_at == last.created_at, Notification.id < last.id)
        query = query.where(or_(Notification.created_at < last.created_at, same_time))
    rows = list(db.scalars(query.order_by(Notification.created_at.desc(), Notification.id.desc()).limit(limit + 1)))
    items = [
        {"id": r.id, "category": r.kind, **decrypt(r.payload_enc), "created_at": r.created_at.isoformat() + "Z",
         "read_at": r.read_at.isoformat() + "Z" if r.read_at else None}
        for r in rows[:limit]
    ]  # fmt: skip
    return {"items": items, "next_cursor": items[-1]["id"] if len(rows) > limit else None}


@router.post("/notifications/{notification_id}/read", status_code=204, dependencies=[write_limit])
def mark_read(notification_id: str, db: DB, me: Me):
    row = db.get(Notification, notification_id)
    if row is None or row.user_id != me.id:
        raise HTTPException(404, "not found")
    row.read_at = row.read_at or now()
    db.commit()


def _settings(row: NotificationSettings | None) -> dict:
    chosen = json.loads(row.categories) if row else {}
    quiet = {"from": row.quiet_from, "to": row.quiet_to} if row and row.quiet_from else None
    return {
        "categories": {c: c == "account" or chosen.get(c, True) for c in CATEGORIES},
        "quiet_hours": quiet,
        "utc_offset_minutes": row.utc_offset_minutes if row else 330,
    }


@router.get("/me/notification-settings")
def get_notification_settings(db: DB, me: Me):
    return _settings(db.get(NotificationSettings, me.id))


@router.put("/me/notification-settings", dependencies=[write_limit])
def put_notification_settings(db: DB, me: Me, body: NotificationSettingsIn):
    row = db.get(NotificationSettings, me.id)
    if row is None:
        row = NotificationSettings(user_id=me.id)
        db.add(row)
    row.categories = json.dumps(body.categories)
    quiet = body.quiet_hours
    row.quiet_from, row.quiet_to = (quiet.start, quiet.end) if quiet else (None, None)
    row.utc_offset_minutes = body.utc_offset_minutes
    db.commit()
    return _settings(row)


# -- referrals ---------------------------------------------------------------------------------------------

REFERRAL = [feature("referrals")]
CODE_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
CLAIM_DAYS = 7


def _need_account(me) -> None:
    if me.is_guest:
        raise HTTPException(403, "signInNeeded")


@router.get("/me/referral", dependencies=REFERRAL)
def my_referral(db: DB, me: Me):
    _need_account(me)
    row = db.get(ReferralCode, me.id)
    if row is None:
        row = ReferralCode(user_id=me.id, code="".join(secrets.choice(CODE_LETTERS) for _ in range(8)))
        db.add(row)
        db.commit()
    joined = db.scalar(select(func.count()).select_from(Referral).where(Referral.referrer_id == me.id))
    # no reward is paid while money is off
    return {"code": row.code, "joined": joined, "used_a_code": db.get(Referral, me.id) is not None}


@router.post("/me/referral/claim", status_code=204, dependencies=[*REFERRAL, write_limit])
def claim_referral(db: DB, me: Me, body: ReferralClaim):
    """A new account enters a friend's code, once."""
    _need_account(me)
    if not limiter.allow(f"referral:{me.id}", 10):
        raise HTTPException(429, "rateLimited")
    row = db.scalars(select(ReferralCode).where(ReferralCode.code == body.code.strip().upper())).first()
    if row is None or row.user_id == me.id:
        raise HTTPException(422, "badReferral")
    # both accounts are held while they are compared, always in the same order
    db.execute(select(User.id).where(User.id.in_(sorted((me.id, row.user_id)))).order_by(User.id).with_for_update())
    back = db.get(Referral, row.user_id)
    if back is not None and back.referrer_id == me.id:  # two people may not invite each other
        raise HTTPException(409, "codeNotAllowed")
    if db.get(Referral, me.id) or me.created_at < now() - timedelta(days=CLAIM_DAYS):
        raise HTTPException(409, "codeNotAllowed")
    invited = db.scalar(select(func.count()).select_from(Referral).where(Referral.referrer_id == row.user_id))
    if invited >= get_settings().referral_max_invites:
        raise HTTPException(409, "codeNotAllowed")
    db.add(Referral(user_id=me.id, referrer_id=row.user_id))
    db.commit()
