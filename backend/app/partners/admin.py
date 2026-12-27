"""Staff: partner queues per role, references, temple authorisations, bank checks, rites editor, marketplace
numbers (F1, F2, A5A.7). The astrologer's test and interview stay in consult/admin.py."""

import json
from collections import Counter
from datetime import timedelta
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import func, select

from backend.app.booking.models import ServiceBooking
from backend.app.consult import admin as consult_admin
from backend.app.consult.common import iso
from backend.app.consult.config import consult
from backend.app.consult.models import Appointment, Astrologer
from backend.app.db import User, now
from backend.app.deps import DB, require, write_limit
from backend.app.money import billing as money_billing
from backend.app.notify import notify
from backend.app.partners import rites
from backend.app.partners.config import partners_config
from backend.app.partners.marketplace import listed_partners, views_since
from backend.app.partners.models import (
    PartnerArea,
    PartnerReference,
    PartnerRole,
    RiteSetting,
    ServicePartner,
    TempleAuthorisation,
)
from backend.app.partners.service import documents_dir, sync_puja_partner
from backend.app.partners.views import astrologer_of, partner_view
from backend.app.security import decrypt, decrypt_bytes, encrypt, keyed_hash
from backend.app.upload.files import EXTENSIONS

router = APIRouter(prefix="/api/v1/admin/service-partners", tags=["P17"])
rites_router = APIRouter(prefix="/api/v1/admin/rites", tags=["P17"])
Manager = Annotated[User, require("moderator", "astrologers.manage")]
Payer = Annotated[User, require("finance", "money.payout")]
Owner = Annotated[User, require("admin", "money.config")]
Role = Literal["astrologer", "purohit"]


class DecisionIn(BaseModel):
    action: Literal["approve", "reject", "suspend", "reinstate"]
    reason: str = Field(min_length=3, max_length=300)


class ReferenceOutcomeIn(BaseModel):
    outcome: Literal["positive", "negative"]
    notes: str = Field(min_length=3, max_length=1000)


class TempleIn(BaseModel):
    action: Literal["verify", "reject"]


class VerifyIn(BaseModel):
    version: str = Field(max_length=32)


class CommissionIn(BaseModel):
    commission_bps: int | None = Field(None, ge=0, le=9000)  # null = the booking type's value


class RiteIn(BaseModel):
    min_paise: int = Field(gt=0, le=100_000_000)
    max_paise: int = Field(gt=0, le=100_000_000)
    active: bool = True
    names: dict[Literal["mr", "hi", "en"], str] | None = None
    description: dict[Literal["mr", "hi", "en"], str] | None = None
    family_samagri: list[str] | None = Field(None, max_length=30)
    purohit_samagri: list[str] | None = Field(None, max_length=30)

    @model_validator(mode="after")
    def complete(self):
        if self.min_paise > self.max_paise:
            raise ValueError("min is above max")
        for text in (self.names, self.description):
            if text is not None and (set(text) != {"mr", "hi", "en"} or not all(v.strip() for v in text.values())):
                raise ValueError("all three languages")
        return self


def _partner(db, partner_id: str, lock: bool = False) -> ServicePartner:
    a = astrologer_of(db, partner_id)
    if lock and a is not None:  # lock order: the astrologer's row, then the partner's
        db.get(Astrologer, a.id, with_for_update=True, populate_existing=True)
    row = db.get(ServicePartner, partner_id, with_for_update=lock, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    return row


def _positive(db, partner_id: str) -> int:
    return db.scalar(select(func.count()).select_from(PartnerReference).where(
        PartnerReference.partner_id == partner_id, PartnerReference.outcome == "positive"))  # fmt: skip


@router.get("")
def queue(db: DB, staff: Manager, role: Role | None = None, status: str | None = Query(None, max_length=12),
          cursor: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200)):  # fmt: skip
    """Applications per role, oldest first."""
    match = select(PartnerRole.partner_id)
    if role:
        match = match.where(PartnerRole.role == role)
    if status:
        match = match.where(PartnerRole.status == status)
    query = select(ServicePartner).where(ServicePartner.id.in_(match)).order_by(
        ServicePartner.created_at, ServicePartner.id).offset(cursor).limit(limit + 1)  # fmt: skip
    found = db.scalars(query).all()
    money_billing.audit(db, staff.id, "partners_read", f"{role or ''} {status or ''}".strip())
    db.commit()
    return {
        "items": [{"id": p.id, "name": p.display_name, "roles": {r.role: r.status for r in p.roles},
                   "kyc_status": p.kyc_status, "positive_references": _positive(db, p.id),
                   "created_at": iso(p.created_at)} for p in found[:limit]],
        "next_cursor": cursor + limit if len(found) > limit else None,
    }  # fmt: skip


@router.get("/report")
def marketplace_report(db: DB, staff: Manager, days: int = Query(30, ge=1, le=365)):
    """Partners per district, districts searched without a result, and view-to-booking conversion."""
    approved = select(PartnerRole.partner_id, PartnerRole.role).where(PartnerRole.status == "approved")
    active = {(p, r) for p, r in db.execute(approved)}
    serving = {(a.state, a.district, a.role, a.partner_id) for a in db.scalars(select(PartnerArea))
               if (a.partner_id, a.role) in active}  # fmt: skip
    per_district = Counter((s, d, r) for s, d, r, _ in serving)
    empty, views = Counter(), Counter()
    for event in views_since(db, days):
        if event.kind == "empty" and event.district:
            empty[(event.state, event.district, event.role)] += event.count
        elif event.kind == "view":
            views[event.partner_id] += event.count
    since = now() - timedelta(days=days)
    booked = Counter()
    for partner_id, created in db.execute(select(ServiceBooking.partner_id, ServiceBooking.created_at)
                                          .where(ServiceBooking.status.not_in(("awaiting_payment", "cancelled")))):
        if created >= since:
            booked[partner_id] += 1
    for partner_id, created in db.execute(select(Astrologer.partner_id, Appointment.created_at)
                                          .join(Appointment, Appointment.astrologer_id == Astrologer.id)):
        if created >= since:
            booked[partner_id] += 1
    names = {p.id: p.display_name for p in listed_partners(db)}
    return {
        "partners_per_district": [{"state": s, "district": d, "role": r, "count": n}
                                  for (s, d, r), n in sorted(per_district.items())],
        "unserved": [{"state": s, "district": d, "role": r, "searches": n} for (s, d, r), n in empty.most_common()],
        "conversion": [{"partner_id": i, "name": names.get(i, ""), "views": n, "bookings": booked[i]}
                       for i, n in views.most_common(100)],
    }  # fmt: skip


@router.get("/{partner_id}")
def detail(partner_id: str, db: DB, staff: Manager):
    p = _partner(db, partner_id)
    out = partner_view(db, p)
    del out["progress"]
    out["references"] = [
        {"id": r.id, **decrypt(r.data_enc), "outcome": r.outcome, "notes": decrypt(r.notes_enc) if r.notes_enc else "",
         "checked_at": iso(r.checked_at)}
        for r in db.scalars(select(PartnerReference).where(PartnerReference.partner_id == p.id)
                            .order_by(PartnerReference.created_at, PartnerReference.id))
    ]  # fmt: skip
    out["agreed_at"] = iso(p.agreed_at)
    out["commission"] = {r.role: r.commission_bps for r in p.roles}
    money_billing.audit(db, staff.id, "partner_read", p.id)
    db.commit()
    return out


@router.post("/{partner_id}/roles/{role}/decision", dependencies=[write_limit])
def decide(partner_id: str, role: Role, db: DB, staff: Manager, body: DecisionIn):
    """Approve, reject, suspend or reinstate one role; the other role stays as it is."""
    p = _partner(db, partner_id, lock=True)
    consult_admin._not_party(staff, p.user_id)
    row = p.role(role)
    if row is None:
        raise HTTPException(404, "not found")
    if role == "astrologer":  # test, interview and running sessions: the astrologer's own rules
        a = astrologer_of(db, p.id)
        if a is None:
            raise HTTPException(404, "not found")
        decision = consult_admin.DecisionIn(action=body.action, reason=body.reason)
        return consult_admin.decision(a.id, db, staff, decision)
    before = row.status
    if body.action == "approve":
        if before not in ("applied", "checks"):
            raise HTTPException(409, "wrongStatus")
        needed = partners_config()["positive_references_needed"]
        if (p.kyc_status != "verified" or _positive(db, p.id) < needed or not p.display_name
                or p.agreement_version != consult(db)["agreement_version"]):  # fmt: skip
            raise HTTPException(409, "approvalIncomplete")
        row.status, row.verified_at = "approved", now()
    elif body.action == "reject":
        if before not in ("applied", "checks"):
            raise HTTPException(409, "wrongStatus")
        row.status = "rejected"
    elif body.action == "suspend":
        if before != "approved":
            raise HTTPException(409, "wrongStatus")
        row.status = "suspended"
    else:
        if before != "suspended" or not row.verified_at:
            raise HTTPException(409, "wrongStatus")
        row.status = "approved"
    sync_puja_partner(db, p)
    money_billing.audit(db, staff.id, "purohit_" + body.action, p.id, before, {"status": row.status,
                                                                             "reason": body.reason})  # fmt: skip
    notify(db, p.user_id, "account", "partnerStatus", {"status": row.status})
    db.commit()
    return {"status": row.status}


@router.post("/references/{reference_id}", dependencies=[write_limit])
def reference_outcome(reference_id: str, db: DB, staff: Manager, body: ReferenceOutcomeIn):
    """What the person named said when staff called."""
    ref = db.get(PartnerReference, reference_id, with_for_update=True, populate_existing=True)
    if ref is None:
        raise HTTPException(404, "not found")
    consult_admin._not_party(staff, ref.user_id)
    ref.outcome, ref.notes_enc = body.outcome, encrypt(body.notes)
    ref.checked_by, ref.checked_at = staff.id, now()
    role = db.get(PartnerRole, (ref.partner_id, "purohit"))
    if role is not None and role.status == "applied":
        role.status = "checks"
    money_billing.audit(db, staff.id, "partner_reference", ref.partner_id, after=body.outcome)
    db.commit()
    return {"outcome": ref.outcome}


def _temple(db, temple_id: str) -> TempleAuthorisation:
    row = db.get(TempleAuthorisation, temple_id, with_for_update=True, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    return row


@router.get("/temple-authorisations/{temple_id}/file")
def temple_file(temple_id: str, db: DB, staff: Manager):
    row = _temple(db, temple_id)
    path = Path(row.file_path)
    if path.parent.resolve() != documents_dir().resolve() or not path.is_file():
        raise HTTPException(404, "not found")
    extension = path.stem.rsplit("-", 1)[-1]
    kind = next((k for k, v in EXTENSIONS.items() if v == extension), "application/octet-stream")
    money_billing.audit(db, staff.id, "temple_authorisation_read", row.id)
    db.commit()
    return Response(decrypt_bytes(path.read_bytes()), media_type=kind,
                    headers={"Content-Disposition": f'attachment; filename="authorisation.{extension}"'})  # fmt: skip


@router.post("/temple-authorisations/{temple_id}", dependencies=[write_limit])
def temple_decision(temple_id: str, db: DB, staff: Manager, body: TempleIn):
    row = _temple(db, temple_id)
    consult_admin._not_party(staff, row.user_id)
    before = row.status
    row.status = "verified" if body.action == "verify" else "rejected"
    row.decided_by, row.decided_at = staff.id, now()
    money_billing.audit(db, staff.id, "temple_authorisation", row.id, before, row.status)
    notify(db, row.user_id, "account", "partnerStatus", {"status": row.status})
    db.commit()
    return {"status": row.status}


def _details_version(p: ServicePartner) -> str:
    return keyed_hash("bank:" + json.dumps([p.bank_enc, p.pan_enc]))[:32]


@router.get("/{partner_id}/bank")
def bank_account(partner_id: str, db: DB, staff: Payer):
    p = _partner(db, partner_id)
    if not p.bank_enc:
        raise HTTPException(404, "not found")
    money_billing.audit(db, staff.id, "partner_bank_details_read", p.id)
    db.commit()
    return {**decrypt(p.bank_enc), "pan": decrypt(p.pan_enc) if p.pan_enc else "", "kyc_status": p.kyc_status,
            "version": _details_version(p)}  # fmt: skip


@router.post("/{partner_id}/kyc", dependencies=[write_limit])
def verify_bank(partner_id: str, db: DB, staff: Payer, body: VerifyIn):
    """`version` names the details that were looked at: a change since then is not verified by this."""
    p = _partner(db, partner_id, lock=True)
    consult_admin._not_party(staff, p.user_id)
    if not p.bank_enc:
        raise HTTPException(404, "not found")
    if body.version != _details_version(p):
        raise HTTPException(409, "bankChanged")
    p.kyc_status = "verified"
    money_billing.audit(db, staff.id, "partner_bank_verify", p.id, after=body.version)
    if paid := sync_puja_partner(db, p):
        # the store's two-person rule: whoever verified the account does not also mark a payout to it as paid
        money_billing.audit(db, staff.id, "partner_bank", paid.id)
    db.commit()
    return {"kyc_status": p.kyc_status}


@router.put("/{partner_id}/roles/{role}/commission", dependencies=[write_limit])
def commission(partner_id: str, role: Role, db: DB, staff: Owner, body: CommissionIn):
    p = _partner(db, partner_id, lock=True)
    row = p.role(role)
    if row is None:
        raise HTTPException(404, "not found")
    money_billing.audit(db, staff.id, "partner_commission_role", f"{p.id}:{role}", row.commission_bps,
                        body.commission_bps)  # fmt: skip
    row.commission_bps = body.commission_bps
    sync_puja_partner(db, p)
    db.commit()
    return {"commission_bps": row.commission_bps}


def _staff_view(db, row: dict) -> dict:
    setting = db.get(RiteSetting, row["key"])
    return row | {"overridden": setting is not None}


@rites_router.get("")
def catalogue(db: DB, staff: Manager):
    return {"items": [_staff_view(db, r) for r in rites.catalogue(db)]}


@rites_router.put("/{rite_key}", dependencies=[write_limit])
def put_rite(rite_key: str, db: DB, staff: Owner, body: RiteIn):
    """Prices, on/off and words of one rite of the file. New rites are added to config/rites.yaml through review."""
    before = rites.rite(db, rite_key)
    if before is None:
        raise HTTPException(404, "not found")
    words = rites.samagri_names()
    for keys in (body.family_samagri, body.purohit_samagri):
        if keys is not None and not set(keys) <= set(words):
            raise HTTPException(422, "badSetting")
    row = db.get(RiteSetting, rite_key)
    if row is None:
        row = RiteSetting(rite_key=rite_key)
        db.add(row)
    data = json.loads(row.data) if row.data else {}
    data |= body.model_dump(include=set(rites.EDITABLE), exclude_none=True)
    row.min_paise, row.max_paise, row.active = body.min_paise, body.max_paise, body.active
    row.data = json.dumps(data, ensure_ascii=False) if data else None
    row.updated_by, row.updated_at = staff.id, now()
    money_billing.audit(db, staff.id, "rite_settings", rite_key,
                        {k: before[k] for k in ("min_paise", "max_paise", "active")},
                        body.model_dump(exclude_none=True))  # fmt: skip
    db.commit()
    return _staff_view(db, rites.rite(db, rite_key))
