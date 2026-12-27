"""Astrologer's side: application, skills test, agreement, profile, rates, availability, payout account, earnings."""

import logging
import re
from datetime import datetime, timedelta
from typing import Literal
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import delete, select

from backend.app.config import get_settings
from backend.app.consult import moderation
from backend.app.consult.common import Id, adult, iso, my_astrologer
from backend.app.consult.config import consult
from backend.app.consult.earnings import outstanding
from backend.app.consult.models import (
    OPEN_STATES,
    Astrologer,
    AstrologerApplication,
    AstrologerRate,
    AvailabilitySlot,
    ConsultSession,
    Earning,
    Payout,
)
from backend.app.db import now
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import any_feature
from backend.app.money import billing as money_billing
from backend.app.money.gateway import NotConfigured, get_gateway
from backend.app.partners.service import ensure_partner, sync_puja_partner
from backend.app.security import decrypt, encrypt, new_id
from backend.app.store.partners import BankIn

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/astrologer", tags=["E"])
Lang3 = Literal["mr", "hi", "en"]
Tag = Field(min_length=2, max_length=24, pattern=r"^[a-z][a-z_-]*$")


class Bio(BaseModel):
    mr: str = Field("", max_length=1000)
    hi: str = Field("", max_length=1000)
    en: str = Field("", max_length=1000)


class ApplicationIn(BaseModel):
    display_name: str = Field(min_length=2, max_length=80)
    experience_years: int = Field(ge=0, le=80)
    systems: list[str] = Field(min_length=1, max_length=10)
    languages: list[Lang3] = Field(min_length=1, max_length=3)
    skills: list[str] = Field(min_length=1, max_length=10)
    sample_work: str = Field(min_length=20, max_length=4000)


class Answer(BaseModel):
    chart_id: str = Field(max_length=40)
    text: str = Field(min_length=20, max_length=2500)


class TestIn(BaseModel):
    answers: list[Answer] = Field(min_length=3, max_length=3)


class AgreementIn(BaseModel):
    version: str = Field(max_length=8)
    accept: bool


class ProfileIn(BaseModel):
    display_name: str | None = Field(None, min_length=2, max_length=80)
    bio: Bio | None = None
    photo_url: str | None = Field(None, max_length=300, pattern=r"^(https://\S+)?$")
    languages: list[Lang3] | None = Field(None, min_length=1, max_length=3)
    skills: list[str] | None = Field(None, min_length=1, max_length=10)
    experience_years: int | None = Field(None, ge=0, le=80)


class ListingIn(BaseModel):
    listed: bool


class RatesIn(BaseModel):
    """Paise per minute for each kind offered; a kind left out keeps its rate."""

    chat: int | None = Field(None, gt=0, le=10_000_000)
    voice: int | None = Field(None, gt=0, le=10_000_000)
    video: int | None = Field(None, gt=0, le=10_000_000)


class OnlineIn(BaseModel):
    online: bool


class Slot(BaseModel):
    weekday: int = Field(ge=0, le=6)
    start: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    end: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")


class AvailabilityIn(BaseModel):
    slots: list[Slot] = Field(max_length=50)


class PayoutAccountIn(BaseModel):
    email: str = Field(min_length=5, max_length=120, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    phone: str = Field(pattern=r"^\+?\d{10,13}$")


class AstrologerBankIn(BankIn):
    """An account with its IFSC, or a UPI id, not both. Plain ASCII, as banks have it. No Aadhaar. A PAN left empty
    keeps the one on record."""

    account_name: str = Field(min_length=2, max_length=120, pattern=r"^[ -~]*[A-Za-z][ -~]*$")
    account_number: str = Field("", pattern=r"^([0-9]{6,20})?$")
    upi: str = Field("", pattern=r"^([A-Za-z0-9._-]{2,64}@[A-Za-z]{2,32})?$")
    pan: str = Field("", pattern=r"^([A-Z]{5}[0-9]{4}[A-Z])?$")

    @model_validator(mode="after")
    def one_way_to_pay(self):
        account = bool(self.account_number), bool(self.ifsc)
        if account != ((False, False) if self.upi else (True, True)):
            raise ValueError("an account with IFSC, or a UPI id")
        return self


def tags(values: list[str]) -> str:
    cleaned = sorted({v.strip().lower() for v in values})
    if any(not re.fullmatch(r"[a-z][a-z_-]{1,23}", v) for v in cleaned):
        raise HTTPException(422, "badSkill")
    return "," + ",".join(cleaned) + ","


def untag(value: str) -> list[str]:
    return [v for v in value.split(",") if v]


def clean_public_text(*texts: str) -> None:
    for text in texts:
        if moderation.PROFILE_REFUSED & set(moderation.flags(text)):
            raise HTTPException(422, "contentNotAllowed")


def check_photo(url: str) -> None:
    """A photo link may only point to a host the site's owner allowed."""
    hosts = {h.strip().lower() for h in get_settings().photo_hosts.split(",") if h.strip()}
    parts = urlsplit(url)
    if parts.username or parts.password or (parts.hostname or "") not in hosts or "\\" in url:
        raise HTTPException(422, "contentNotAllowed")


def application_of(db, astrologer: Astrologer) -> AstrologerApplication:
    return db.scalars(select(AstrologerApplication).where(AstrologerApplication.astrologer_id == astrologer.id)).one()


def rates_of(db, astrologer_id: str) -> dict[str, int]:
    rows = db.scalars(select(AstrologerRate).where(AstrologerRate.astrologer_id == astrologer_id))
    return {r.type: r.paise_per_minute for r in rows}


def status_view(db, a: Astrologer) -> dict:
    app = application_of(db, a)
    return {
        "id": a.id, "status": a.status, "display_name": a.display_name, "test_done": "answers" in decrypt(app.data_enc),
        "test_passed": app.test_passed, "interview_at": iso(app.interview_at), "kyc_status": a.kyc_status,
        "public_listing": a.public_listing, "has_bank": bool(a.bank_enc), "has_pan": bool(a.pan_enc),
        "bank_payouts": get_settings().bank_payouts_enabled,
        "agreement_version": app.agreement_version or a.partner.agreement_version or None,
        "agreement_needed": consult(db)["agreement_version"],
        "intro_opt_in": a.intro_opt_in, "inperson_paise": a.inperson_paise,
        "has_office_address": bool(a.office_address_enc), "online": a.online, "rates": rates_of(db, a.id),
        "bio": decrypt(a.bio_enc) if a.bio_enc else {},
        "languages": untag(a.languages), "skills": untag(a.skills), "photo_url": a.photo_url,
    }  # fmt: skip


@router.post("/application", status_code=201, dependencies=[write_limit])
def apply(db: DB, me: Me, body: ApplicationIn):
    """One application per account; a rejected one may be sent again."""
    adult(me)
    clean_public_text(body.display_name)
    row = db.scalar(select(Astrologer).where(Astrologer.user_id == me.id))
    if row and row.status != "rejected":
        raise HTTPException(409, "alreadyApplied")
    if row is None:
        row = Astrologer(id=new_id(), user_id=me.id, partner=ensure_partner(db, me.id))
        db.add(row)
        app = AstrologerApplication(id=new_id(), user_id=me.id, astrologer_id=row.id)
        db.add(app)
    else:
        app = application_of(db, row)
    row.status, row.display_name, row.experience_years = "applied", body.display_name, body.experience_years
    row.languages, row.skills = tags(body.languages), tags(body.skills)
    app.data_enc = encrypt({"systems": body.systems, "sample_work": body.sample_work})
    app.test_score, app.test_passed, app.interview_at = None, False, None
    app.agreed_at, app.agreement_version = None, ""
    db.commit()
    return status_view(db, row)


@router.get("/status")
def status(db: DB, me: Me, probe: bool = False):
    """`probe`: the apply screen asks whether there is an application at all, and "no" is not an error."""
    try:
        return status_view(db, my_astrologer(db, me))
    except HTTPException as refused:
        if probe and refused.detail == "notAstrologer":
            return {"applied": False}
        raise


@router.get("/test")
def test_charts(db: DB, me: Me):
    my_astrologer(db, me)
    cfg = consult(db)
    return {"charts": cfg["test_charts"], "criteria": cfg["rubric"]["criteria"]}


@router.post("/test", dependencies=[write_limit])
def take_test(db: DB, me: Me, body: TestIn):
    a = my_astrologer(db, adult(me), lock=True)
    if a.status != "applied":
        raise HTTPException(409, "wrongStatus")
    wanted = {c["id"] for c in consult(db)["test_charts"]}
    if {x.chart_id for x in body.answers} != wanted:
        raise HTTPException(422, "badTest")
    app = application_of(db, a)
    app.data_enc = encrypt(decrypt(app.data_enc) | {"answers": {x.chart_id: x.text for x in body.answers}})
    a.status = "test"
    db.commit()
    return status_view(db, a)


@router.post("/agreement", dependencies=[write_limit])
def agreement(db: DB, me: Me, body: AgreementIn):
    a = my_astrologer(db, adult(me), lock=True)
    if not body.accept or body.version != consult(db)["agreement_version"] or a.status == "rejected":
        raise HTTPException(409, "agreementNeeded")
    app = application_of(db, a)
    app.agreement_version, app.agreed_at = body.version, now()
    a.partner.agreement_version, a.partner.agreed_at = app.agreement_version, app.agreed_at  # counts for every role
    db.commit()
    return status_view(db, a)


@router.put("/profile", dependencies=[write_limit])
def profile(db: DB, me: Me, body: ProfileIn):
    a = my_astrologer(db, adult(me), lock=True)
    if body.photo_url:
        check_photo(body.photo_url)
    bio = body.bio.model_dump() if body.bio else {}
    clean_public_text(body.display_name or "", *bio.values())
    if body.bio:
        a.bio_enc = encrypt({k: v for k, v in bio.items() if v.strip()})
    for name in ("display_name", "photo_url", "experience_years"):
        if getattr(body, name) is not None:
            setattr(a, name, getattr(body, name))
    if body.languages:
        a.languages = tags(body.languages)
    if body.skills:
        a.skills = tags(body.skills)
    db.commit()
    return status_view(db, a)


@router.put("/public-listing", dependencies=[write_limit])
def public_listing(db: DB, me: Me, body: ListingIn):
    a = my_astrologer(db, adult(me), lock=True)
    a.public_listing = body.listed
    db.commit()
    return status_view(db, a)


class IntroIn(BaseModel):
    opt_in: bool


class InPersonIn(BaseModel):
    """Consultation at the astrologer's place. No fee: not offered."""

    inperson_paise: int | None = Field(None, gt=0, le=10_000_000)
    office_address: str = Field("", max_length=400)


@router.put("/intro", dependencies=[any_feature("partner_signup", "area_marketplace"), write_limit])
def intro(db: DB, me: Me, body: IntroIn):
    """Short first sessions at the platform's intro price, for which the astrologer earns nothing."""
    a = my_astrologer(db, adult(me), lock=True)
    a.intro_opt_in = body.opt_in
    db.commit()
    return status_view(db, a)


@router.put("/in-person", dependencies=[any_feature("partner_signup", "area_marketplace"), write_limit])
def in_person(db: DB, me: Me, body: InPersonIn):
    """The address is shown to a customer only after a paid booking (part "booking")."""
    a = my_astrologer(db, adult(me), lock=True)
    address = body.office_address.strip()
    if body.inperson_paise and not address and not a.office_address_enc:
        raise HTTPException(422, "officeAddressNeeded")
    a.inperson_paise = body.inperson_paise
    if address:
        a.office_address_enc = encrypt(address)
    db.commit()
    return status_view(db, a)


@router.put("/rates", dependencies=[write_limit])
def rates(db: DB, me: Me, body: RatesIn):
    a = my_astrologer(db, adult(me), lock=True)
    all_limits = consult(db)["rates_paise_per_minute"]
    for kind, paise in body.model_dump(exclude_none=True).items():
        limits = all_limits.get(kind) or all_limits["chat"]  # an older override names chat only
        if not limits["min"] <= paise <= limits["max"]:
            raise HTTPException(422, "rateOutOfRange")
        row = db.get(AstrologerRate, (a.id, kind))
        if row is None:
            db.add(AstrologerRate(astrologer_id=a.id, type=kind, paise_per_minute=paise))
        else:
            row.paise_per_minute = paise
    db.commit()
    return {"chat": body.chat}


def can_serve(a: Astrologer) -> bool:
    return a.status == "approved" and a.kyc_status == "verified"


@router.put("/status", dependencies=[write_limit])
def online(db: DB, me: Me, body: OnlineIn):
    a = my_astrologer(db, adult(me), lock=True)
    if body.online and not can_serve(a):
        raise HTTPException(409, "notApproved")
    a.online = body.online
    db.commit()
    return {"online": a.online}


@router.post("/availability", dependencies=[write_limit])
def availability(db: DB, me: Me, body: AvailabilityIn):
    """The weekly calendar, replaced as a whole (times in IST)."""
    a = my_astrologer(db, adult(me), lock=True)
    if any(s.start >= s.end for s in body.slots):
        raise HTTPException(422, "badSlot")
    db.execute(delete(AvailabilitySlot).where(AvailabilitySlot.astrologer_id == a.id))
    db.add_all([AvailabilitySlot(astrologer_id=a.id, **s.model_dump()) for s in body.slots])
    db.commit()
    return {"slots": [s.model_dump() for s in body.slots]}


@router.post("/payout-account", dependencies=[write_limit])
def payout_account(db: DB, me: Me, body: PayoutAccountIn):
    """Create the gateway's linked account once; identity and bank details are given to the gateway, not to us."""
    a = my_astrologer(db, adult(me), lock=True)
    if a.bank_enc:  # the gateway's KYC says nothing about the bank details staff have to verify
        raise HTTPException(409, "bankDetailsSet")
    try:
        gateway = get_gateway()
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    try:
        if not a.linked_account_id:
            a.linked_account_id = gateway.create_linked_account(a.id, a.display_name, body.email, body.phone)
            a.kyc_status = "pending"
            db.flush()
        if gateway.linked_account_status(a.linked_account_id) == "activated":
            a.kyc_status = "verified"
    except Exception as error:
        log.warning("linked account not ready: %s", type(error).__name__)
        db.rollback()
        raise HTTPException(503, "paymentsUnavailable") from error
    db.commit()
    return {"kyc_status": a.kyc_status}


@router.put("/bank", dependencies=[write_limit])
def put_bank(db: DB, me: Me, body: AstrologerBankIn):
    """Where payouts by bank transfer go. New or changed details wait for staff to verify them; until then nothing
    is paid and no new consultation starts."""
    if not get_settings().bank_payouts_enabled:
        raise HTTPException(409, "bankPayoutsOff")
    a = my_astrologer(db, adult(me), lock=True)
    if a.status == "rejected":
        raise HTTPException(409, "wrongStatus")
    bank = body.model_dump(exclude={"pan"})
    changed = not a.bank_enc or decrypt(a.bank_enc) != bank
    if changed:
        a.bank_enc = encrypt(bank)
    if body.pan and (not a.pan_enc or decrypt(a.pan_enc) != body.pan):
        a.pan_enc, changed = encrypt(body.pan), True
    if changed:
        a.kyc_status, a.online = "pending", False
        sync_puja_partner(db, a.partner)
        money_billing.audit(db, me.id, "astrologer_bank", a.id)  # never the numbers
    db.commit()
    return {"kyc_status": a.kyc_status, "has_bank": True, "has_pan": bool(a.pan_enc)}


@router.get("/sessions")
def incoming(db: DB, me: Me):
    """Requests and running sessions waiting for this astrologer."""
    a = my_astrologer(db, me)
    query = select(ConsultSession).where(ConsultSession.astrologer_id == a.id, ConsultSession.state.in_(OPEN_STATES))
    return {"items": [{"id": s.id, "state": s.state, "type": s.type, "rate_paise": s.rate_paise,
                       "created_at": iso(s.created_at)} for s in db.scalars(query)]}  # fmt: skip


def _payout_view(p: Payout) -> dict:
    return {"id": p.id, "at": iso(p.created_at), "amount_paise": p.amount_paise, "tds_paise": p.tds_paise,
            "tcs_paise": p.tcs_paise, "net_paise": p.amount_paise - p.tds_paise - p.tcs_paise, "status": p.status,
            "method": p.method, "utr": (p.provider_ref or "") if p.method == "bank" else "",
            "return_reference": p.return_reference}  # fmt: skip


def _earning_view(e: Earning) -> dict:
    return {"session_id": e.session_id, "at": iso(e.created_at), "gross_paise": e.gross_paise,
            "commission_paise": e.commission_paise, "net_paise": e.net_paise, "reversed_paise": e.reversed_paise,
            "outstanding_paise": outstanding(e), "available_at": iso(e.available_at)}  # fmt: skip


@router.get("/earnings")
def earnings_list(db: DB, me: Me, cursor: Id | None = None, limit: int = Query(30, ge=1, le=100)):
    a = my_astrologer(db, me)
    query = select(Earning).where(Earning.astrologer_id == a.id).order_by(Earning.created_at.desc(), Earning.id.desc())
    rows = db.scalars(query).all()
    start = next((i + 1 for i, e in enumerate(rows) if e.id == cursor), 0)
    page = rows[start : start + limit]
    payouts = db.scalars(select(Payout).where(Payout.astrologer_id == a.id).order_by(Payout.created_at.desc()))
    return {
        "outstanding_paise": sum(outstanding(e) for e in rows), "items": [_earning_view(e) for e in page],
        "next_cursor": page[-1].id if page and start + limit < len(rows) else None,
        "payouts": [_payout_view(p) for p in payouts],
    }  # fmt: skip


@router.get("/statements")
def statement(db: DB, me: Me, month: str = Query(pattern=r"^20\d\d-(0[1-9]|1[0-2])$")):
    """One calendar month (IST): earnings by the day each session ended, payouts by the day they were created."""
    a = my_astrologer(db, me)
    year, number = int(month[:4]), int(month[5:])
    ist = timedelta(minutes=330)
    start = datetime(year, number, 1) - ist
    end = datetime(year + number // 12, number % 12 + 1, 1) - ist
    query = select(Earning).where(
        Earning.astrologer_id == a.id, Earning.created_at >= start,
        Earning.created_at < end).order_by(Earning.created_at)  # fmt: skip
    rows = db.scalars(query).all()
    totals = {name: sum(getattr(e, name) for e in rows)
              for name in ("gross_paise", "commission_paise", "net_paise", "reversed_paise")}  # fmt: skip
    sent = db.scalars(select(Payout).where(
        Payout.astrologer_id == a.id, Payout.created_at >= start,
        Payout.created_at < end).order_by(Payout.created_at))  # fmt: skip
    return {"month": month, "totals": totals, "items": [_earning_view(e) for e in rows],
            "payouts": [_payout_view(p) for p in sent]}  # fmt: skip


TEMPLATES = ("summaryTemplateGuidance", "summaryTemplateFollowUp")


@router.get("/summary-templates")
def templates(db: DB, me: Me):
    my_astrologer(db, me)
    return {"template_keys": list(TEMPLATES)}
