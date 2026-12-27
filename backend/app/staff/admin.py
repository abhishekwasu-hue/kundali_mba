"""Staff routes of module I that the money and consultation modules do not already have: the second sign-in step,
dashboard, users and roles, money lists, the manual close of a refund, flags, settings, records and the audit log.
Every change, and every read of a person's data, is written to the audit log."""

import csv
import io
import json
from datetime import UTC, date, datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from backend.app import accounts, privacy
from backend.app.booking.models import BookingRating
from backend.app.config import get_settings
from backend.app.consult.common import iso
from backend.app.consult.config import PREFIX as CONSULT_PREFIX
from backend.app.consult.config import consult
from backend.app.consult.earnings import outstanding
from backend.app.consult.models import (
    OPEN_STATES,
    Astrologer,
    ConsultSession,
    Dispute,
    Earning,
    Payout,
    ReportFlag,
    Review,
)
from backend.app.db import Export, FeatureFlag, Kundli, Profile, User, UserRole, now
from backend.app.deps import DB, ROLE_PERMISSIONS, STAFF_ROLES, Me, Recent, require, roles_of, staff_session
from backend.app.flags import enabled, feature, flags
from backend.app.money import billing as money_billing
from backend.app.money import core
from backend.app.money.models import (
    AuditLog,
    CreditNote,
    Invoice,
    LedgerEntry,
    Payment,
    ReconciliationAlert,
    Refund,
    Wallet,
    WalletAccount,
)
from backend.app.money.routes import Key
from backend.app.notify import notify
from backend.app.security import decrypt, encrypt, keyed_hash, limiter, new_id
from backend.app.staff import site, totp
from backend.app.staff.models import BreachRecord, Grievance, StaffTotp, Ticket
from backend.app.staff.support import open_grievance

router = APIRouter(prefix="/api/v1/admin", tags=["I"], dependencies=[feature("admin")])

Reader = Annotated[User, require("support", "users.view")]
Helper = Annotated[User, require("support", "users.support")]
Granter = Annotated[User, require("admin", "roles.grant")]
Viewer = Annotated[User, require("finance", "money.view")]
Refunder = Annotated[User, require("finance", "money.refund")]
Flagger = Annotated[User, require("admin", "flags.edit")]
Editor = Annotated[User, require("admin", "site.edit")]
Auditor = Annotated[User, require("admin", "audit.view")]
Records = Annotated[User, require("admin", "privacy.records")]
Grievances = Annotated[User, require("support", "grievances.handle")]
Stats = Annotated[User, require("admin", "stats.view")]
log_it = money_billing.audit


def _at(value: datetime | None) -> str | None:
    return iso(value) if value else None


def _naive(value: datetime | None) -> datetime | None:
    return value.astimezone(UTC).replace(tzinfo=None) if value and value.tzinfo else value


# -- who am I, and the second step -------------------------------------------------------------------------


def _staff(db: DB, me: Me) -> User:
    if not roles_of(db, me) & STAFF_ROLES:
        raise HTTPException(403, "forbidden")
    return me


@router.get("/me")
def me_staff(db: DB, me: Me):
    _staff(db, me)
    held = sorted(roles_of(db, me) & STAFF_ROLES)
    row = db.get(StaffTotp, me.id)
    settings = get_settings()
    return {"id": me.id, "roles": held, "permissions": sorted(set().union(*(ROLE_PERMISSIONS[r] for r in held))),
            "second_step": {"required": settings.staff_totp or settings.production,
                            "enrolled": bool(row and row.confirmed)}}  # fmt: skip


@router.post("/auth/totp/enroll")
def enroll(db: DB, me: Recent):
    """A new secret, only while none is confirmed and only right after signing in."""
    _staff(db, me)
    row = db.get(StaffTotp, me.id, with_for_update=True)
    if row and row.confirmed:
        raise HTTPException(409, "secondStepExists")
    secret = totp.new_secret()
    if row is None:
        row = StaffTotp(user_id=me.id)
        db.add(row)
    row.secret_enc, row.confirmed, row.last_step = encrypt(secret), False, 0
    log_it(db, me.id, "totp_enroll", me.id)
    db.commit()
    return {"secret": secret, "uri": totp.uri(secret, me.id[:8], "Kundli admin")}


class CodeIn(BaseModel):
    code: str = Field(pattern=r"^\d{6}$")


@router.post("/auth/totp")
def second_step(db: DB, me: Me, body: CodeIn):
    _staff(db, me)
    if not limiter.allow(f"totp:{me.id}", 5, window=900):
        raise HTTPException(429, "rateLimited")
    row = db.get(StaffTotp, me.id, with_for_update=True, populate_existing=True)
    step = totp.match(decrypt(row.secret_enc), body.code, row.last_step) if row else None
    if step is None:
        raise HTTPException(403, "badCode")
    if not row.confirmed:
        log_it(db, me.id, "totp_confirmed", me.id)
    row.confirmed, row.last_step = True, step
    log_it(db, me.id, "staff_sign_in", me.id)
    db.commit()
    return {"session": staff_session(me)}


class ReasonIn(BaseModel):
    reason: str = Field(min_length=3, max_length=300)


def _user(db, user_id: str) -> User:
    user = db.get(User, user_id, with_for_update=True, populate_existing=True)
    if user is None:
        raise HTTPException(404, "not found")
    return user


@router.post("/users/{user_id}/second-step-reset")
def reset_second_step(user_id: str, db: DB, staff: Granter, body: ReasonIn):
    """For a lost phone. Another admin does it; the person's sessions end."""
    if user_id == staff.id:
        raise HTTPException(403, "notYourself")
    user = _user(db, user_id)
    if row := db.get(StaffTotp, user_id):
        db.delete(row)
    user.token_version = (user.token_version or 0) + 1
    log_it(db, staff.id, "totp_reset", user_id, after={"reason": body.reason})
    db.commit()
    return {"reset": True}


# -- dashboard ---------------------------------------------------------------------------------------------


@router.get("/dashboard")
def dashboard(db: DB, staff: Stats):
    def count(model, *where) -> int:
        return db.scalar(select(func.count()).select_from(model).where(*where))

    signed_in = (User.email_hash.is_not(None) | User.phone_hash.is_not(None) | User.google_sub.is_not(None)
                 | User.apple_sub.is_not(None))  # fmt: skip
    revenue = db.scalar(select(func.coalesce(func.sum(LedgerEntry.amount_paise), 0))
                        .where(LedgerEntry.account_id == "revenue"))  # fmt: skip
    owed = sum(outstanding(e) for e in db.scalars(select(Earning)))
    return {
        "users": count(User, signed_in),
        "guests": count(User, ~signed_in),
        "active_sessions": count(ConsultSession, ConsultSession.state.in_(OPEN_STATES)),
        "astrologers_online": count(Astrologer, Astrologer.online, Astrologer.status == "approved"),
        "revenue_paise": revenue,
        "wallet_liability_paise": db.scalar(select(func.coalesce(func.sum(Wallet.cached_balance_paise), 0))),
        "payouts_due_paise": owed,
        "open_disputes": count(Dispute, Dispute.status == "open"),
        "open_flags": count(ReportFlag, ReportFlag.status == "open"),
        "pending_reviews": count(Review, Review.status == "pending")
        + count(BookingRating, BookingRating.status == "pending"),
        "open_tickets": count(Ticket, Ticket.status == "open"),
        "open_grievances": count(Grievance, Grievance.status != "resolved"),
        "pending_refunds": count(Refund, Refund.status == "pending"),
        "payouts_pending": count(Payout, Payout.status.in_(("pending", "processing"))),
        "delayed_kundlis": count(Kundli, Kundli.status == "delayed"),
        "money_alerts_24h": count(ReconciliationAlert, ReconciliationAlert.at > now() - timedelta(days=1)),
    }


# -- users, requests and roles -----------------------------------------------------------------------------


def _masked(user: User) -> dict:
    email, phone = None, None
    if user.email_enc:
        name, _, domain = str(decrypt(user.email_enc)).partition("@")
        email = f"{name[:1]}***@{domain}"
    if user.phone_enc:
        phone = "***" + str(decrypt(user.phone_enc))[-3:]
    return {"email": email, "phone": phone}


def _row(db, user: User) -> dict:
    return {"id": user.id, "roles": sorted(roles_of(db, user) - {"user", "guest"}), "guest": user.is_guest,
            "at": _at(user.created_at), "delete_after": _at(user.delete_after),
            "by_staff": user.delete_by_staff, **_masked(user)}  # fmt: skip


@router.get("/users")
def users(db: DB, staff: Reader, q: str = Query("", max_length=254)):
    """Exact search by id, email or phone; without a query, the staff accounts. No list of everyone."""
    q = q.strip()
    if not q:
        ids = set(db.scalars(select(UserRole.user_id).where(UserRole.role.in_(STAFF_ROLES))))
        found = db.scalars(select(User).where(User.id.in_(ids))).all()
    elif "@" in q:
        found = db.scalars(select(User).where(User.email_hash == keyed_hash("email:" + q.lower()))).all()
    elif q.startswith("+"):
        found = db.scalars(select(User).where(User.phone_hash == keyed_hash("phone:" + q.replace(" ", "")))).all()
    else:
        found = db.scalars(select(User).where(User.id == q)).all()
    items = [_row(db, u) for u in found]
    log_it(db, staff.id, "user_search", ",".join(i["id"] for i in items)[:80])  # the query itself is personal
    db.commit()
    return {"items": items}


@router.get("/users/{user_id}")
def user_detail(user_id: str, db: DB, staff: Reader):
    user = _user(db, user_id)
    result = _row(db, user) | {
        "lang": user.lang, "age_confirmed": bool(user.age_confirmed_at),
        "profiles": db.scalar(select(func.count()).select_from(Profile).where(Profile.user_id == user_id)),
        "kundlis": db.scalar(select(func.count()).select_from(Kundli).where(Kundli.user_id == user_id)),
        "payments": db.scalar(select(func.count()).select_from(Payment).where(Payment.user_id == user_id)),
        "blocker": privacy.blocker(db, user),
    }  # fmt: skip
    if roles_of(db, staff) & {"finance", "admin"}:
        wallet = db.get(Wallet, user_id)
        result["balance_paise"] = wallet.cached_balance_paise if wallet else 0
    log_it(db, staff.id, "user_read", user_id)
    db.commit()
    return result


def _supported(db, staff: User, user_id: str) -> User:
    """Support actions are for other people, and only an admin may act on a staff account."""
    if user_id == staff.id:
        raise HTTPException(403, "notYourself")
    user = _user(db, user_id)
    if roles_of(db, user) & STAFF_ROLES and "admin" not in roles_of(db, staff):
        raise HTTPException(403, "forbidden")
    return user


@router.post("/users/{user_id}/sign-out")
def sign_out(user_id: str, db: DB, staff: Helper, body: ReasonIn):
    user = _supported(db, staff, user_id)
    user.token_version = (user.token_version or 0) + 1
    log_it(db, staff.id, "user_sign_out", user_id, after={"reason": body.reason})
    db.commit()
    return {"done": True}


@router.post("/users/{user_id}/export", status_code=202)
def export_for(user_id: str, db: DB, staff: Helper, body: ReasonIn):
    """Makes the export for the person to download in the app; staff never see the file."""
    user = _supported(db, staff, user_id)
    if user.is_guest:
        raise HTTPException(409, "signInFirst")
    row = db.scalars(select(Export).where(Export.user_id == user_id, Export.status.in_(("queued", "running")))).first()
    if row is None:
        row = Export(id=new_id(), user_id=user_id)
        db.add(row)
    log_it(db, staff.id, "user_export", user_id, after={"reason": body.reason})
    db.commit()
    return {"id": row.id, "status": row.status}


@router.post("/users/{user_id}/delete", status_code=202)
def delete_for(user_id: str, db: DB, staff: Helper, body: ReasonIn):
    """Starts the same cooling-off as the person's own request; they are told and can cancel."""
    user = _supported(db, staff, user_id)
    log_it(db, staff.id, "user_delete_request", user_id, after={"reason": body.reason})
    return accounts.schedule_deletion(db, user, by_staff=True)


@router.post("/users/{user_id}/delete/cancel")
def cancel_delete_for(user_id: str, db: DB, staff: Helper, body: ReasonIn):
    user = _supported(db, staff, user_id)
    if user.delete_after is None or not user.delete_by_staff:
        raise HTTPException(409, "notStaffRequest")  # a person's own request is theirs to cancel
    user.delete_after, user.delete_by_staff = None, False
    log_it(db, staff.id, "user_delete_cancel", user_id, after={"reason": body.reason})
    notify(db, user_id, "account", "deletionCancelledByStaff")
    db.commit()
    return {"delete_after": None}


@router.get("/requests")
def requests(db: DB, staff: Helper):
    deletions = db.scalars(select(User).where(User.delete_after.is_not(None)).order_by(User.delete_after).limit(100))
    exports = db.scalars(select(Export).order_by(Export.created_at.desc()).limit(100))
    result = {"deletions": [{"user_id": u.id, "delete_after": _at(u.delete_after),
                             "blocker": privacy.blocker(db, u), "by_staff": u.delete_by_staff} for u in deletions],
              "exports": [{"id": e.id, "user_id": e.user_id, "status": e.status, "at": _at(e.created_at)}
                          for e in exports]}  # fmt: skip
    log_it(db, staff.id, "requests_read", "")
    db.commit()
    return result


class RoleIn(BaseModel):
    role: Literal["support", "moderator", "finance", "admin"]
    grant: bool
    reason: str = Field(min_length=3, max_length=300)


@router.put("/users/{user_id}/roles")
def set_role(user_id: str, db: DB, staff: Granter, body: RoleIn):
    if user_id == staff.id:
        raise HTTPException(403, "notYourself")
    user = _user(db, user_id)
    row = db.get(UserRole, (user_id, body.role))
    before = row is not None
    if body.grant:
        if user.is_guest or not user.email_proven:
            raise HTTPException(409, "emailSignInNeeded")
        if row is None:
            db.add(UserRole(user_id=user_id, role=body.role, granted_by=staff.id))
    elif row is not None:
        db.delete(row)
    if before != body.grant:  # tokens made under the old roles end
        user.token_version = (user.token_version or 0) + 1
    log_it(db, staff.id, "role_" + ("grant" if body.grant else "revoke"), user_id, {body.role: before},
           {body.role: body.grant, "reason": body.reason})  # fmt: skip
    db.commit()
    return _row(db, user)


# -- money, read only, and the manual close of a refund ----------------------------------------------------


def _money_read(db, staff: User, what: str, user_id: str = "") -> None:
    log_it(db, staff.id, "money_read", f"{what}:{user_id}")
    db.commit()


Cursor = Query("", max_length=32)
Size = Query(100, ge=1, le=100)  # the contract's largest page


def _page(db, query, model, stamp, cursor: str, limit: int) -> tuple[list, str | None]:
    """Newest first. The cursor is the id of the last row of the page before."""
    if cursor:
        last = db.get(model, cursor)
        if last is None:
            raise HTTPException(422, "badContent")
        at = getattr(last, stamp.key)
        query = query.where((stamp < at) | ((stamp == at) & (model.id < last.id)))
    rows = list(db.scalars(query.order_by(stamp.desc(), model.id.desc()).limit(limit + 1)))
    return rows[:limit], rows[limit - 1].id if len(rows) > limit else None


@router.get("/money/payments")
def payments(db: DB, staff: Viewer, user_id: str = Query("", max_length=32), status: str = Query("", max_length=20),
             cursor: str = Cursor, limit: int = Size):  # fmt: skip
    query = select(Payment)
    if user_id:
        query = query.where(Payment.user_id == user_id)
    if status:
        query = query.where(Payment.status == status)
    rows, after = _page(db, query, Payment, Payment.created_at, cursor, limit)
    items = [{"id": p.id, "user_id": p.user_id, "provider": p.provider, "product": p.product_type,
              "amount_paise": p.amount_paise, "status": p.status, "at": _at(p.created_at)}
             for p in rows]  # fmt: skip
    _money_read(db, staff, "payments", user_id)
    return {"items": items, "next_cursor": after}


@router.get("/money/refunds")
def refunds(db: DB, staff: Viewer, status: str = Query("", max_length=12), cursor: str = Cursor, limit: int = Size):
    query = select(Refund)
    if status:
        query = query.where(Refund.status == status)
    rows, after = _page(db, query, Refund, Refund.created_at, cursor, limit)
    items = [{"id": r.id, "payment_id": r.payment_id, "amount_paise": r.amount_paise, "status": r.status,
              "rejections": r.rejections, "auto": r.auto, "at": _at(r.created_at)}
             for r in rows]  # fmt: skip
    _money_read(db, staff, "refunds")
    return {"items": items, "next_cursor": after}


@router.get("/money/ledger")
def ledger_of(db: DB, staff: Viewer, user_id: str = Query(min_length=1, max_length=32),
              cursor: int = Query(0, ge=0), limit: int = Size):  # fmt: skip
    mine = select(WalletAccount.id).where(WalletAccount.user_id == user_id)
    query = select(LedgerEntry).where(LedgerEntry.account_id.in_(mine))
    if cursor:
        query = query.where(LedgerEntry.id < cursor)
    rows = list(db.scalars(query.order_by(LedgerEntry.id.desc()).limit(limit + 1)))
    after = str(rows[limit - 1].id) if len(rows) > limit else None
    rows = rows[:limit]
    items = [{"txn_id": e.txn_id, "amount_paise": e.amount_paise, "kind": e.kind, "funding": e.funding_path,
              "at": _at(e.at)} for e in rows]  # fmt: skip
    wallet = db.get(Wallet, user_id)
    total = db.scalar(select(func.coalesce(func.sum(LedgerEntry.amount_paise), 0))
                      .where(LedgerEntry.account_id.in_(mine)))  # fmt: skip
    _money_read(db, staff, "ledger", user_id)
    balance = wallet.cached_balance_paise if wallet else 0
    return {"items": items, "next_cursor": after, "balance_paise": balance, "ledger_sum_paise": total}


@router.get("/money/invoices")
def invoices(db: DB, staff: Viewer, user_id: str = Query("", max_length=32), cursor: str = Cursor,
             limit: int = Size):  # fmt: skip
    query = select(Invoice)
    if user_id:
        query = query.where(Invoice.user_id == user_id)
    rows, after = _page(db, query, Invoice, Invoice.issued_at, cursor, limit)
    items = [{"number": i.number, "user_id": i.user_id, "payment_id": i.payment_id, "total_paise": i.total_paise,
              "tax_paise": i.tax_paise, "at": _at(i.issued_at)} for i in rows]  # fmt: skip
    _money_read(db, staff, "invoices", user_id)
    return {"items": items, "next_cursor": after}


@router.get("/money/tax.csv")
def tax_csv(db: DB, staff: Viewer, start: date, end: date):
    """Invoices and credit notes of the period (India dates, as the invoice numbers go), for the accountant. No
    buyer details."""
    india = timedelta(hours=5, minutes=30)  # stored times are UTC
    low = datetime.combine(start, datetime.min.time()) - india
    high = datetime.combine(end, datetime.max.time()) - india
    out = io.StringIO()
    sheet = csv.writer(out)
    sheet.writerow(["type", "number", "invoice_number", "date", "taxable_paise", "rate_bps", "tax_paise",
                    "total_paise", "sac", "gstin"])  # fmt: skip
    for i in db.scalars(select(Invoice).where(Invoice.issued_at.between(low, high)).order_by(Invoice.issued_at)):
        sheet.writerow(["invoice", i.number, "", (i.issued_at + india).date(), i.taxable_paise, i.rate_bps, i.tax_paise,
                        i.total_paise, i.sac, i.gstin])  # fmt: skip
    notes = (select(CreditNote, Invoice).join(Invoice, Invoice.id == CreditNote.invoice_id)
             .where(CreditNote.issued_at.between(low, high)).order_by(CreditNote.issued_at))  # fmt: skip
    for note, i in db.execute(notes):
        day = (note.issued_at + india).date()
        sheet.writerow(["credit_note", note.number, i.number, day, note.taxable_paise, i.rate_bps,
                        note.tax_paise, note.total_paise, i.sac, i.gstin])  # fmt: skip
    log_it(db, staff.id, "tax_export", f"{start}..{end}")
    db.commit()
    return Response(out.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="tax-{start}-{end}.csv"'})  # fmt: skip


class CloseIn(BaseModel):
    outcome: Literal["paid_outside", "not_made"]
    reference: str = Field(min_length=3, max_length=60, pattern=r"^[A-Za-z0-9 ._/-]+$")
    reason: str = Field(min_length=3, max_length=300)


STUCK_AFTER = timedelta(days=7)


@router.post("/refunds/{refund_id}/close")
def close_refund(refund_id: str, db: DB, staff: Refunder, body: CloseIn, key: Key = None):
    """A refund the provider will never make (B81). `paid_outside` books it as done, as if the provider had paid;
    `not_made` closes it as failed and gives any held credit back. Both use the money core's own bookings."""

    def work() -> dict:
        found = db.get(Refund, refund_id)
        if found is None:
            raise HTTPException(404, "not found")
        if found.user_id == staff.id:
            raise HTTPException(403, "notYourself")
        payment = core.locked_payment(db, Payment.id == found.payment_id)
        refund = db.get(Refund, refund_id, with_for_update=True, populate_existing=True)
        if refund.status != "pending":
            raise HTTPException(409, "refundNotPending")
        running = refund.claimed_until and refund.claimed_until > now()
        if refund.provider_refund_id or running:  # the provider holds or is being asked: closing could pay twice
            raise HTTPException(409, "refundInFlight")
        if refund.answer_unknown:  # retry first: it asks again under the same key
            raise HTTPException(409, "refundAnswerUnknown")
        if not refund.rejections and refund.created_at > now() - STUCK_AFTER:
            raise HTTPException(409, "refundNotStuck")
        if body.outcome == "not_made" and (refund.auto or payment.ungranted):
            raise HTTPException(409, "refundOwed")  # money owed stays on the list until it is paid
        if body.outcome == "paid_outside":
            used = select(Refund.id).where(Refund.provider_refund_id == f"manual:{body.reference}")
            if db.scalar(used):
                raise HTTPException(409, "referenceUsed")
        refund.auto = False  # the worker stops trying
        if body.outcome == "paid_outside":
            core.complete_refund(db, payment, refund, f"manual:{body.reference}")
        else:
            core.fail_refund(db, payment, refund)
        log_it(db, staff.id, "refund_close", payment.id, "pending",
               {"refund": refund.id, "outcome": body.outcome, "reference": body.reference, "reason": body.reason},
               refund.amount_paise)  # fmt: skip
        return {"refund_id": refund.id, "status": refund.status}

    return core.idempotent(db, staff.id, "refund_close", key, {"id": refund_id, **body.model_dump()}, work)


# -- flags and settings ------------------------------------------------------------------------------------


@router.get("/flags")
def all_flags(db: DB, staff: Flagger):
    return {"items": [{"name": k, "enabled": v} for k, v in flags(db).items()]}


class FlagIn(BaseModel):
    enabled: bool
    reason: str = Field(min_length=3, max_length=300)


@router.put("/flags/{name}")
def set_flag(name: str, db: DB, staff: Flagger, body: FlagIn):
    if name not in flags(db):
        raise HTTPException(404, "not found")
    if name == "admin" and not body.enabled:
        raise HTTPException(409, "wouldLockAdmin")
    settings = get_settings()
    if name == "assistant" and body.enabled and settings.production and not settings.assistant_helpline.strip():
        raise HTTPException(409, "helplineNeeded")
    before = enabled(db, name)
    row = db.get(FeatureFlag, name)
    if row is None:
        row = FeatureFlag(name=name)
        db.add(row)
    row.enabled, row.updated_by, row.updated_at = body.enabled, staff.id, now()
    log_it(db, staff.id, "flag", name, before, {"enabled": body.enabled, "reason": body.reason})
    db.commit()
    return {"name": name, "enabled": body.enabled}


@router.get("/settings")
def settings_view(db: DB, staff: Editor):
    """Editable values. Money and consultation values are changed with their own routes."""
    values = site.values(db)
    return {"site": {k: values.get(k) for k in (*site.TEXT_KEYS, *site.NUMBER_KEYS)},
            "consult": {k: v for k, v in consult(db).items() if k != "rubric"},
            "consult_prefix": CONSULT_PREFIX}  # fmt: skip


class SiteIn(BaseModel):
    key: str = Field(max_length=40)
    value: str | int | None = None


@router.put("/settings/site")
def set_site(db: DB, staff: Editor, body: SiteIn):
    value = body.value.strip() if isinstance(body.value, str) else body.value
    good = value in (None, "") or (
        body.key in site.TEXT_KEYS and isinstance(value, str) and len(value) <= 300) or (
        body.key in site.NUMBER_KEYS and isinstance(value, int) and 0 < value <= 8760)  # fmt: skip
    if body.key not in (*site.TEXT_KEYS, *site.NUMBER_KEYS) or not good:
        raise HTTPException(422, "badSetting")
    money_billing.set_setting(db, staff.id, site.PREFIX + body.key, value or None)
    db.commit()
    return {body.key: value or None}


# -- grievances and breach records -------------------------------------------------------------------------


def _grievance(g: Grievance) -> dict:
    return {"id": g.id, "user_id": g.user_id, "ticket_id": g.ticket_id, "source": g.source, "status": g.status,
            "summary": decrypt(g.summary_enc), "received_at": _at(g.received_at), "ack_by": _at(g.ack_by),
            "resolve_by": _at(g.resolve_by), "acknowledged_at": _at(g.acknowledged_at),
            "resolved_at": _at(g.resolved_at),
            "resolution": decrypt(g.resolution_enc) if g.resolution_enc else ""}  # fmt: skip


@router.get("/grievances")
def grievances(db: DB, staff: Grievances, offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100)):
    """Unresolved first, the oldest at the top."""
    rows = db.scalars(select(Grievance).order_by(Grievance.status == "resolved", Grievance.received_at, Grievance.id)
                      .offset(offset).limit(limit))  # fmt: skip
    items = [_grievance(g) for g in rows]
    total = db.scalar(select(func.count()).select_from(Grievance))
    log_it(db, staff.id, "grievances_read", "")
    db.commit()
    return {"items": items, "total": total}


class GrievanceIn(BaseModel):
    source: Literal["email", "letter", "phone", "other"]
    summary: str = Field(min_length=3, max_length=1000)


@router.post("/grievances", status_code=201)
def add_grievance(db: DB, staff: Grievances, body: GrievanceIn):
    row = open_grievance(db, "", body.summary, body.source)
    log_it(db, staff.id, "grievance_add", row.id)
    db.commit()
    return _grievance(row)


class GrievanceStep(BaseModel):
    status: Literal["acknowledged", "resolved"]
    note: str = Field("", max_length=1000)


@router.post("/grievances/{grievance_id}")
def step_grievance(grievance_id: str, db: DB, staff: Grievances, body: GrievanceStep):
    row = db.get(Grievance, grievance_id, with_for_update=True, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    if row.user_id == staff.id:
        raise HTTPException(403, "notYourself")
    if row.status == "resolved":
        raise HTTPException(409, "alreadyProcessed")
    if body.status == "resolved" and len(body.note.strip()) < 3:
        raise HTTPException(422, "noteNeeded")
    log_it(db, staff.id, "grievance_" + body.status, row.id, row.status, body.status)
    row.status = body.status
    row.acknowledged_at = row.acknowledged_at or now()
    if body.status == "resolved":
        row.resolved_at, row.resolution_enc = now(), encrypt(body.note.strip())
    db.commit()
    return _grievance(row)


def _breach(b: BreachRecord) -> dict:
    return {"id": b.id, "status": b.status, "detected_at": _at(b.detected_at), "occurred_at": _at(b.occurred_at),
            "summary": decrypt(b.summary_enc), "data_types": b.data_types, "affected_count": b.affected_count,
            "actions": decrypt(b.actions_enc) if b.actions_enc else "",
            "board_notified_at": _at(b.board_notified_at),
            "users_notified_at": _at(b.users_notified_at)}  # fmt: skip


class BreachIn(BaseModel):
    detected_at: datetime
    occurred_at: datetime | None = None
    summary: str = Field(min_length=3, max_length=2000)
    data_types: str = Field("", max_length=200)
    affected_count: int | None = Field(None, ge=0)


class BreachStep(BaseModel):
    actions: str | None = Field(None, max_length=2000)
    board_notified_at: datetime | None = None
    users_notified_at: datetime | None = None
    status: Literal["open", "closed"] | None = None


@router.get("/breaches")
def breaches(db: DB, staff: Records):
    rows = db.scalars(select(BreachRecord).order_by(BreachRecord.detected_at.desc()).limit(200))
    items = [_breach(b) for b in rows]
    log_it(db, staff.id, "breaches_read", "")
    db.commit()
    return {"items": items}


@router.post("/breaches", status_code=201)
def add_breach(db: DB, staff: Records, body: BreachIn):
    row = BreachRecord(id=new_id(), created_by=staff.id, detected_at=_naive(body.detected_at),
                       occurred_at=_naive(body.occurred_at), summary_enc=encrypt(body.summary),
                       data_types=body.data_types, affected_count=body.affected_count)  # fmt: skip
    db.add(row)
    log_it(db, staff.id, "breach_add", row.id)
    db.commit()
    return _breach(row)


@router.post("/breaches/{breach_id}")
def step_breach(breach_id: str, db: DB, staff: Records, body: BreachStep):
    row = db.get(BreachRecord, breach_id, with_for_update=True, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    changes = body.model_dump(exclude_none=True)

    def state() -> dict:  # the free text stays encrypted in the record, never in the log
        return {"status": row.status, "board_notified_at": _at(row.board_notified_at),
                "users_notified_at": _at(row.users_notified_at), "actions_written": bool(row.actions_enc)}  # fmt: skip

    before = state()
    if "actions" in changes:
        row.actions_enc = encrypt(changes["actions"])
    for name in ("board_notified_at", "users_notified_at"):
        if name in changes:
            setattr(row, name, _naive(changes[name]))
    row.status = changes.get("status", row.status)
    log_it(db, staff.id, "breach_update", row.id, before, state() | {"changed": sorted(changes)})
    db.commit()
    return _breach(row)


# -- audit -------------------------------------------------------------------------------------------------


@router.get("/audit")
def audit_trail(db: DB, staff: Auditor, actor: str = Query("", max_length=32), action: str = Query("", max_length=32),
                target: str = Query("", max_length=80), before: int = Query(0, ge=0),
                cursor: int = Query(0, ge=0), limit: int = Size):  # fmt: skip
    before = cursor or before
    query = select(AuditLog).order_by(AuditLog.id.desc()).limit(limit + 1)
    for column, value in ((AuditLog.actor_id, actor), (AuditLog.action, action), (AuditLog.target, target)):
        if value:
            query = query.where(column == value)
    if before:
        query = query.where(AuditLog.id < before)
    rows = list(db.scalars(query))
    after = str(rows[limit - 1].id) if len(rows) > limit else None
    items = [{"id": a.id, "at": _at(a.at), "actor": a.actor_id, "action": a.action, "target": a.target,
              "before": json.loads(a.before) if a.before else None,
              "after": json.loads(a.after) if a.after else None,
              "amount_paise": a.amount_paise} for a in rows[:limit]]  # fmt: skip
    result = {"next_cursor": after, "items": items}
    log_it(db, staff.id, "audit_read", target or actor or action)  # written after the read, so not part of it
    db.commit()
    return result


__all__ = ["router"]
