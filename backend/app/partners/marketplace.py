"""Rites catalogue and service partners near me (A5A). Only approved partners who consented to be listed are shown,
and never a phone number or an address. Order: rating, distance, price; no paid placement."""

from datetime import timedelta
from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.consult.common import blocked_between, iso
from backend.app.consult.directory import intro_offer
from backend.app.consult.models import Astrologer, Review
from backend.app.consult.onboarding import rates_of, untag
from backend.app.db import Place, now
from backend.app.deps import DB, client_of, token_user
from backend.app.flags import any_feature, feature
from backend.app.partners import rites
from backend.app.partners.models import (
    MarketplaceEvent,
    PartnerArea,
    PartnerHours,
    PartnerReference,
    PartnerRite,
    PartnerRole,
    PurohitProfile,
    ServicePartner,
)
from backend.app.partners.service import _km, area_point, languages, serves, temple_names
from backend.app.security import decrypt, limiter
from backend.app.trust import guard

EVENTS_PER_HOUR = 60  # counted searches and views of one client
router = APIRouter(prefix="/api/v1", tags=["P17"])
Lang = Query("mr", pattern="^(mr|hi|en)$")


def _approved_roles(p: ServicePartner) -> list[str]:
    return sorted(r.role for r in p.roles if r.status == "approved")


def listed_partners(db: Session) -> list[ServicePartner]:
    """Approved in a role, identity checked, and consented to a public listing."""
    query = select(ServicePartner).where(
        ServicePartner.public_listing, ServicePartner.kyc_status == "verified",
        ServicePartner.id.in_(select(PartnerRole.partner_id).where(PartnerRole.status == "approved")),
    ).order_by(ServicePartner.created_at, ServicePartner.id)  # fmt: skip
    return list(db.scalars(query))


def badges(db: Session, p: ServicePartner, a: Astrologer | None) -> list[str]:
    """Only the checks actually done; never "certified"."""
    out = ["kyc"] if p.kyc_status == "verified" else []
    roles = _approved_roles(p)
    if "purohit" in roles and db.scalar(select(PartnerReference.id).where(
            PartnerReference.partner_id == p.id, PartnerReference.outcome == "positive").limit(1)):  # fmt: skip
        out.append("references")
    if "astrologer" in roles and a is not None:
        from backend.app.consult.models import AstrologerApplication

        passed = db.scalar(select(AstrologerApplication.test_passed)
                           .where(AstrologerApplication.astrologer_id == a.id))  # fmt: skip
        if passed:
            out.append("test")
    return out


def card(db: Session, p: ServicePartner, lang: str, here=None) -> dict:
    roles = _approved_roles(p)
    a = db.scalar(select(Astrologer).where(Astrologer.partner_id == p.id)) if "astrologer" in roles else None
    profile = db.get(PurohitProfile, p.id) if "purohit" in roles else None
    catalogue = {r["key"]: r for r in rites.catalogue(db) if r["active"]} if profile else {}
    offered = [
        {"rite_key": r.rite_key, "name": catalogue[r.rite_key]["names"][lang], "dakshina_paise": r.dakshina_paise,
         "samagri_included": r.samagri_included, "samagri_paise": r.samagri_paise, "travel_paise": r.travel_paise}
        for r in db.scalars(select(PartnerRite).where(PartnerRite.partner_id == p.id, PartnerRite.active)
                            .order_by(PartnerRite.rite_key))
        if r.rite_key in catalogue
    ]  # fmt: skip
    areas = db.scalars(select(PartnerArea).where(PartnerArea.partner_id == p.id, PartnerArea.role.in_(roles))
                       .order_by(PartnerArea.state, PartnerArea.district, PartnerArea.taluka)).all()  # fmt: skip
    where = sorted({(x.state, x.district, x.taluka) for x in areas})
    base = (profile.latitude, profile.longitude) if profile and profile.latitude is not None else None
    if base is None and where:
        base = area_point(db, *where[0])
    scores = [r for r in p.roles if r.role in roles]
    count = sum(r.rating_count for r in scores)
    total = sum(r.rating_sum for r in scores)
    rates = rates_of(db, a.id) if a else {}
    inperson = a.inperson_paise if a and not a.is_ai else None
    prices = [o["dakshina_paise"] for o in offered] + ([inperson] if inperson else [])
    return {
        "id": p.id, "name": p.display_name, "photo_url": p.photo_url, "roles": roles, "languages": languages(p),
        "experience_years": p.experience_years,
        "traditions": [v for v in profile.traditions.split(",") if v] if profile else [],
        "skills": untag(a.skills) if a else [], "rites": offered,
        "areas": [{"state": s, "district": d, "taluka": t} for s, d, t in where],
        "rating": round(total / count, 1) if count else None, "rating_count": count,
        "badges": badges(db, p, a), "distance_km": _km(here, base) if here and base else None,
        "price_from_paise": min(prices) if prices else None, "astrologer_id": a.id if a else None, "rates": rates,
        "inperson_paise": inperson, "intro": intro_offer(db, a) if a else None, "ai": bool(a and a.is_ai),
    }  # fmt: skip


def known_area(db: Session, state: str, district: str) -> bool:
    """Whether the gazetteer has the state and district (each may be empty)."""
    if not (state or district):
        return True
    query = select(Place.id).where(Place.country == "IN", *([Place.state == state] if state else []),
                                   *([Place.district == district] if district else []))  # fmt: skip
    return db.scalar(query.limit(1)) is not None


def may_record(db: Session, request: Request, state: str = "", district: str = "") -> bool:
    """Counted only for real places, and only so often from one client; the search itself is never refused."""
    return known_area(db, state, district) and limiter.allow(f"mevent:{client_of(request)}", EVENTS_PER_HOUR)


def quiet_viewer(db: Session, request: Request, session_id: str | None) -> tuple[str, bool]:
    """(signed-in user's id or "", whether no puja may be suggested to them now)."""
    found = token_user(db, request.headers.get("authorization", ""))
    if found is None:
        return "", False
    return found[0].id, guard.remedies_suppressed(db, found[0].id, session_id)


def without_rites(item: dict) -> dict:
    return item | {"rites": [], "traditions": [], "roles": [r for r in item["roles"] if r != "purohit"],
                   "price_from_paise": item["inperson_paise"]}  # fmt: skip


def record(db: Session, kind: str, state: str = "", district: str = "", role: str = "", partner_id: str = "") -> None:
    """One more search or view today, without who. Commits."""
    key = {"day": now().date(), "kind": kind, "state": state, "district": district, "role": role,
           "partner_id": partner_id}  # fmt: skip
    for _ in range(2):  # a row made meanwhile is counted on the second try
        row = db.scalar(select(MarketplaceEvent).filter_by(**key).with_for_update())
        try:
            if row is None:
                db.add(MarketplaceEvent(**key, count=1))
            else:
                row.count += 1
            db.commit()
            return
        except IntegrityError:
            db.rollback()


SHARED = ("partner_signup", "purohit_booking", "area_marketplace")


@router.get("/rites", dependencies=[any_feature(*SHARED)])
def rites_list(db: DB, lang: str = Lang):
    return {"items": [rites.view(r, lang) for r in rites.catalogue(db) if r["active"]]}


@router.get("/marketplace", dependencies=[feature("area_marketplace")])
def search(
    request: Request, db: DB, state: str = Query("", max_length=100), district: str = Query("", max_length=100),
    taluka: str = Query("", max_length=100), role: Literal["astrologer", "purohit", "both"] | None = None,
    rite: str | None = Query(None, max_length=48), language: str | None = Query(None, pattern="^(mr|hi|en)$"),
    tradition: str | None = Query(None, max_length=24), min_price: int | None = Query(None, ge=0),
    max_price: int | None = Query(None, ge=0), min_rating: float | None = Query(None, ge=0, le=5),
    weekday: int | None = Query(None, ge=0, le=6), lat: float | None = Query(None, ge=-90, le=90),
    lon: float | None = Query(None, ge=-180, le=180), sort: Literal["rating", "distance", "price"] = "rating",
    cursor: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), lang: str = Lang,
    session_id: str | None = Query(None, max_length=32),
):  # fmt: skip
    """`lat`/`lon` are the device's, sent only with permission; else distance is from the district."""
    here = (lat, lon) if lat is not None and lon is not None else None
    if here is None and district:
        here = area_point(db, state, district, taluka)
    wanted = {"astrologer", "purohit"} if role in (None, "both") else {role}
    viewer, quiet = quiet_viewer(db, request, session_id)
    if quiet:  # a quiet period: no puja or purohit is suggested
        wanted -= {"purohit"}
    found = []
    for p in listed_partners(db):
        if viewer and blocked_between(db, viewer, p.user_id):
            continue
        roles = set(_approved_roles(p))
        if not (roles & wanted) or (role == "both" and (quiet or roles < wanted)):
            continue
        if language and f",{language}," not in p.languages:
            continue
        areas = db.scalars(select(PartnerArea).where(
            PartnerArea.partner_id == p.id, PartnerArea.role.in_(roles & wanted))).all()  # fmt: skip
        if district and not serves(areas, state, district, taluka):
            continue
        if state and not district and not any(a.state == state for a in areas):
            continue
        item = card(db, p, lang, here)
        if quiet:
            item = without_rites(item)
        if rite and rite not in {r["rite_key"] for r in item["rites"]}:
            continue
        if tradition and tradition not in item["traditions"]:
            continue
        price = item["price_from_paise"]
        if rite:
            price = next(r["dakshina_paise"] for r in item["rites"] if r["rite_key"] == rite)
        if min_price is not None and (price is None or price < min_price):
            continue
        if max_price is not None and (price is None or price > max_price):
            continue
        if min_rating is not None and (item["rating"] or 0) < min_rating:
            continue
        if weekday is not None and not _works_on(db, p.id, item["astrologer_id"], weekday):
            continue
        found.append((item, price))
    keys = {
        "rating": lambda r: (-(r[0]["rating"] or 0), _far(r[0]), r[1] or 0),
        "distance": lambda r: (_far(r[0]), -(r[0]["rating"] or 0), r[1] or 0),
        "price": lambda r: (r[1] is None, r[1] or 0, -(r[0]["rating"] or 0), _far(r[0])),
    }
    found.sort(key=lambda r: (*keys[sort](r), r[0]["id"]))
    page = [item for item, _ in found[cursor : cursor + limit]]
    # a quiet viewer's search hides purohits, so it says nothing about where they are missing
    if cursor == 0 and not quiet and may_record(db, request, state, district):
        kind_role = role or ""
        record(db, "search", state, district, kind_role)
        if not found:
            record(db, "empty", state, district, kind_role)
    return {"items": page, "next_cursor": cursor + limit if cursor + limit < len(found) else None}


def _far(item: dict) -> float:
    return item["distance_km"] if item["distance_km"] is not None else float("inf")


def _works_on(db: Session, partner_id: str, astrologer_id: str | None, weekday: int) -> bool:
    from backend.app.consult.models import AvailabilitySlot

    if db.scalar(select(PartnerHours.id).where(PartnerHours.partner_id == partner_id,
                                               PartnerHours.weekday == weekday).limit(1)):  # fmt: skip
        return True
    return bool(astrologer_id and db.scalar(select(AvailabilitySlot.weekday).where(
        AvailabilitySlot.astrologer_id == astrologer_id, AvailabilitySlot.weekday == weekday).limit(1)))  # fmt: skip


@router.get("/marketplace/{partner_id}", dependencies=[feature("area_marketplace")])
def profile(request: Request, partner_id: str, db: DB, lang: str = Lang,
            session_id: str | None = Query(None, max_length=32)):  # fmt: skip
    p = db.get(ServicePartner, partner_id)
    if p is None or not p.public_listing or p.kyc_status != "verified" or not _approved_roles(p):
        raise HTTPException(404, "not found")
    viewer, quiet = quiet_viewer(db, request, session_id)
    if viewer and blocked_between(db, viewer, p.user_id):
        raise HTTPException(404, "not found")
    item = card(db, p, lang)
    if quiet:
        item = without_rites(item)
    a_id = item["astrologer_id"]
    reviews = db.scalars(select(Review).where(Review.astrologer_id == a_id, Review.status == "published")
                         .order_by(Review.created_at.desc()).limit(20)).all() if a_id else []  # fmt: skip
    from backend.app.booking.models import BookingRating

    rated = db.scalars(select(BookingRating).where(
        BookingRating.partner_id == p.id, BookingRating.status == "published",
        BookingRating.role.in_(item["roles"]))
        .order_by(BookingRating.created_at.desc()).limit(20)).all()  # fmt: skip
    out = item | {
        "bio": decrypt(p.bio_enc) if p.bio_enc else {},
        "hours": [{"weekday": h.weekday, "start": h.start, "end": h.end} for h in db.scalars(
            select(PartnerHours).where(PartnerHours.partner_id == p.id)
            .order_by(PartnerHours.weekday, PartnerHours.start))],
        "temples": sorted(temple_names(db, p.id).values()) if "purohit" in item["roles"] else [],
        "reviews": [{"stars": r.stars, "text": decrypt(r.text_enc) if r.text_enc else "", "at": iso(r.created_at),
                     "role": getattr(r, "role", "astrologer")} for r in [*reviews, *rated]],
    }  # fmt: skip
    if may_record(db, request):
        record(db, "view", partner_id=p.id)
    return out


def views_since(db: Session, days: int) -> list[MarketplaceEvent]:
    return list(db.scalars(select(MarketplaceEvent)
                           .where(MarketplaceEvent.day > now().date() - timedelta(days=days))))  # fmt: skip
