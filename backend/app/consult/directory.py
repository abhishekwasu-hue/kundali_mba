"""Discovery: approved astrologers, filters, sort and favourites."""

from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from backend.app.consult.common import blocked_between, iso
from backend.app.consult.models import (
    OPEN_STATES,
    Astrologer,
    AstrologerRate,
    AvailabilitySlot,
    Block,
    ConsultSession,
    Favourite,
    Review,
)
from backend.app.consult.onboarding import rates_of, untag
from backend.app.deps import DB, Me
from backend.app.flags import any_feature, enabled
from backend.app.partners.config import partners_config
from backend.app.security import decrypt

router = APIRouter(prefix="/api/v1", tags=["E"], dependencies=[
    any_feature("consult_chat", "consult_voice", "consult_video", "appointments")])  # fmt: skip


def rating(a: Astrologer) -> float | None:
    return round(a.rating_sum / a.rating_count, 1) if a.rating_count else None


def presence_status(db, a: Astrologer) -> str:
    busy = db.scalar(select(ConsultSession.id).where(ConsultSession.astrologer_id == a.id,
                                                     ConsultSession.state.in_(OPEN_STATES)).limit(1))  # fmt: skip
    return "busy" if busy else "online" if a.online else "offline"


def intro_offer(db, a: Astrologer) -> dict | None:
    """The short first session this astrologer offers new customers, if any."""
    if not a.intro_opt_in or a.is_ai or not enabled(db, "area_marketplace"):
        return None
    intro = partners_config()["intro"]
    return {"price_paise": intro["price_paise"], "minutes": intro["minutes"]}


def card(db, a: Astrologer, favourite: bool) -> dict:
    return {
        "id": a.id, "name": a.display_name, "photo_url": a.photo_url, "languages": untag(a.languages),
        "skills": untag(a.skills), "experience_years": a.experience_years, "rates": rates_of(db, a.id),
        "rating": rating(a), "rating_count": a.rating_count, "status": presence_status(db, a),
        "verified": a.verified_at is not None, "favourite": favourite,
        "ai": a.is_ai, "intro": intro_offer(db, a), "inperson_paise": None if a.is_ai else a.inperson_paise,
        "partner_id": a.partner_id,
    }  # fmt: skip


def listed(db, me, astrologer_id: str) -> Astrologer:
    a = db.get(Astrologer, astrologer_id)
    if a is None or a.status != "approved" or blocked_between(db, me.id, a.user_id):
        raise HTTPException(404, "not found")
    return a


def _favourites(db, me) -> set[str]:
    return set(db.scalars(select(Favourite.astrologer_id).where(Favourite.user_id == me.id)))


@router.get("/astrologers")
def search(
    db: DB, me: Me, language: str | None = Query(None, pattern="^(mr|hi|en)$"),
    skill: str | None = Query(None, max_length=24, pattern=r"^[a-z_-]+$"), max_rate: int | None = Query(None, ge=1),
    min_rating: float | None = Query(None, ge=0, le=5), online: bool = False, favourites: bool = False,
    q: str | None = Query(None, max_length=40), intro: bool = False,
    sort: Literal["rating", "price_low", "price_high", "experience"] = "rating",
    cursor: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100),
):  # fmt: skip
    query = (select(Astrologer, AstrologerRate.paise_per_minute)
             .join(AstrologerRate, (AstrologerRate.astrologer_id == Astrologer.id) & (AstrologerRate.type == "chat"))
             .where(Astrologer.status == "approved"))  # fmt: skip
    if language:
        query = query.where(Astrologer.languages.contains(f",{language},"))
    if skill:
        query = query.where(Astrologer.skills.contains(f",{skill},", autoescape=True))
    if max_rate:
        query = query.where(AstrologerRate.paise_per_minute <= max_rate)
    if intro:
        query = query.where(Astrologer.intro_opt_in, Astrologer.is_ai.is_(False))
    if online:
        query = query.where(Astrologer.online)
    if q:
        query = query.where(Astrologer.display_name.icontains(q, autoescape=True))
    mine = _favourites(db, me)
    if favourites:
        query = query.where(Astrologer.id.in_(mine))
    hidden = set(db.scalars(select(Block.blocked_user_id).where(Block.user_id == me.id)))
    hidden |= set(db.scalars(select(Block.user_id).where(Block.blocked_user_id == me.id)))
    rows = [(a, price) for a, price in db.execute(query)
            if a.user_id not in hidden and (min_rating is None or (rating(a) or 0) >= min_rating)]  # fmt: skip
    keys = {"rating": lambda r: (-(rating(r[0]) or 0), -r[0].rating_count), "price_low": lambda r: (r[1],),
            "price_high": lambda r: (-r[1],), "experience": lambda r: (-r[0].experience_years,)}  # fmt: skip
    rows.sort(key=lambda r: (*keys[sort](r), r[0].id))
    page = rows[cursor : cursor + limit]
    return {"items": [card(db, a, a.id in mine) for a, _ in page],
            "next_cursor": cursor + limit if cursor + limit < len(rows) else None}  # fmt: skip


@router.get("/astrologers/{astrologer_id}")
def astrologer(astrologer_id: str, db: DB, me: Me):
    a = listed(db, me, astrologer_id)
    reviews = db.scalars(select(Review).where(Review.astrologer_id == a.id, Review.status == "published")
                         .order_by(Review.created_at.desc()).limit(20))  # fmt: skip
    slots = db.scalars(select(AvailabilitySlot).where(AvailabilitySlot.astrologer_id == a.id)
                       .order_by(AvailabilitySlot.weekday, AvailabilitySlot.start))  # fmt: skip
    return card(db, a, a.id in _favourites(db, me)) | {
        "bio": decrypt(a.bio_enc) if a.bio_enc else {},
        "availability": [{"weekday": s.weekday, "start": s.start, "end": s.end} for s in slots],
        "reviews": [{"stars": r.stars, "text": decrypt(r.text_enc) if r.text_enc else "",
                     "reply": decrypt(r.reply_enc) if r.reply_enc else None, "at": iso(r.created_at)}
                    for r in reviews],
    }  # fmt: skip


@router.get("/favourites")
def my_favourites(db: DB, me: Me):
    rows = db.scalars(select(Astrologer).where(Astrologer.id.in_(_favourites(db, me)),
                                               Astrologer.status == "approved"))  # fmt: skip
    return {"items": [card(db, a, True) for a in rows], "next_cursor": None}


@router.put("/favourites/{astrologer_id}", status_code=204)
def add_favourite(astrologer_id: str, db: DB, me: Me):
    a = listed(db, me, astrologer_id)
    if db.get(Favourite, (me.id, a.id)) is None:
        db.add(Favourite(user_id=me.id, astrologer_id=a.id))
        db.commit()


@router.delete("/favourites/{astrologer_id}", status_code=204)
def drop_favourite(astrologer_id: str, db: DB, me: Me):
    row = db.get(Favourite, (me.id, astrologer_id))
    if row:
        db.delete(row)
        db.commit()
