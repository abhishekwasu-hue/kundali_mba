"""The partner identity and what other parts ask of the partner code (contract: plan.md)."""

import math
import secrets
from datetime import datetime, timedelta
from pathlib import Path

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.db import Place
from backend.app.partners import rites
from backend.app.partners.config import partners_config
from backend.app.partners.models import (
    ROLES,
    PartnerArea,
    PartnerBlockedDate,
    PartnerHours,
    PartnerRite,
    PartnerRole,
    PurohitProfile,
    ServicePartner,
    TempleAuthorisation,
)
from backend.app.security import new_id
from backend.app.store.models import PujaPartner

IST = timedelta(minutes=330)
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
# which role's commission a kind of booking carries
ROLE_OF = {"session": "astrologer", "appointment": "astrologer", "in_person": "astrologer", "rite": "purohit"}
MODE_PLACE = {"home": "home", "temple": "temple", "online": "online-sankalp"}


def partner_of(db: Session, user_id: str) -> ServicePartner | None:
    return db.scalar(select(ServicePartner).where(ServicePartner.user_id == user_id))


def new_referral_code() -> str:
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(8))


def ensure_partner(db: Session, user_id: str) -> ServicePartner:
    """The account's one partner row, made if missing. The caller commits."""
    row = partner_of(db, user_id)
    if row is None:
        row = ServicePartner(id=new_id(), user_id=user_id, display_name="", photo_url="", languages="",
                             experience_years=0, kyc_status="none", public_listing=False,
                             referral_code=new_referral_code())  # fmt: skip
        db.add(row)
    return row


def ensure_role(partner: ServicePartner, role: str) -> PartnerRole:
    """The partner's row for a role, added as `applied` if missing. The caller commits.
    For `astrologer` use consult.onboarding (an Astrologer row is needed too)."""
    if role not in ROLES:
        raise ValueError(role)
    row = partner.role(role)
    if row is None:
        row = PartnerRole(partner_id=partner.id, role=role, user_id=partner.user_id, status="applied",
                          rating_sum=0, rating_count=0)  # fmt: skip
        partner.roles.append(row)
    return row


def is_approved(partner: ServicePartner, role: str) -> bool:
    """Approved in this role, with the shared identity check done."""
    row = partner.role(role)
    return row is not None and row.status == "approved" and partner.kyc_status == "verified"


def commission_bps(db: Session, partner_id: str, booking_type: str) -> int:
    """session | appointment | in_person | rite. The role's override wins over config."""
    role = ROLE_OF[booking_type]
    override = db.scalar(select(PartnerRole.commission_bps).where(
        PartnerRole.partner_id == partner_id, PartnerRole.role == role))  # fmt: skip
    return override if override is not None else partners_config()["commission_bps"][booking_type]


# -- payouts of an approved purohit ------------------------------------------------------------------------


def puja_partner(db: Session, partner_id: str) -> PujaPartner | None:
    return db.scalar(select(PujaPartner).where(PujaPartner.service_partner_id == partner_id))


def sync_puja_partner(db: Session, partner: ServicePartner) -> PujaPartner | None:
    """The `PujaPartner` through which an approved purohit is paid (store/payouts.py), kept in step with the partner.
    Made on the first approval. Bank details are copied only while staff have verified them. The caller commits."""
    row = puja_partner(db, partner.id)
    role = partner.role("purohit")
    if role is None or (row is None and role.status != "approved"):
        return row
    if row is None:
        row = PujaPartner(id=new_id(), kind="pandit", name="", contact_enc="", bank_enc="",
                          service_partner_id=partner.id)  # fmt: skip
        db.add(row)
    row.name, row.active = partner.display_name, role.status == "approved"
    row.commission_bps = commission_bps(db, partner.id, "rite")
    if partner.bank_enc:  # nothing on record leaves what finance entered in the store admin
        row.bank_enc = partner.bank_enc if partner.kyc_status == "verified" else ""
    db.flush()
    return row


# -- matching ----------------------------------------------------------------------------------------------


def _km(a: tuple[float, float], b: tuple[float, float]) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    x = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return round(2 * 6371 * math.asin(math.sqrt(x)), 1)


def area_point(db: Session, state: str, district: str, taluka: str = "") -> tuple[float, float] | None:
    """A reference point of the taluka, else of the district: the gazetteer's town of that name."""
    query = select(Place).where(Place.country == "IN", Place.district == district)
    if state:
        query = query.where(Place.state == state)
    query = query.order_by(Place.population.desc())
    for name in (taluka, district):
        if name and (found := db.scalar(query.where(Place.name == name).limit(1))):
            return found.latitude, found.longitude
    found = db.scalar(query.limit(1))
    return (found.latitude, found.longitude) if found else None


def serves(areas, state: str, district: str, taluka: str = "") -> bool:
    """An area of the whole district covers its talukas; a search without a taluka finds any part of the district."""
    return any(
        a.district == district and (not state or a.state == state) and (not taluka or a.taluka in ("", taluka))
        for a in areas
    )


def open_at(hours, blocked: set, start_at: datetime, minutes: int) -> bool:
    """`start_at` is naive UTC; the calendar is in IST."""
    local = start_at + IST
    end = local + timedelta(minutes=minutes)
    if local.date() in blocked:
        return False
    at = f"{local:%H:%M}"
    last = "24:00" if end.date() > local.date() else f"{end:%H:%M}"
    return any(h.weekday == local.weekday() and h.start <= at and last <= h.end for h in hours)


def languages(partner: ServicePartner) -> list[str]:
    return [v for v in partner.languages.split(",") if v]


def rating(role: PartnerRole | None) -> float | None:
    return round(role.rating_sum / role.rating_count, 1) if role and role.rating_count else None


def temple_names(db: Session, partner_id: str) -> dict[str, str]:
    """Verified temples only: any other name is never shown."""
    rows = db.scalars(select(TempleAuthorisation).where(
        TempleAuthorisation.partner_id == partner_id, TempleAuthorisation.status == "verified"))  # fmt: skip
    return {r.id: r.temple_name for r in rows}


def match_purohits(db: Session, rite_key: str, *, state: str, district: str, taluka: str = "", lang: str = "",
                   start_at: datetime, mode: str) -> list[dict]:  # fmt: skip
    """Approved purohits who offer this rite in this way at this time (`start_at` naive UTC), nearest first, then
    rating and price. No paid placement."""
    from backend.app.booking import service as booking  # it imports this module

    found = rites.rite(db, rite_key)
    if found is None or not found["active"] or MODE_PLACE.get(mode) not in found["places"]:
        return []
    minutes = found["duration_minutes"]
    query = (
        select(ServicePartner, PurohitProfile, PartnerRite)
        .join(PartnerRole, (PartnerRole.partner_id == ServicePartner.id) & (PartnerRole.role == "purohit"))
        .join(PurohitProfile, PurohitProfile.partner_id == ServicePartner.id)
        .join(PartnerRite, (PartnerRite.partner_id == ServicePartner.id) & (PartnerRite.rite_key == rite_key))
        .where(PartnerRole.status == "approved", ServicePartner.kyc_status == "verified",
               PurohitProfile.accepting, PartnerRite.active)
    )  # fmt: skip
    if lang:
        query = query.where(ServicePartner.languages.contains(f",{lang},"))
    if mode == "online":
        query = query.where(PurohitProfile.online_sankalp)
    if mode == "home":
        query = query.where(PurohitProfile.home_radius_km > 0)
    busy = booking.busy_partner_ids(db, start_at, start_at + timedelta(minutes=minutes))
    day = (start_at + IST).date()
    here = area_point(db, state, district, taluka) if district else None
    out = []
    for partner, profile, offer in db.execute(query).all():
        if partner.id in busy:
            continue
        areas = db.scalars(select(PartnerArea).where(
            PartnerArea.partner_id == partner.id, PartnerArea.role == "purohit")).all()  # fmt: skip
        if mode != "online" and not serves(areas, state, district, taluka):
            continue
        temples = temple_names(db, partner.id)
        if mode == "temple" and "temple" in found["places"] and offer.temple_id and offer.temple_id not in temples:
            continue
        hours = db.scalars(select(PartnerHours).where(PartnerHours.partner_id == partner.id)).all()
        blocked = {day} if db.get(PartnerBlockedDate, (partner.id, day)) else set()
        if not open_at(hours, blocked, start_at, minutes):
            continue
        base = (profile.latitude, profile.longitude) if profile.latitude is not None else None
        if base is None and areas:
            base = area_point(db, areas[0].state, areas[0].district, areas[0].taluka)
        role = partner.role("purohit")
        out.append({
            "partner_id": partner.id, "user_id": partner.user_id, "name": partner.display_name,
            "photo_url": partner.photo_url, "languages": languages(partner), "rating": rating(role),
            "rating_count": role.rating_count, "distance_km": _km(here, base) if here and base else None,
            "dakshina_paise": offer.dakshina_paise, "samagri_included": offer.samagri_included,
            "samagri_paise": offer.samagri_paise, "travel_paise": offer.travel_paise if mode == "home" else 0,
            "commission_bps": commission_bps(db, partner.id, "rite"),
            "temple_name": temples.get(offer.temple_id or "", ""),
            "traditions": [v for v in profile.traditions.split(",") if v],
        })  # fmt: skip
    out.sort(key=lambda r: (r["distance_km"] is None, r["distance_km"] or 0, -(r["rating"] or 0),
                            r["dakshina_paise"] + r["samagri_paise"] + r["travel_paise"], r["partner_id"]))  # fmt: skip
    return out


# -- account deletion and stored files ---------------------------------------------------------------------


def documents_dir() -> Path:
    """Temple authorisations, encrypted, next to the export files."""
    return Path(get_settings().export_dir).parent / "partner_docs"


def forget(db: Session, user_id: str) -> None:
    """Before account deletion: the payout record of a self-registered purohit is closed and emptied."""
    ids = select(ServicePartner.id).where(ServicePartner.user_id == user_id)
    db.execute(update(PujaPartner).where(PujaPartner.service_partner_id.in_(ids))
               .values(active=False, name="-", contact_enc="", bank_enc=""))  # fmt: skip
    db.execute(delete(TempleAuthorisation).where(TempleAuthorisation.user_id == user_id))


def sweep_files(db: Session, older_than_seconds: int) -> None:
    """Files no authorisation row points to (rejected uploads, deleted accounts)."""
    import time

    folder = documents_dir()
    if not folder.is_dir():
        return
    kept = {Path(p).name for p in db.scalars(select(TempleAuthorisation.file_path))}
    for path in folder.glob("*.bin"):
        if path.name not in kept and time.time() - path.stat().st_mtime > older_than_seconds:
            path.unlink(missing_ok=True)
