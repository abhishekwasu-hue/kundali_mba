"""The partner's own side: /join, shared identity, roles, purohit details, dashboard. The astrologer's test,
interview, rates and availability stay in consult/onboarding.py."""

import json
from collections import Counter
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import delete, func, select

from backend.app.booking.models import ServiceBooking
from backend.app.config import get_settings
from backend.app.consult.common import adult, iso
from backend.app.consult.config import consult
from backend.app.consult.earnings import outstanding
from backend.app.consult.models import OPEN_STATES, Appointment, Astrologer, ConsultSession, Earning, Payout
from backend.app.consult.onboarding import (
    AstrologerBankIn,
    Bio,
    Lang3,
    Slot,
    check_photo,
    clean_public_text,
    tags,
)
from backend.app.db import Place, User, now
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import feature
from backend.app.free import muhurta_search
from backend.app.money import billing as money_billing
from backend.app.partners import rites
from backend.app.partners.config import partners_config
from backend.app.partners.models import (
    ROLES,
    PartnerArea,
    PartnerBlockedDate,
    PartnerHours,
    PartnerReference,
    PartnerRite,
    PurohitProfile,
    ServicePartner,
    TempleAuthorisation,
)
from backend.app.partners.service import (
    IST,
    area_point,
    commission_bps,
    documents_dir,
    ensure_partner,
    ensure_role,
    new_referral_code,
    partner_of,
    rating,
    sync_puja_partner,
    temple_names,
)
from backend.app.partners.views import astrologer_of, partner_view
from backend.app.security import decrypt, encrypt, encrypt_bytes, new_id
from backend.app.upload import files

router = APIRouter(prefix="/api/v1/partners", tags=["P17"])
SIGNUP = [feature("partner_signup")]
DEMAND_DAYS = 30
WRITE = [feature("partner_signup"), write_limit]
MAX_PROGRESS = 8000
MAX_AREAS = 60
MAX_BLOCKED = 200
MAX_REFERENCES = 4
MAX_TEMPLES = 10


class Agreement(BaseModel):
    version: str = Field(max_length=8)
    accept: bool


class IdentityIn(BaseModel):
    """The steps done once for every role. A field left out keeps its value."""

    display_name: str | None = Field(None, min_length=2, max_length=80)
    languages: list[Lang3] | None = Field(None, min_length=1, max_length=3)
    experience_years: int | None = Field(None, ge=0, le=80)
    bio: Bio | None = None
    photo_url: str | None = Field(None, max_length=300, pattern=r"^(https://\S+)?$")
    public_listing: bool | None = None
    progress: dict | None = None
    referred_by_code: str | None = Field(None, max_length=12)
    agreement: Agreement | None = None
    bank: AstrologerBankIn | None = None


class PurohitIn(BaseModel):
    traditions: list[str] = Field(min_length=1, max_length=6)
    home_radius_km: int = Field(0, ge=0, le=500)  # 0 = no home visits
    latitude: float | None = Field(None, ge=-90, le=90)
    longitude: float | None = Field(None, ge=-180, le=180)
    online_sankalp: bool = False
    accepting: bool = True

    @model_validator(mode="after")
    def both_or_neither(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude go together")
        return self


class RiteIn(BaseModel):
    rite_key: str = Field(max_length=48)
    dakshina_paise: int = Field(gt=0, le=100_000_000)
    samagri_included: bool = False
    samagri_paise: int = Field(0, ge=0, le=10_000_000)
    travel_paise: int = Field(0, ge=0, le=10_000_000)
    temple_id: str | None = Field(None, max_length=32)
    active: bool = True


class RitesIn(BaseModel):
    items: list[RiteIn] = Field(max_length=60)


class AreaIn(BaseModel):
    state: str = Field(min_length=1, max_length=100)
    district: str = Field(min_length=1, max_length=100)
    taluka: str = Field("", max_length=100)


class AreasIn(BaseModel):
    items: list[AreaIn] = Field(max_length=MAX_AREAS)


class HoursIn(BaseModel):
    hours: list[Slot] = Field(max_length=50)
    blocked_dates: list[date] = Field(default_factory=list, max_length=MAX_BLOCKED)


class ReferenceIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(pattern=r"^\+?\d{10,13}$")
    relation: str = Field(min_length=2, max_length=80)


class ReferencesIn(BaseModel):
    items: list[ReferenceIn] = Field(min_length=1, max_length=MAX_REFERENCES)


@router.get("/join-info", dependencies=SIGNUP)
def join_info(db: DB):
    cfg = partners_config()
    return {
        "roles": list(ROLES), "commission_bps": cfg["commission_bps"], "payout_cycle": cfg["payout_cycle"],
        "references_required": cfg["references_required"], "traditions": cfg["traditions"],
        "agreement_version": consult(db)["agreement_version"], "benefits": cfg["benefits"],
        "intro": {"price_paise": cfg["intro"]["price_paise"], "minutes": cfg["intro"]["minutes"]},
    }  # fmt: skip


def _mine(db, me: User, create: bool = False) -> ServicePartner:
    """The caller's partner row, locked for the change. Partners are adults with an account."""
    adult(me)
    a = astrologer_of_user(db, me.id)  # lock order: the astrologer's row, then the partner's
    if partner_of(db, me.id) is None:
        if not create:
            raise HTTPException(404, "notPartner")
        ensure_partner(db, me.id)
        db.flush()
    query = select(ServicePartner).where(ServicePartner.user_id == me.id)
    p = db.scalars(query.with_for_update().execution_options(populate_existing=True)).one()
    if a is not None and a.partner_id != p.id:
        raise HTTPException(409, "wrongStatus")
    return p


def astrologer_of_user(db, user_id: str) -> Astrologer | None:
    query = select(Astrologer).where(Astrologer.user_id == user_id)
    return db.scalar(query.with_for_update().execution_options(populate_existing=True))


def _saved(db, p: ServicePartner) -> dict:
    db.commit()
    return partner_view(db, p)


@router.get("/me", dependencies=SIGNUP)
def my_partner(db: DB, me: Me):
    p = partner_of(db, me.id)
    if p is None:
        return {"exists": False}
    if not p.referral_code:
        p.referral_code = new_referral_code()
        db.commit()
    return partner_view(db, p)


def _set_bank(db, me: User, p: ServicePartner, body: AstrologerBankIn) -> None:
    """New or changed details wait for staff to verify them; until then nothing is paid and nothing new starts."""
    a = astrologer_of(db, p.id)
    if a is not None and not get_settings().bank_payouts_enabled:
        raise HTTPException(409, "bankPayoutsOff")  # astrologers are paid through the gateway then
    bank = body.model_dump(exclude={"pan"})
    changed = not p.bank_enc or decrypt(p.bank_enc) != bank
    if changed:
        p.bank_enc = encrypt(bank)
    if body.pan and (not p.pan_enc or decrypt(p.pan_enc) != body.pan):
        p.pan_enc, changed = encrypt(body.pan), True
    if changed:
        p.kyc_status = "pending"
        if a is not None:
            a.online = False
        money_billing.audit(db, me.id, "partner_bank_details", p.id)  # never the numbers


@router.put("/me", dependencies=WRITE)
def save_identity(db: DB, me: Me, body: IdentityIn):
    p = _mine(db, me, create=True)
    if body.photo_url:
        check_photo(body.photo_url)
    bio = body.bio.model_dump() if body.bio else {}
    clean_public_text(body.display_name or "", *bio.values())
    if body.bio:
        p.bio_enc = encrypt({k: v for k, v in bio.items() if v.strip()})
    for name in ("display_name", "photo_url", "experience_years", "public_listing"):
        if getattr(body, name) is not None:
            setattr(p, name, getattr(body, name))
    if body.languages:
        p.languages = tags(body.languages)
    if body.progress is not None:
        if len(json.dumps(body.progress, ensure_ascii=False)) > MAX_PROGRESS:
            raise HTTPException(422, "badContent")
        p.progress_enc = encrypt(body.progress)
    if body.referred_by_code and not p.referred_by:
        # recorded once, for reports; no reward until the owner sets one
        other = db.scalar(select(ServicePartner.id).where(
            ServicePartner.referral_code == body.referred_by_code.strip().upper()))  # fmt: skip
        if other is None or other == p.id:
            raise HTTPException(422, "badReferralCode")
        p.referred_by = other
    if body.agreement:
        if not body.agreement.accept or body.agreement.version != consult(db)["agreement_version"]:
            raise HTTPException(409, "agreementNeeded")
        p.agreement_version, p.agreed_at = body.agreement.version, now()
    if body.bank:
        _set_bank(db, me, p, body.bank)
    sync_puja_partner(db, p)
    return _saved(db, p)


@router.post("/me/roles/{role}", dependencies=WRITE)
def add_role(role: Literal["astrologer", "purohit"], db: DB, me: Me, body: dict | None = None):
    p = _mine(db, me, create=True)
    if role == "astrologer":
        if astrologer_of(db, p.id) is None:  # the application (skills, sample work) makes the role
            raise HTTPException(409, "astrologerApplicationNeeded")
        return _saved(db, p)
    try:
        details = PurohitIn.model_validate(body or {})
    except ValueError as error:
        raise HTTPException(422, "badContent") from error
    if not set(details.traditions) <= set(partners_config()["traditions"]):
        raise HTTPException(422, "badTradition")
    row = ensure_role(p, "purohit")
    if row.status == "suspended":
        raise HTTPException(409, "wrongStatus")
    if row.status == "rejected":
        row.status = "applied"
    profile = db.get(PurohitProfile, p.id)
    if profile is None:
        profile = PurohitProfile(partner_id=p.id, user_id=me.id)
        db.add(profile)
    data = details.model_dump()
    data["traditions"] = tags(details.traditions)
    for name, value in data.items():
        setattr(profile, name, value)
    profile.updated_at = now()
    return _saved(db, p)


def _purohit(db, me: User) -> ServicePartner:
    p = _mine(db, me)
    row = p.role("purohit")
    if row is None or row.status == "suspended":
        raise HTTPException(409, "wrongStatus")
    return p


@router.put("/me/rites", dependencies=WRITE)
def put_rites(db: DB, me: Me, body: RitesIn):
    """The rites offered and their prices, replaced as a whole."""
    p = _purohit(db, me)
    catalogue = {r["key"]: r for r in rites.catalogue(db)}
    verified = temple_names(db, p.id)
    seen = set()
    for item in body.items:
        found = catalogue.get(item.rite_key)
        if found is None or not found["active"] or item.rite_key in seen:
            raise HTTPException(422, "badRite")
        seen.add(item.rite_key)
        if not found["min_paise"] <= item.dakshina_paise <= found["max_paise"]:
            raise HTTPException(422, "rateOutOfRange")
        if item.temple_id is not None and (item.temple_id not in verified or "temple" not in found["places"]):
            raise HTTPException(422, "badTemple")
    db.execute(delete(PartnerRite).where(PartnerRite.partner_id == p.id))
    for item in body.items:
        data = item.model_dump()
        if item.samagri_included:
            data["samagri_paise"] = 0
        db.add(PartnerRite(partner_id=p.id, user_id=me.id, **data))
    return _saved(db, p)


@router.put("/me/areas/{role}", dependencies=WRITE)
def put_areas(role: Literal["astrologer", "purohit"], db: DB, me: Me, body: AreasIn):
    p = _mine(db, me)
    if p.role(role) is None:
        raise HTTPException(409, "wrongStatus")
    wanted = {(a.state.strip(), a.district.strip(), a.taluka.strip()) for a in body.items}
    for state, district in {(s, d) for s, d, _ in wanted}:
        known = select(Place.id).where(Place.country == "IN", Place.state == state, Place.district == district)
        if db.scalar(known.limit(1)) is None:
            raise HTTPException(422, "badArea")
    db.execute(delete(PartnerArea).where(PartnerArea.partner_id == p.id, PartnerArea.role == role))
    for state, district, taluka in sorted(wanted):
        db.add(PartnerArea(partner_id=p.id, role=role, state=state, district=district, taluka=taluka, user_id=me.id))
    return _saved(db, p)


@router.put("/me/hours", dependencies=WRITE)
def put_hours(db: DB, me: Me, body: HoursIn):
    """Weekly hours (IST) and blocked dates of rites, replaced as a whole."""
    p = _purohit(db, me)
    if any(s.start >= s.end for s in body.hours):
        raise HTTPException(422, "badSlot")
    db.execute(delete(PartnerHours).where(PartnerHours.partner_id == p.id))
    db.execute(delete(PartnerBlockedDate).where(PartnerBlockedDate.partner_id == p.id))
    db.add_all([PartnerHours(id=new_id(), partner_id=p.id, user_id=me.id, **s.model_dump()) for s in body.hours])
    db.add_all([PartnerBlockedDate(partner_id=p.id, user_id=me.id, day=d) for d in set(body.blocked_dates)])
    return _saved(db, p)


@router.get("/me/demand", dependencies=SIGNUP)
def demand(db: DB, me: Me):
    """The coming muhurta days of the purohit's rites, at their own place, and how many bookings their districts
    have on each day (without who)."""
    p = _purohit(db, me)
    catalogue = {r["key"]: r for r in rites.catalogue(db)}
    offered = db.scalars(select(PartnerRite.rite_key).where(PartnerRite.partner_id == p.id, PartnerRite.active))
    activities: dict[str, list[str]] = {}
    for key in offered:
        found = catalogue.get(key)
        if found and found["needs_muhurta"] and found["muhurta_activity"]:
            activities.setdefault(found["muhurta_activity"], []).append(key)
    areas = db.scalars(select(PartnerArea).where(PartnerArea.partner_id == p.id, PartnerArea.role == "purohit")
                       .order_by(PartnerArea.state, PartnerArea.district, PartnerArea.taluka)).all()  # fmt: skip
    profile = db.get(PurohitProfile, p.id)
    here = (profile.latitude, profile.longitude) if profile and profile.latitude is not None else None
    if here is None and areas:
        here = area_point(db, areas[0].state, areas[0].district, areas[0].taluka)
    if here is None or not activities:
        return {"items": []}
    start = (now() + timedelta(hours=29, minutes=30)).date()  # tomorrow in India
    days: dict[date, set[str]] = {}
    for activity, keys in activities.items():
        for window in muhurta_search(me, activity, start, start + timedelta(days=DEMAND_DAYS - 1), *here, [],
                                     None).windows:  # fmt: skip
            days.setdefault(window.date, set()).update(keys)
    asked = select(ServiceBooking.start_at).where(
        ServiceBooking.kind == "rite", ServiceBooking.status.in_(("offered", "accepted")),
        ServiceBooking.district.in_({a.district for a in areas}), ServiceBooking.start_at >= now())  # fmt: skip
    counts = Counter((at + IST).date() for at in db.scalars(asked))
    return {"items": [{"date": day.isoformat(), "rites": sorted(keys), "bookings": counts[day]}
                      for day, keys in sorted(days.items())]}  # fmt: skip


@router.put("/me/references", dependencies=WRITE)
def put_references(db: DB, me: Me, body: ReferencesIn):
    """The people staff may call. A reference already checked stays as it is."""
    p = _purohit(db, me)
    db.execute(delete(PartnerReference).where(PartnerReference.partner_id == p.id,
                                              PartnerReference.outcome == "pending"))  # fmt: skip
    checked = db.scalar(select(func.count()).select_from(PartnerReference)
                        .where(PartnerReference.partner_id == p.id))  # fmt: skip
    if checked + len(body.items) > MAX_REFERENCES * 2:
        raise HTTPException(409, "tooManyReferences")
    for item in body.items:
        db.add(PartnerReference(id=new_id(), partner_id=p.id, user_id=me.id, outcome="pending",
                                data_enc=encrypt(item.model_dump())))  # fmt: skip
    return _saved(db, p)


@router.post("/me/temple-authorisations", status_code=201, dependencies=WRITE)
async def add_temple(request: Request, db: DB, me: Me, temple_name: str = Query(min_length=3, max_length=160)):
    """The trust's written authorisation is the body (main.py allows it the larger size)."""
    kind = request.headers.get("content-type", "").split(";")[0].strip().lower()
    body = await request.body()
    if len(body) > files.MAX_FILE:
        raise HTTPException(413, "uploadBadFile")
    if kind not in files.EXTENSIONS or not files.looks_like(body, kind):
        raise HTTPException(415, "uploadBadFile")
    return await run_in_threadpool(_add_temple, db, me, temple_name.strip(), kind, body)


def _add_temple(db, me: User, temple_name: str, kind: str, body: bytes) -> dict:
    p = _purohit(db, me)
    clean_public_text(temple_name)
    count = db.scalar(select(func.count()).select_from(TempleAuthorisation)
                      .where(TempleAuthorisation.partner_id == p.id))  # fmt: skip
    if count >= MAX_TEMPLES:
        raise HTTPException(409, "uploadLimit")
    folder = documents_dir()
    folder.mkdir(parents=True, exist_ok=True)
    # the name says nothing; the type is kept in it for the download
    path = folder / f"{new_id()}-{files.EXTENSIONS[kind]}.bin"
    path.write_bytes(encrypt_bytes(body))
    row = TempleAuthorisation(id=new_id(), partner_id=p.id, user_id=me.id, temple_name=temple_name,
                              file_path=str(path), status="pending")  # fmt: skip
    db.add(row)
    db.commit()
    return {"id": row.id, "temple_name": row.temple_name, "status": row.status}


def _astrologer_money(db, astrologer_id: str) -> dict:
    earned = db.scalars(select(Earning).where(Earning.astrologer_id == astrologer_id)).all()
    payouts = db.scalars(select(Payout).where(Payout.astrologer_id == astrologer_id)
                         .order_by(Payout.created_at.desc())).all()  # fmt: skip
    return {
        "outstanding_paise": sum(outstanding(e) for e in earned),
        "paid_paise": sum(x.amount_paise for x in payouts if x.status == "paid"),
        "payouts": [{"id": x.id, "at": iso(x.created_at), "amount_paise": x.amount_paise, "status": x.status}
                    for x in payouts],
    }  # fmt: skip


@router.get("/me/dashboard", dependencies=SIGNUP)
def dashboard(db: DB, me: Me):
    """One dashboard for both roles."""
    from backend.app.booking import service as booking  # it imports partners.service

    p = partner_of(db, me.id)
    if p is None:
        raise HTTPException(404, "notPartner")
    a = astrologer_of(db, p.id)
    sessions, appointments = [], []
    if a is not None:
        open_sessions = select(ConsultSession).where(
            ConsultSession.astrologer_id == a.id, ConsultSession.state.in_(OPEN_STATES))  # fmt: skip
        sessions = [{"id": s.id, "state": s.state, "type": s.type, "rate_paise": s.rate_paise,
                     "created_at": iso(s.created_at)} for s in db.scalars(open_sessions)]  # fmt: skip
        coming = select(Appointment).where(Appointment.astrologer_id == a.id, Appointment.status == "booked",
                                           Appointment.start_at >= now()).order_by(Appointment.start_at)  # fmt: skip
        appointments = [{"id": x.id, "type": x.type, "state": x.status, "start_at": iso(x.start_at),
                         "minutes": int((x.end_at - x.start_at).total_seconds() // 60)}
                        for x in db.scalars(coming.limit(50))]  # fmt: skip
    purohit = p.role("purohit")
    return {
        "partner": {"id": p.id, "display_name": p.display_name, "kyc_status": p.kyc_status},
        "roles": {r.role: {"status": r.status, "rating": rating(r), "rating_count": r.rating_count} for r in p.roles},
        # shown before the partner accepts anything
        "commission_bps": {k: commission_bps(db, p.id, k) for k in ("session", "appointment", "in_person", "rite")},
        "bookings": booking.bookings_of_partner(db, p.id), "sessions": sessions, "appointments": appointments,
        "earnings": {
            "astrologer": _astrologer_money(db, a.id) if a is not None else None,
            "purohit": booking.earnings_of_partner(db, p.id) if purohit is not None else None,
        },
        "documents": {
            "agreement_version": p.agreement_version or None, "agreed_at": iso(p.agreed_at),
            "kyc_status": p.kyc_status,
            "temples": [{"id": t.id, "temple_name": t.temple_name, "status": t.status} for t in db.scalars(
                select(TempleAuthorisation).where(TempleAuthorisation.partner_id == p.id))],
        },
    }  # fmt: skip
