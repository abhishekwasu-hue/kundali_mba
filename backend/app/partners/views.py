"""A partner as they see themselves and as staff see them. Never used for what customers see."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.consult.common import iso
from backend.app.consult.config import consult
from backend.app.consult.models import Astrologer
from backend.app.partners.models import (
    PartnerArea,
    PartnerBlockedDate,
    PartnerHours,
    PartnerReference,
    PartnerRite,
    PurohitProfile,
    ServicePartner,
    TempleAuthorisation,
)
from backend.app.partners.service import languages
from backend.app.security import decrypt


def rows(db: Session, model, partner_id: str, *order) -> list:
    return list(db.scalars(select(model).where(model.partner_id == partner_id).order_by(*order)))


def astrologer_of(db: Session, partner_id: str) -> Astrologer | None:
    return db.scalar(select(Astrologer).where(Astrologer.partner_id == partner_id))


def _purohit(db: Session, partner_id: str) -> dict | None:
    p = db.get(PurohitProfile, partner_id)
    if p is None:
        return None
    return {"traditions": [v for v in p.traditions.split(",") if v], "home_radius_km": p.home_radius_km,
            "latitude": p.latitude, "longitude": p.longitude, "online_sankalp": p.online_sankalp,
            "accepting": p.accepting}  # fmt: skip


def rites_offered(db: Session, partner_id: str) -> list[dict]:
    return [{"rite_key": r.rite_key, "dakshina_paise": r.dakshina_paise, "samagri_included": r.samagri_included,
             "samagri_paise": r.samagri_paise, "travel_paise": r.travel_paise, "temple_id": r.temple_id,
             "active": r.active} for r in rows(db, PartnerRite, partner_id, PartnerRite.rite_key)]  # fmt: skip


def areas(db: Session, partner_id: str) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for a in rows(db, PartnerArea, partner_id, PartnerArea.state, PartnerArea.district, PartnerArea.taluka):
        out.setdefault(a.role, []).append({"state": a.state, "district": a.district, "taluka": a.taluka})
    return out


def partner_view(db: Session, p: ServicePartner) -> dict:
    a = astrologer_of(db, p.id)
    return {
        "exists": True, "id": p.id, "display_name": p.display_name, "photo_url": p.photo_url,
        "languages": languages(p), "experience_years": p.experience_years,
        "bio": decrypt(p.bio_enc) if p.bio_enc else {}, "public_listing": p.public_listing, "kyc_status": p.kyc_status,
        "has_bank": bool(p.bank_enc), "has_pan": bool(p.pan_enc), "bank_payouts": get_settings().bank_payouts_enabled,
        "agreement_version": p.agreement_version or None, "agreement_needed": consult(db)["agreement_version"],
        "referral_code": p.referral_code, "progress": decrypt(p.progress_enc) if p.progress_enc else {},
        "roles": {r.role: {"status": r.status, "verified_at": iso(r.verified_at)} for r in p.roles},
        "purohit": _purohit(db, p.id), "rites": rites_offered(db, p.id), "areas": areas(db, p.id),
        "hours": [{"weekday": h.weekday, "start": h.start, "end": h.end}
                  for h in rows(db, PartnerHours, p.id, PartnerHours.weekday, PartnerHours.start)],
        "blocked_dates": [b.day.isoformat() for b in rows(db, PartnerBlockedDate, p.id, PartnerBlockedDate.day)],
        "references": [{"id": r.id, **decrypt(r.data_enc), "outcome": r.outcome}
                       for r in rows(db, PartnerReference, p.id, PartnerReference.created_at, PartnerReference.id)],
        "temples": [{"id": t.id, "temple_name": t.temple_name, "status": t.status}
                    for t in rows(db, TempleAuthorisation, p.id, TempleAuthorisation.created_at)],
        "astrologer": None if a is None else {
            "id": a.id, "status": a.status, "intro_opt_in": a.intro_opt_in, "inperson_paise": a.inperson_paise,
            "office_address": decrypt(a.office_address_enc) if a.office_address_enc else ""},
    }  # fmt: skip
