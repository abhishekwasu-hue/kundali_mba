"""Ancestors' tithi, family board, baby names (PROMPT 17 part B)."""

import secrets
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select

from backend import i18n
from backend.app.accounts import _need_storage
from backend.app.db import Profile, now
from backend.app.deps import DB, Me, write_limit
from backend.app.family import names as name_list
from backend.app.family import service
from backend.app.family.models import Ancestor, FamilyPreference, FamilyReminder, NameShortlist
from backend.app.flags import feature
from backend.app.free import heavy, owned
from backend.app.schemas import Lang
from backend.app.security import decrypt, encrypt, keyed_hash, new_id
from engine.partb.panchang import birth_panchang

router = APIRouter(prefix="/api/v1/family", tags=["P17"])
Gender = Literal["boy", "girl", "unisex"]


class City(BaseModel):
    model_config = ConfigDict(extra="forbid")
    place_name: str = Field("", max_length=120)
    latitude: float = Field(ge=-66.5, le=66.5)
    longitude: float = Field(ge=-180, le=180)
    utc_offset_minutes: int | None = Field(None, ge=-840, le=900)


class Death(BaseModel):
    model_config = ConfigDict(extra="forbid")
    date: date
    time: str | None = Field(None, pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    place: City


class TithiIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    paksha: Literal["shukla", "krishna"]
    tithi: int = Field(ge=1, le=15)
    month: Literal[
        "chaitra", "vaishakha", "jyeshtha", "ashadha", "shravana", "bhadrapada",
        "ashwina", "kartika", "margashirsha", "pausha", "magha", "phalguna",
    ]  # fmt: skip


class AncestorIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=80)
    relation: str = Field("", max_length=40)
    month_system: Literal["amanta", "purnimanta"] | None = None
    city: City
    death: Death | None = None
    tithi: TithiIn | None = None
    death_date: date | None = None
    remind: bool = True


class MemberIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    city: City | None = None
    vrats: list[str] = Field(default_factory=list, max_length=12)
    festivals: list[str] = Field(default_factory=list, max_length=40)
    tithi_birthday: bool = True
    remind: bool = False


class ShortlistIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile_id: str | None = Field(None, max_length=32)
    names: list[str] = Field(min_length=1, max_length=60)
    share: bool = False


def _data(body: AncestorIn) -> str:
    if body.death and body.tithi:
        raise HTTPException(422, "badContent")
    data = body.model_dump(mode="json", exclude_none=True)
    data["name"] = body.name.strip()
    data["month_system"] = body.month_system or service.config()["month_system"]
    died = body.death.date if body.death else body.death_date
    if not data["name"] or (died and not date(1800, 1, 1) <= died <= now().date() + timedelta(days=1)):
        raise HTTPException(422, "badContent")
    service.occurrences(data, service.local_today(data["city"], now()))  # a place the engine cannot use: refused
    return encrypt(data)


@router.get("/ancestors", dependencies=[feature("family_tithi")])
def ancestors(db: DB, me: Me, lang: Lang = "mr"):
    heavy(me.id)
    rows = db.scalars(select(Ancestor).where(Ancestor.user_id == me.id).order_by(Ancestor.created_at, Ancestor.id))
    return {"items": [service.ancestor_view(db, me.id, r, lang, now()) for r in rows]}


@router.post("/ancestors", status_code=201, dependencies=[feature("family_tithi"), write_limit])
def add_ancestor(body: AncestorIn, db: DB, me: Me, lang: Lang = "mr"):
    _need_storage(db, me)
    heavy(me.id)
    count = db.scalar(select(func.count()).select_from(Ancestor).where(Ancestor.user_id == me.id))
    if count >= service.config()["max_ancestors"]:
        raise HTTPException(409, "tooMany")
    row = Ancestor(id=new_id(), user_id=me.id, data_enc=_data(body))
    db.add(row)
    db.commit()
    return service.ancestor_view(db, me.id, row, lang, now())


def _forget_reminders(db: DB, user_id: str, subject: str) -> None:
    for row in db.scalars(select(FamilyReminder).where(FamilyReminder.user_id == user_id,
                                                       FamilyReminder.subject_id == subject)):  # fmt: skip
        db.delete(row)


@router.put("/ancestors/{ancestor_id}", dependencies=[feature("family_tithi"), write_limit])
def put_ancestor(ancestor_id: str, body: AncestorIn, db: DB, me: Me, lang: Lang = "mr"):
    _need_storage(db, me)
    heavy(me.id)
    row = owned(db, Ancestor, ancestor_id, me)
    row.data_enc = _data(body)
    db.commit()
    return service.ancestor_view(db, me.id, row, lang, now())


@router.delete("/ancestors/{ancestor_id}", status_code=204, dependencies=[feature("family_tithi"), write_limit])
def delete_ancestor(ancestor_id: str, db: DB, me: Me):
    db.delete(owned(db, Ancestor, ancestor_id, me))
    _forget_reminders(db, me.id, ancestor_id)
    db.commit()
    return Response(status_code=204)


@router.get("/board", dependencies=[feature("family_board")])
def board(db: DB, me: Me, lang: Lang = "mr"):
    _need_storage(db, me)
    heavy(me.id)
    items = [service.card(db, p, lang, now()) for p in service.profiles_of(db, me.id)]
    return {"items": items, "choices": service.choices(lang)}


@router.get("/calendar", dependencies=[feature("family_board")])
def calendar(db: DB, me: Me, year: int = Query(ge=2020, le=2045), month: int = Query(ge=1, le=12),
             lang: Lang = "mr"):  # fmt: skip
    _need_storage(db, me)
    heavy(me.id)
    return {"items": service.month_view(db, me.id, year, month, lang)}


@router.put("/members/{profile_id}", dependencies=[feature("family_board"), write_limit])
def member_settings(profile_id: str, body: MemberIn, db: DB, me: Me):
    _need_storage(db, me)
    profile = owned(db, Profile, profile_id, me)
    if not service.consented(db, profile):
        raise HTTPException(403, "consentNeeded")
    allowed = {k: {c["id"] for c in v} for k, v in service.choices("en").items()}
    if not (set(body.vrats) <= allowed["vrats"] and set(body.festivals) <= allowed["festivals"]):
        raise HTTPException(422, "badContent")
    row = db.get(FamilyPreference, profile_id)
    if row is None:
        row = FamilyPreference(profile_id=profile_id, user_id=me.id)
        db.add(row)
    row.data_enc, row.updated_at = encrypt(body.model_dump(mode="json")), now()
    db.commit()
    return service.settings_of(db, profile, decrypt(profile.data_enc)["birth"])


@router.get("/names", dependencies=[feature("baby_names")])
def names(db: DB, me: Me, lang: Lang = "mr", profile_id: str | None = Query(None, max_length=32),
          syllable: str | None = Query(None, max_length=4), gender: Gender | None = None,
          q: str = Query("", max_length=40)):  # fmt: skip
    birth = {"nakshatra": None, "nakshatra_name": None, "pada": None, "syllables": [], "notes": []}
    wanted = None
    if profile_id:
        data = decrypt(owned(db, Profile, profile_id, me).data_enc)
        heavy(me.id)
        birth = name_list.of_birth(birth_panchang(service.chart_of(data["birth"])), lang)
        wanted = birth["syllables"]
    if syllable:
        wanted = [syllable]
    items = name_list.search(lang, wanted, gender, q)
    if wanted and not items:
        birth["notes"] = [*birth["notes"], i18n.t("p17NamesNone", lang)]
    return {**birth, "items": items, "book": {"rite_key": service.booking_link(db, me.id, "naming")}}


def _shortlist(row: NameShortlist, lang: str) -> dict:
    data = decrypt(row.data_enc)
    live = bool(row.share_hash and row.share_expires_at and row.share_expires_at > now())
    return {"id": row.id, "profile_id": data.get("profile_id"), "names": name_list.by_id(data["names"], lang),
            "shared": live, "expires_at": row.share_expires_at.isoformat() + "Z" if live else None,
            "created_at": row.created_at.isoformat() + "Z"}  # fmt: skip


@router.get("/names/shortlists", dependencies=[feature("baby_names")])
def shortlists(db: DB, me: Me, lang: Lang = "mr"):
    rows = db.scalars(select(NameShortlist).where(NameShortlist.user_id == me.id)
                      .order_by(NameShortlist.created_at.desc()))  # fmt: skip
    return {"items": [_shortlist(r, lang) for r in rows]}


@router.post("/names/shortlists", status_code=201, dependencies=[feature("baby_names"), write_limit])
def save_shortlist(body: ShortlistIn, db: DB, me: Me, lang: Lang = "mr"):
    _need_storage(db, me)
    if body.profile_id:
        owned(db, Profile, body.profile_id, me)
    ids = list(dict.fromkeys(body.names))
    if len(name_list.by_id(ids, "en")) != len(ids) or len(ids) > service.config()["max_shortlist_names"]:
        raise HTTPException(422, "badContent")
    count = db.scalar(select(func.count()).select_from(NameShortlist).where(NameShortlist.user_id == me.id))
    if count >= 20:
        raise HTTPException(409, "tooMany")
    row = NameShortlist(id=new_id(), user_id=me.id,
                        data_enc=encrypt({"profile_id": body.profile_id, "names": ids}), created_at=now())  # fmt: skip
    token = None
    if body.share:
        token = secrets.token_urlsafe(24)
        row.share_hash = keyed_hash("names:" + token)
        row.share_expires_at = now() + timedelta(days=service.config()["share_days"])
    db.add(row)
    db.commit()
    return {**_shortlist(row, lang), "share_token": token}


@router.delete("/names/shortlists/{shortlist_id}", status_code=204,
               dependencies=[feature("baby_names"), write_limit])  # fmt: skip
def delete_shortlist(shortlist_id: str, db: DB, me: Me):
    db.delete(owned(db, NameShortlist, shortlist_id, me))
    db.commit()
    return Response(status_code=204)


@router.get("/names/shared/{token}", dependencies=[feature("baby_names")])
def shared_shortlist(token: str, db: DB, lang: Lang = "mr"):
    """The names only: nothing about the child or the family."""
    row = db.scalar(select(NameShortlist).where(NameShortlist.share_hash == keyed_hash("names:" + token[:64]),
                                                NameShortlist.share_expires_at > now()))  # fmt: skip
    if row is None:
        raise HTTPException(404, "not found")
    return {"items": name_list.by_id(decrypt(row.data_enc)["names"], lang)}


