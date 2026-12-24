"""Staff routes for the content editor, banners (permission content.edit) and coupons (money.config). Every change
is written to the audit log."""

import json
import re
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from backend.app.consult.common import iso
from backend.app.db import User, now
from backend.app.deps import DB, require
from backend.app.flags import feature
from backend.app.free import CONTENT
from backend.app.money import billing
from backend.app.money.models import Coupon
from backend.app.security import new_id
from backend.app.staff.admin import _at, _naive
from backend.app.staff.models import Banner, ContentVersion
from backend.app.staff.support import _content
from backend.app.store import content as check

router = APIRouter(prefix="/api/v1/admin", tags=["I"], dependencies=[feature("admin")])
Writer = Annotated[User, require("admin", "content.edit")]
Pricer = Annotated[User, require("admin", "money.config")]
Lang = Literal["mr", "hi", "en"]
# the pages of the app a banner may open; nothing outside the app
LINKS = ("/new", "/kundlis", "/panchang", "/festivals", "/horoscope", "/matching", "/muhurta", "/learn", "/reports",
         "/plans", "/wallet", "/consult", "/store", "/puja", "/live", "/help", "/referral")  # fmt: skip
MARKUP = re.compile(r"[<>\x00-\x08\x0b-\x1f\x7f\ud800-\udfff]|javascript:|data:text", re.I)
FIELDS = re.compile(r"\{[^{}]*\}")
PLACEHOLDERS = {"{company_name}", "{company_address}", "{gstin}", "{contact_email}", "{grievance_name}",
                "{grievance_email}", "{grievance_phone}", "{data_contact_email}", "{legal_effective_date}",
                "{jurisdiction}", "{delete_days}", "{guest_days}"}  # fmt: skip


def _plain(*texts: str) -> None:
    if any(MARKUP.search(text) for text in texts):
        raise HTTPException(422, "plainTextOnly")


def _date(value: datetime | None) -> datetime | None:
    try:
        value = _naive(value)
    except OverflowError as error:  # a time at the edge of the calendar, with an offset
        raise HTTPException(422, "badContent") from error
    if value and not 2000 <= value.year <= 2100:
        raise HTTPException(422, "badContent")
    return value


def _claims(*texts: str) -> None:
    if check.problems(*texts):
        raise HTTPException(422, "textRefused")


# -- content -------------------------------------------------------------------------------------------------


def _keys() -> list[str]:
    learn = sorted(p.stem for p in (CONTENT / "en").glob("*.md"))
    return ["help", *(f"learn:{s}" for s in learn), *(f"legal:{p}" for p in _content("legal", "en")["pages"])]


def _file(key: str, lang: str) -> dict:
    """What the page says while nothing is published over it."""
    if key == "help":
        return {"items": _content("help", lang)["items"]}
    kind, name = key.split(":", 1)
    if kind == "learn":
        return {"body": (CONTENT / lang / f"{name}.md").read_text(encoding="utf-8")}
    page = _content("legal", lang)["pages"][name]
    return {"title": page["title"], "sections": page["sections"]}


def _text(value, limit: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise HTTPException(422, "badContent")
    return value.strip()


def _clean(key: str, body: dict) -> dict:
    """The body in the page's own shape and nothing else; so an editor cannot remove a legal page's draft marking."""
    try:
        if key == "help":
            items = [{"q": _text(i["q"], 300), "a": _text(i["a"], 2000)} for i in body["items"]]
            clean, texts = {"items": items}, [t for i in items for t in i.values()]
        elif key.startswith("learn:"):
            clean = {"body": _text(body["body"], 20000)}
            texts = [clean["body"]]
            if not clean["body"].startswith("# "):
                raise HTTPException(422, "badContent")
        else:
            sections = [[_text(h, 200), _text(t, 5000)] for h, t in body["sections"]]
            clean = {"title": _text(body["title"], 200), "sections": sections}
            texts = [clean["title"], *(t for s in sections for t in s)]
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(422, "badContent") from error
    if not next(iter(clean.values())) or (key.startswith("legal:") and not clean["sections"]):
        raise HTTPException(422, "badContent")
    _plain(*texts)
    if key.startswith("legal:"):  # a disclaimer has to name what is not promised, so no claim check here
        if any(found not in PLACEHOLDERS for t in texts for found in FIELDS.findall(t)):
            raise HTTPException(422, "badContent")
    else:
        _claims(*texts)
    return clean


def _known(key: str) -> str:
    if key not in _keys():
        raise HTTPException(404, "not found")
    return key


def _rows(db, key: str, lang: str) -> list[ContentVersion]:
    query = select(ContentVersion).where(ContentVersion.key == key, ContentVersion.lang == lang)
    return list(db.scalars(query.order_by(ContentVersion.version.desc()).with_for_update()))


def _version(row: ContentVersion) -> dict:
    return {"version": row.version, "status": row.status, "revision": row.revision, "body": json.loads(row.body),
            "updated_at": iso(row.updated_at), "updated_by": row.updated_by,
            "published_at": _at(row.published_at), "published_by": row.published_by}  # fmt: skip


def _commit(db) -> None:
    try:
        db.commit()
    except IntegrityError as error:  # someone else wrote the same page at the same moment
        db.rollback()
        raise HTTPException(409, "changedMeanwhile") from error


@router.get("/content")
def content_list(db: DB, staff: Writer):
    rows = db.execute(select(ContentVersion.key, ContentVersion.lang).where(ContentVersion.version == 0))
    drafts = {(k, lang) for k, lang in rows}
    return {"items": [{"key": k, "drafts": ", ".join(x for x in ("mr", "hi", "en") if (k, x) in drafts)}
                      for k in _keys()]}  # fmt: skip


@router.get("/content/{key}/{lang}")
def content_page(key: str, lang: Lang, db: DB, staff: Writer):
    rows = _rows(db, _known(key), lang)
    draft = next((r for r in rows if r.version == 0), None)
    history = [_version(r) for r in rows if r.version]
    published = history[0] if history and history[0]["status"] == "published" else None
    return {"key": key, "lang": lang, "live": published["body"] if published else _file(key, lang),
            "draft": _version(draft) if draft else None, "history": history}  # fmt: skip


class DraftIn(BaseModel):
    body: dict
    revision: int = Field(0, ge=0)  # of the draft being replaced; 0 when there was none


@router.put("/content/{key}/{lang}")
def save_draft(key: str, lang: Lang, db: DB, staff: Writer, data: DraftIn):
    clean = json.dumps(_clean(_known(key), data.body), ensure_ascii=False)
    rows = _rows(db, key, lang)
    row = next((r for r in rows if r.version == 0), None)
    if (row.revision if row else 0) != data.revision:
        raise HTTPException(409, "changedMeanwhile")
    if row is None:
        row = ContentVersion(key=key, lang=lang, version=0, status="draft", revision=0)
        db.add(row)
    before = json.loads(row.body) if row.body else None
    # never used before for this page, so a screen opened before a publish cannot publish a later draft unseen
    row.revision = max((r.revision or 0 for r in rows), default=0) + 1
    row.body, row.updated_by, row.updated_at = clean, staff.id, now()
    billing.audit(db, staff.id, "content_draft", f"{key}/{lang}", before, json.loads(clean))
    _commit(db)
    return {"revision": row.revision}


class PublishIn(BaseModel):
    revision: int = Field(ge=1)


@router.post("/content/{key}/{lang}/publish")
def publish(key: str, lang: Lang, db: DB, staff: Writer, data: PublishIn):
    rows = _rows(db, _known(key), lang)
    draft = next((r for r in rows if r.version == 0), None)
    if draft is None or draft.revision != data.revision:
        raise HTTPException(409, "changedMeanwhile")
    _clean(key, json.loads(draft.body))  # the rules may have changed since it was saved
    draft.version, draft.status = max(r.version for r in rows) + 1, "published"
    draft.published_by, draft.published_at = staff.id, now()
    billing.audit(db, staff.id, "content_publish", f"{key}/{lang}", "", draft.version)
    _commit(db)
    return {"version": draft.version}


@router.post("/content/{key}/{lang}/withdraw")
def withdraw(key: str, lang: Lang, db: DB, staff: Writer):
    """Back to the file's own text; the history stays."""
    rows = _rows(db, _known(key), lang)
    if not rows or rows[0].status != "published":
        raise HTTPException(409, "nothingPublished")
    db.add(ContentVersion(key=key, lang=lang, version=rows[0].version + 1, status="withdrawn", body=rows[0].body,
                          updated_by=staff.id, published_by=staff.id, published_at=now()))  # fmt: skip
    billing.audit(db, staff.id, "content_withdraw", f"{key}/{lang}", rows[0].version, "")
    _commit(db)
    return {"ok": True}


# -- banners -------------------------------------------------------------------------------------------------


class BannerIn(BaseModel):
    lang: Lang
    title: str = Field(min_length=1, max_length=80)
    body: str = Field("", max_length=200)
    link: str = Field("", max_length=64)
    starts_at: datetime
    ends_at: datetime
    active: bool = True


def _banner_view(b: Banner) -> dict:
    return {"id": b.id, "lang": b.lang, "title": b.title, "body": b.body, "link": b.link,
            "starts_at": iso(b.starts_at), "ends_at": iso(b.ends_at), "active": b.active}  # fmt: skip


def _write_banner(db, staff: User, row: Banner, data: BannerIn, before) -> dict:
    title, body = data.title.strip(), data.body.strip()
    _plain(title, body)
    _claims(title, body)
    if data.link and data.link not in LINKS:
        raise HTTPException(422, "badLink")
    row.starts_at, row.ends_at = _date(data.starts_at), _date(data.ends_at)
    if not title or row.ends_at <= row.starts_at:
        raise HTTPException(422, "badContent")
    row.lang, row.title, row.body, row.link, row.active = data.lang, title, body, data.link, data.active
    db.add(row)
    db.flush()
    billing.audit(db, staff.id, "banner", row.id, before, _banner_view(row))
    db.commit()
    return _banner_view(row)


@router.get("/banners")
def banner_list(db: DB, staff: Writer):
    rows = db.scalars(select(Banner).order_by(Banner.created_at.desc(), Banner.id).limit(200))
    return {"items": [_banner_view(b) for b in rows], "links": LINKS}


@router.post("/banners", status_code=201)
def add_banner(db: DB, staff: Writer, data: BannerIn):
    return _write_banner(db, staff, Banner(id=new_id(), created_by=staff.id), data, None)


@router.put("/banners/{banner_id}")
def edit_banner(banner_id: str, db: DB, staff: Writer, data: BannerIn):
    row = db.get(Banner, banner_id, with_for_update=True)
    if row is None:
        raise HTTPException(404, "not found")
    return _write_banner(db, staff, row, data, _banner_view(row))


# -- coupons -------------------------------------------------------------------------------------------------


class CouponRules(BaseModel):
    """What may still change after a coupon is made. What it takes off may not."""

    starts_at: datetime | None = None
    ends_at: datetime | None = None
    total_uses: int | None = Field(None, ge=1, le=10_000_000)
    uses_per_user: int | None = Field(None, ge=1, le=1000)
    active: bool = True


class CouponIn(CouponRules):
    code: str = Field(pattern=r"^[A-Za-z0-9]{3,32}$")
    percent_off: int = Field(0, ge=0, le=100)
    paise_off: int = Field(0, ge=0, le=10_000_000)
    products: list[Literal["report", "subscription"]] = Field(min_length=1, max_length=2)
    gateway_offer_id: str = Field("", max_length=64, pattern=r"^[A-Za-z0-9_]*$")


def _coupon_view(db, c: Coupon) -> dict:
    return {"code": c.code, "percent_off": c.percent_off, "paise_off": c.paise_off, "products": c.products,
            "starts_at": _at(c.starts_at), "ends_at": _at(c.ends_at), "total_uses": c.total_uses,
            "uses_per_user": c.uses_per_user, "paid_uses": billing.coupon_uses(db, None, c.code, held=False),
            "gateway_offer_id": c.gateway_offer_id, "active": c.active}  # fmt: skip


def _rules(row: Coupon, data: CouponRules) -> None:
    row.starts_at, row.ends_at = _date(data.starts_at), _date(data.ends_at)
    if row.starts_at and row.ends_at and row.ends_at <= row.starts_at:
        raise HTTPException(422, "badContent")
    row.total_uses, row.uses_per_user, row.active = data.total_uses, data.uses_per_user, data.active


@router.get("/coupons")
def coupon_list(db: DB, staff: Pricer):
    rows = db.scalars(select(Coupon).order_by(Coupon.created_at.desc(), Coupon.code).limit(200))
    return {"items": [_coupon_view(db, c) for c in rows]}


@router.post("/coupons", status_code=201)
def add_coupon(db: DB, staff: Pricer, data: CouponIn):
    code = data.code.upper()
    if bool(data.percent_off) == bool(data.paise_off):
        raise HTTPException(422, "badAmount")
    if "subscription" in data.products and not data.gateway_offer_id:
        raise HTTPException(422, "offerNeeded")
    if db.scalar(select(func.count()).select_from(Coupon).where(Coupon.code == code)):
        raise HTTPException(409, "codeExists")
    row = Coupon(code=code, percent_off=data.percent_off, paise_off=data.paise_off,
                 products=",".join(sorted(set(data.products))), gateway_offer_id=data.gateway_offer_id,
                 created_by=staff.id)  # fmt: skip
    _rules(row, data)
    db.add(row)
    billing.audit(db, staff.id, "coupon_add", code, None, data.model_dump(mode="json"))
    _commit(db)
    return _coupon_view(db, row)


@router.put("/coupons/{code}")
def edit_coupon(code: str, db: DB, staff: Pricer, data: CouponRules):
    row = billing.coupon_rule(db, code.upper(), lock=True)
    if row is None:
        raise HTTPException(404, "not found")
    before = _coupon_view(db, row)
    _rules(row, data)
    db.flush()
    view = _coupon_view(db, row)
    billing.audit(db, staff.id, "coupon_edit", row.code, before, view)
    db.commit()
    return view
