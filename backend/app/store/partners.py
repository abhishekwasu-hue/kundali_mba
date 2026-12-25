"""Staff: puja partners, their bank details, earnings and payouts."""

from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import func, select

from backend.app.config import get_settings
from backend.app.consult import billing as consult_billing
from backend.app.db import User
from backend.app.deps import DB, require, roles_of
from backend.app.money import billing, core
from backend.app.money.models import AuditLog
from backend.app.security import decrypt, encrypt, new_id
from backend.app.store import orders, payouts
from backend.app.store.models import PartnerEarning, PartnerPayout, PujaPartner, StoreOrder
from backend.app.store.routes import Key

router = APIRouter(prefix="/api/v1/admin/partners", tags=["G"])
Manager = Annotated[User, require("admin", "store.manage")]
Payer = Annotated[User, require("finance", "money.payout")]
Owner = Annotated[User, require("admin", "money.config")]


class PartnerIn(BaseModel):
    kind: Literal["temple", "pandit"]
    name: str = Field(min_length=2, max_length=120)
    contact: str = Field("", max_length=200)
    active: bool = True


class BankIn(BaseModel):
    account_name: str = Field(min_length=2, max_length=120)
    account_number: str = Field("", pattern=r"^(\d{6,20})?$")
    ifsc: str = Field("", pattern=r"^([A-Z]{4}0[A-Z0-9]{6})?$")
    upi: str = Field("", pattern=r"^([\w.\-]{2,64}@[A-Za-z]{2,32})?$")

    @model_validator(mode="after")
    def a_way_to_pay(self):
        if not (self.account_number and self.ifsc) and not self.upi:
            raise ValueError("an account with IFSC, or a UPI id")
        return self


class CommissionIn(BaseModel):
    commission_bps: int | None = Field(None, ge=0, le=9000)  # null = PUJA_COMMISSION_BPS


class ReleaseIn(BaseModel):
    reference: str = Field(min_length=4, max_length=64)
    reason: str = Field(min_length=3, max_length=300)


class ReverseIn(BaseModel):
    reason: str = Field(min_length=3, max_length=300)
    return_reference: str = Field("", max_length=64)  # needed when the payout was paid


class AssignIn(BaseModel):
    partner_id: str = Field(max_length=32)
    reason: str = Field(min_length=3, max_length=300)


def _partner(db, partner_id: str) -> PujaPartner:
    row = db.get(PujaPartner, partner_id, with_for_update=True, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    return row


@router.get("")
def partners(db: DB, staff: Payer):
    """Finance and admin. Contact details only for those who keep the records."""
    keeper = "admin" in roles_of(db, staff)
    out = []
    for p in db.scalars(select(PujaPartner).order_by(PujaPartner.created_at)):
        owed = db.scalar(select(func.coalesce(func.sum(
            PartnerEarning.net_paise - PartnerEarning.reversed_paise - PartnerEarning.paid_paise), 0))
            .where(PartnerEarning.partner_id == p.id))  # fmt: skip
        out.append({"id": p.id, "kind": p.kind, "name": p.name,
                    "contact": decrypt(p.contact_enc) if keeper and p.contact_enc else "", "active": p.active,
                    "commission_bps": payouts.commission_bps(p), "has_bank": bool(p.bank_enc),
                    "owed_paise": owed})  # fmt: skip
    return {"items": out}


def _save(db, staff: User, row: PujaPartner, body: PartnerIn) -> dict:
    row.kind, row.name, row.active = body.kind, body.name, body.active
    row.contact_enc = encrypt(body.contact) if body.contact else ""
    db.add(row)
    billing.audit(db, staff.id, "partner", row.id, after={"name": row.name, "active": row.active})
    db.commit()
    return {"id": row.id}


@router.post("", status_code=201)
def add_partner(db: DB, staff: Manager, body: PartnerIn):
    return _save(db, staff, PujaPartner(id=new_id(), bank_enc=""), body)


@router.put("/{partner_id}")
def put_partner(partner_id: str, db: DB, staff: Manager, body: PartnerIn):
    return _save(db, staff, _partner(db, partner_id), body)


@router.put("/{partner_id}/commission")
def put_commission(partner_id: str, db: DB, staff: Owner, body: CommissionIn):
    row = _partner(db, partner_id)
    billing.audit(db, staff.id, "partner_commission", row.id, row.commission_bps, body.commission_bps)
    row.commission_bps = body.commission_bps
    db.commit()
    return {"commission_bps": payouts.commission_bps(row)}


@router.put("/{partner_id}/bank")
def put_bank(partner_id: str, db: DB, staff: Payer, body: BankIn):
    """Where the money goes is finance's to change, and each change is recorded (without the numbers). Whoever
    changed it last does not also mark a payout to it as paid (`release`)."""
    row = _partner(db, partner_id)
    row.bank_enc = encrypt(body.model_dump())
    billing.audit(db, staff.id, "partner_bank", row.id)
    db.commit()
    return {"has_bank": True}


@router.get("/{partner_id}/bank")
def get_bank(partner_id: str, db: DB, staff: Payer):
    row = _partner(db, partner_id)
    if not row.bank_enc:
        raise HTTPException(404, "not found")
    billing.audit(db, staff.id, "partner_bank_read", row.id)
    db.commit()
    return decrypt(row.bank_enc)


def _unassigned():
    return select(StoreOrder).where(StoreOrder.kind == "puja", StoreOrder.status == "done",
                                    StoreOrder.partner_id == "")  # fmt: skip


@router.get("/orders/unassigned")
def unassigned(db: DB, staff: Manager):
    """Pujas marked done while their item had no partner: nobody has earned anything for them yet."""
    rows = db.scalars(_unassigned().order_by(StoreOrder.created_at).limit(200))
    return {"items": [{"id": r.id, "name": ", ".join(x["name"] for x in orders.lines_of(r)),
                       "price_paise": r.total_paise, "created_at": r.created_at.isoformat() + "Z"}
                      for r in rows]}  # fmt: skip


@router.post("/orders/{order_id}/assign")
def assign_done(order_id: str, db: DB, staff: Manager, body: AssignIn, key: Key = None):
    """Name who performed a puja that was marked done without a partner. Once; recorded."""

    def work() -> dict:
        payment, row = orders.lock(db, order_id)
        if row is None:
            raise HTTPException(404, "not found")
        if row.kind != "puja" or row.status != "done" or row.partner_id:
            raise HTTPException(409, "orderState")
        partner = db.get(PujaPartner, body.partner_id)
        if partner is None or not partner.active:
            raise HTTPException(422, "badPartner")
        row.partner_id = partner.id
        payouts.accrue(db, payment, row)
        billing.audit(db, staff.id, "puja_assign_done", row.id, "", {"partner": partner.id, "reason": body.reason})
        return {"id": row.id, "partner_id": partner.id}

    return core.idempotent(db, staff.id, "puja_assign_done", key, {"id": order_id, **body.model_dump()}, work)


def _view(p: PartnerPayout) -> dict:
    return {"id": p.id, "partner_id": p.partner_id, "amount_paise": p.amount_paise, "tds_paise": p.tds_paise,
            "tcs_paise": p.tcs_paise, "net_paise": p.amount_paise - p.tds_paise - p.tcs_paise, "status": p.status,
            "reference": p.reference, "return_reference": p.return_reference,
            "at": p.created_at.isoformat() + "Z"}  # fmt: skip


@router.get("/payouts/list")
def list_payouts(db: DB, staff: Payer):
    rows = db.scalars(select(PartnerPayout).order_by(PartnerPayout.created_at.desc()).limit(100))
    return {"items": [{**_view(p), "changed": p.status == "pending" and payouts.changed(db, p)} for p in rows]}


@router.post("/payouts/run", status_code=201)
def run_payouts(db: DB, staff: Payer, key: Key = None):
    def work() -> dict:
        made = payouts.create_payouts(db, consult_billing.clock())
        billing.audit(db, staff.id, "partner_payout_run", "", after=[p.id for p in made],
                      amount=sum(p.amount_paise for p in made))  # fmt: skip
        return {"payout_ids": [p.id for p in made]}

    return core.idempotent(db, staff.id, "partner_payout_run", key, {}, work)


def _act(db, staff: User, key, action: str, payout_id: str, request: dict, run) -> dict:
    def work() -> dict:
        row, was = run()
        billing.audit(db, staff.id, action, row.id, was, {"status": row.status, **request}, amount=row.amount_paise)
        return {"id": row.id}

    core.idempotent(db, staff.id, action, key, {"id": payout_id, **request}, work)
    return _view(db.get(PartnerPayout, payout_id, populate_existing=True))


def _changed_bank(db, staff: User, partner_id: str) -> bool:
    """Whether the last change of this partner's bank details was made by `staff` (the audit log says who)."""
    if get_settings().partner_payout_single_person:
        return False
    last = select(AuditLog.actor_id).where(AuditLog.action == "partner_bank", AuditLog.target == partner_id)
    return db.scalar(last.order_by(AuditLog.id.desc()).limit(1)) == staff.id


@router.post("/payouts/{payout_id}/release")
def release(payout_id: str, db: DB, staff: Payer, body: ReleaseIn, key: Key = None):
    def run():
        payout = db.get(PartnerPayout, payout_id, populate_existing=True)
        if payout and payout.status == "pending" and _changed_bank(db, staff, payout.partner_id):
            raise HTTPException(409, "secondPersonNeeded")
        return payouts.release(db, payout_id, body.reference)

    return _act(db, staff, key, "partner_payout_release", payout_id, body.model_dump(), run)


@router.post("/payouts/{payout_id}/reverse")
def reverse(payout_id: str, db: DB, staff: Payer, body: ReverseIn, key: Key = None):
    return _act(db, staff, key, "partner_payout_reverse", payout_id, body.model_dump(),
                lambda: payouts.reverse(db, payout_id, body.return_reference))  # fmt: skip
