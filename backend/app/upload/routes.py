"""Module upload: the person's own kundli as a photo or PDF, a reading of the positions typed from it, and a
comparison with the chart we compute. Nothing of an upload is sent anywhere or logged."""

import logging
from datetime import date, timedelta

from fastapi import APIRouter, Header, HTTPException, Query, Request, Response
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import func, select

from backend.app import heavy as load
from backend.app import notices, service
from backend.app.config import get_settings
from backend.app.db import User, now
from backend.app.deps import DB, Me, client_of, current_user, throttle, write_limit
from backend.app.flags import feature
from backend.app.pdf import pdf_filename
from backend.app.routes import engine_call
from backend.app.security import (
    check_download_key,
    decrypt,
    decrypt_bytes,
    encrypt,
    encrypt_bytes,
    limiter,
    make_download_key,
    new_id,
)
from backend.app.upload import files
from backend.app.upload.models import KundliUpload
from backend.app.upload.prefill import prefill
from backend.app.upload.report import render_reading_pdf
from backend.app.upload.schemas import CompareIn, Positions, ReadingIn, Theme
from backend.narrator import signs
from backend.narrator.validator import validate_signs
from engine import compute_chart

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/uploads", tags=["upload"], dependencies=[feature("kundli_upload")])
MAX_UPLOADS = 10  # rows per account: files and typed-in readings together
MAX_STORED = 30 * 1024 * 1024  # per account, as stored (encryption adds a third)
# guests are free to make, so what they may store from one network address in a day is limited too
GUEST_MB_A_DAY = 150


def _own(db, me: User, upload_id: str, lock: bool = False) -> KundliUpload:
    query = select(KundliUpload).where(KundliUpload.id == upload_id, KundliUpload.user_id == me.id)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    row = db.scalar(query)
    if row is None or (row.expires_at and row.expires_at < now()):
        raise HTTPException(404, "not found")
    return row


def _need_consents(db, me: User) -> None:
    if not (notices.holds(db, me.id, "age") and notices.holds(db, me.id, "storage")):
        raise HTTPException(422, "needConsent")


def _room(db, me: User, more: int) -> None:
    """The account's limits, held for two requests at once."""
    db.execute(select(User.id).where(User.id == me.id).with_for_update(key_share=True))
    count, size = db.execute(
        select(func.count(), func.coalesce(func.sum(func.length(KundliUpload.file)), 0))
        .where(KundliUpload.user_id == me.id)
    ).one()  # fmt: skip
    if count >= MAX_UPLOADS or size + more > MAX_STORED:
        raise HTTPException(409, "uploadLimit")


def _new_row(me: User) -> KundliUpload:
    expires = now() + timedelta(days=get_settings().guest_retention_days) if me.is_guest else None
    return KundliUpload(id=new_id(), user_id=me.id, pages=0, created_at=now(), expires_at=expires)


def _data(row: KundliUpload) -> dict:
    return decrypt(row.data_enc) if row.data_enc else {}


def _view(row: KundliUpload, full: bool = False) -> dict:
    data = _data(row)
    out = {
        "id": row.id, "type": row.file_type, "pages": row.pages, "name": data.get("name"),
        "has_reading": "sections" in data, "created": row.created_at.date().isoformat(),
    }  # fmt: skip
    if full and "sections" in data:
        out["reading"] = {k: data[k] for k in ("name", "lang", "positions", "sections", "chart")}
    return out


@router.post("", status_code=201, dependencies=[write_limit])
async def upload(request: Request, db: DB, me: Me):
    """The file itself is the body (main.py allows it the larger size). It is checked by its content."""
    kind = request.headers.get("content-type", "").split(";")[0].strip().lower()
    body = await request.body()
    if len(body) > files.MAX_FILE:
        raise HTTPException(413, "uploadBadFile")
    if kind not in files.EXTENSIONS or not files.looks_like(body, kind):
        raise HTTPException(415, "uploadBadFile")
    # off the event loop: the database may make us wait, and reading the text layer takes time
    return await run_in_threadpool(_take, request, db, me, body, kind)


def _take(request: Request, db, me: User, body: bytes, kind: str) -> dict:
    """Read the file in its own process and keep it, encrypted."""
    throttle(request, "upload", 30)
    _need_consents(db, me)
    megabytes = len(body) // (1024 * 1024) + 1
    if me.is_guest and not limiter.allow(f"upload-mb:{client_of(request)}", GUEST_MB_A_DAY, 86400, megabytes):
        raise HTTPException(429, "rateLimited")
    db.commit()  # the file is read in another process: no locks are held meanwhile
    try:
        with load.file_slot():
            found = files.inspect(body, kind)
    except files.BadFile as error:
        raise HTTPException(415, "uploadBadFile") from error
    _need_consents(db, me)  # it may have been withdrawn while the file was read
    stored = encrypt_bytes(body)
    _room(db, me, len(stored))
    row = _new_row(me)
    row.file, row.file_type, row.pages = stored, kind, found["pages"]
    db.add(row)
    db.commit()
    return _view(row) | {"prefill": prefill(found["texts"])}


@router.get("")
def list_uploads(db: DB, me: Me):
    rows = db.scalars(select(KundliUpload).where(KundliUpload.user_id == me.id)
                      .order_by(KundliUpload.created_at.desc()))  # fmt: skip
    return {"items": [_view(r) for r in rows if not (r.expires_at and r.expires_at < now())]}


@router.get("/{upload_id}")
def get_upload(upload_id: str, db: DB, me: Me):
    return _view(_own(db, me, upload_id), full=True)


@router.get("/{upload_id}/page/{number}")
def get_page(request: Request, upload_id: str, number: int, db: DB, me: Me):
    """A photo as it was sent; a page of a PDF as a picture, so that the app can show either."""
    row = _own(db, me, upload_id)
    if row.file_type is None or not 1 <= number <= row.pages:
        raise HTTPException(404, "not found")
    data, kind = decrypt_bytes(row.file), row.file_type
    if kind == "application/pdf":
        throttle(request, "upload-page", 120)
        db.commit()
        try:
            with load.file_slot():
                data, kind = files.page_png(data, number), "image/png"
        except files.BadFile as error:
            raise HTTPException(415, "uploadBadFile") from error
    return Response(data, media_type=kind,
                    headers={"Content-Disposition": "attachment", "Content-Security-Policy": "sandbox"})  # fmt: skip


@router.delete("/{upload_id}", status_code=204, dependencies=[write_limit])
def delete_upload(upload_id: str, db: DB, me: Me):
    db.delete(_own(db, me, upload_id, lock=True))
    db.commit()


def _positions(positions: Positions) -> tuple[int, dict[str, int]]:
    planets = positions.planets.model_dump()
    if code := signs.impossible(planets):
        raise HTTPException(422, code)
    return positions.lagna, planets


def _chart_of(lagna: int, planets: dict[str, int]) -> dict:
    """The chart as the app and the PDF draw it."""
    by_sign = [[] for _ in range(12)]
    for planet, sign in planets.items():
        exalted = signs.dignity_of(planet, sign) == "exalted"
        by_sign[sign].append({"id": planet, "retrograde": False, "combust": False, "exalted": exalted})
    return {"lagna_sign": lagna, "planets_by_sign": by_sign}


@router.post("/reading", status_code=201, dependencies=[write_limit])
def reading(request: Request, db: DB, me: Me, body: ReadingIn):
    """The explanation of the signs the person typed in, kept with the file when one is named."""
    if not (body.consent_age and body.consent_storage):
        raise HTTPException(422, "needConsent")
    name = body.name.strip()
    if not name:
        raise HTTPException(422, "badContent")
    lagna, planets = _positions(body.positions)
    throttle(request, "upload-reading", 60)
    for purpose in ("age", "storage"):
        notices.give(db, me, purpose, notices.NOTICES[purpose][-1])
    if body.upload_id:
        row = _own(db, me, body.upload_id, lock=True)
    else:
        _room(db, me, 0)
        row = _new_row(me)
        db.add(row)
    # checked before the name is put in: a name that is also a word of the text must not change what is checked
    analysis = signs.reading(lagna, planets, signs.NAME_SLOT, body.lang)
    if problems := validate_signs(analysis, body.lang, {lagna, *planets.values()}, signs.NAME_SLOT):
        log.error("a reading from signs failed validation: %s", list(problems))
        raise HTTPException(500, "somethingWrong")
    analysis = signs.named(analysis, name.split()[0])
    row.data_enc = encrypt({
        "name": name, "lang": body.lang, "positions": {"lagna": lagna, "planets": planets},
        "chart": _chart_of(lagna, planets), "sections": [s.model_dump() for s in analysis.sections],
        "on": date.today().isoformat(),
    })  # fmt: skip
    db.commit()
    return _view(row, full=True)


@router.post("/compare")
def compare(request: Request, db: DB, me: Me, body: CompareIn):
    """Where our chart differs from the one the person typed in. Nothing is stored."""
    lagna, planets = _positions(body.positions)
    with load.calculation(db):
        throttle(request, "preview", 300)
        chart = engine_call(lambda: compute_chart(service.birth_input(body.birth)))
    return signs.compare(chart, lagna, planets)


@router.get("/{upload_id}/pdf-key")
def pdf_key(upload_id: str, db: DB, me: Me):
    _own(db, me, upload_id)
    return {"key": make_download_key(upload_id)}


@router.get("/{upload_id}/pdf")
def get_pdf(
    request: Request, upload_id: str, db: DB, theme: Theme = "light", key: str = Query("", max_length=200),
    authorization: str = Header(""),
):  # fmt: skip
    throttle(request, "pdf", 120)
    if key:
        if not check_download_key(key, upload_id):
            raise HTTPException(401, "not signed in")
        row = db.get(KundliUpload, upload_id)
        if row is None or (row.expires_at and row.expires_at < now()):
            raise HTTPException(404, "not found")
    else:
        row = _own(db, current_user(db, authorization), upload_id)
    data = _data(row)
    if "sections" not in data:
        raise HTTPException(404, "not found")
    with load.pdf_slot(row.user_id, client_of(request)):
        pdf = render_reading_pdf(data, theme)
    filename = pdf_filename(data["name"], data["lang"])
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})  # fmt: skip
