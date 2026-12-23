"""HTTP endpoints under /api/v1."""

import json
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend import i18n
from backend.app import gazetteer, service
from backend.app.config import get_settings
from backend.app.db import Job, Kundli, OtpCode, Profile, ReportCost, User, now, session
from backend.app.mail import get_sender
from backend.app.part1 import panchang_card
from backend.app.pdf import pdf_filename, render_pdf
from backend.app.schemas import KundliRequest, OtpRequest, OtpVerify, PreviewRequest, ProfileData, TopicChoice
from backend.app.security import (
    check_download_key,
    decrypt,
    encrypt,
    keyed_hash,
    limiter,
    make_download_key,
    make_token,
    new_id,
    new_otp,
    read_token,
)
from backend.narrator.schema import Lang
from engine import BirthInput, compute_chart
from engine.ephemeris import EphemerisRangeError
from engine.models import EngineSettings
from engine.panchang import panchang
from engine.timezones import TimeZoneError, jd_to_datetime, resolve_time

router = APIRouter(prefix="/api/v1")
OTP_MINUTES, OTP_ATTEMPTS = 10, 5


def database():
    with session() as db:
        yield db


DB = Annotated[Session, Depends(database)]


def current_user(db: DB, authorization: str = Header("")) -> User:
    user_id = read_token(authorization.removeprefix("Bearer ").strip())
    user = db.get(User, user_id) if user_id else None
    if user is None:
        raise HTTPException(401, "not signed in")
    return user


Me = Annotated[User, Depends(current_user)]


def throttle(request: Request, name: str, limit: int) -> None:
    client = request.client.host if request.client else "unknown"
    if not limiter.allow(f"{name}:{client}", limit):
        raise HTTPException(429, "rateLimited")


def engine_call(function, *args):
    """Turn engine input errors into translated-message codes."""
    try:
        return function(*args)
    except EphemerisRangeError as error:
        raise HTTPException(422, error.code) from error
    except TimeZoneError as error:
        raise HTTPException(422, "badTime") from error


# transits are looked at 12 months back and 10 years ahead, inside the ephemeris range
REPORT_YEARS = (1900, 2100)


# -- public ------------------------------------------------------------------------------------------------


@router.get("/meta")
def meta():
    s = get_settings()
    free = "*" if s.free_sections == "*" else s.free_sections.split(",")
    return {"max_questions": s.max_questions, "privacy_email": s.privacy_contact_email, "free_sections": free}


@router.post("/places/search")
def places(request: Request, db: DB, q: str = Query(min_length=2, max_length=60), lang: Lang = "en"):
    throttle(request, "places", 3000)
    return {"results": gazetteer.search(db, q, lang)}


@router.post("/charts/preview")
def preview(request: Request, body: PreviewRequest):
    throttle(request, "preview", 300)

    def run():
        birth = service.birth_input(body.birth)
        chart = compute_chart(birth)
        return chart, resolve_time(birth)

    chart, resolved = engine_call(run)
    return {
        "lagna_sign": chart.lagna.sign,
        "lagna_degree": round(chart.lagna.degree, 2),
        "near_border": chart.lagna.near_border,
        "moon_sign": chart.moon_sign,
        "nakshatra": chart.planets["moon"].nakshatra,
        "pada": chart.planets["moon"].pada,
        "timezone": resolved.zone,
        "utc_offset_minutes": resolved.utc_offset_minutes,
        "time_standard": resolved.standard,
        "ambiguous": resolved.ambiguous,
        "options": [o.model_dump() for o in resolved.options],
        "time_unknown": chart.time_dependent,
    }


@router.get("/panchang/today")
def panchang_today(
    lat: float = Query(18.52, ge=-66.5, le=66.5), lon: float = Query(73.86, ge=-180, le=180), lang: Lang = "en"
):
    utc = now()
    local = resolve_time(BirthInput(birth_date=utc.date(), birth_time=utc.time(), latitude=lat, longitude=lon))
    offset = local.utc_offset_minutes
    today = (utc + timedelta(minutes=offset)).date()
    jd = (utc - datetime(2000, 1, 1, 12)).total_seconds() / 86400 + 2451545.0
    assert jd_to_datetime(jd)  # noqa: S101 - same epoch as the engine
    return panchang_card(panchang(jd, lat, lon, offset, EngineSettings()), lang, today)


# -- accounts ----------------------------------------------------------------------------------------------


@router.post("/auth/guest")
def guest(request: Request, db: DB):
    throttle(request, "guest", 30)
    user = User(id=new_id())
    db.add(user)
    db.commit()
    return {"token": make_token(user.id), "guest": True}


@router.post("/auth/otp/request", status_code=202)
def otp_request(request: Request, db: DB, body: OtpRequest):
    throttle(request, "otp", get_settings().otp_limit_per_hour)
    address = body.email.strip().lower()
    if not limiter.allow(f"otp-address:{keyed_hash(address)}", get_settings().otp_limit_per_hour):
        raise HTTPException(429, "rateLimited")
    try:
        sender = get_sender()
    except RuntimeError as error:  # no SMTP relay configured outside development
        raise HTTPException(503, "somethingWrong") from error
    code, digest = new_otp(), keyed_hash("email:" + address)
    db.merge(OtpCode(email_hash=digest, code_hash=keyed_hash("otp:" + code),
                     expires_at=now() + timedelta(minutes=OTP_MINUTES), attempts=0))  # fmt: skip
    db.commit()
    sender.send(address, code)
    return {"sent": True}


@router.post("/auth/otp/verify")
def otp_verify(request: Request, db: DB, body: OtpVerify, authorization: str = Header("")):
    throttle(request, "otp-verify", 30)
    address = body.email.strip().lower()
    digest = keyed_hash("email:" + address)
    row = db.get(OtpCode, digest)
    if row is None or row.expires_at < now() or row.attempts >= OTP_ATTEMPTS:
        raise HTTPException(400, "badCode")
    if row.code_hash != keyed_hash("otp:" + body.code):
        row.attempts += 1
        db.commit()
        raise HTTPException(400, "badCode")
    db.delete(row)
    user = db.scalars(select(User).where(User.email_hash == digest)).first()
    guest_id = read_token(authorization.removeprefix("Bearer ").strip())
    guest_user = db.get(User, guest_id) if guest_id else None
    if user is None:
        user = guest_user if guest_user and guest_user.is_guest else User(id=new_id())
        user.email_hash, user.email_enc = digest, encrypt(address)
        db.add(user)
        db.flush()
    elif guest_user and guest_user.is_guest:
        for model in (Kundli, Profile):
            for item in db.scalars(select(model).where(model.user_id == guest_user.id)):
                item.user_id = user.id
        db.flush()
        db.delete(guest_user)
    for item in db.scalars(select(Kundli).where(Kundli.user_id == user.id)):
        item.expires_at = None
    db.commit()
    return {"token": make_token(user.id), "guest": False}


@router.delete("/me/data")
def delete_my_data(db: DB, me: Me):
    ids = db.scalars(select(Kundli.id).where(Kundli.user_id == me.id)).all()
    if ids:
        db.execute(delete(Job).where(Job.kundli_id.in_(ids)))
        for row in db.scalars(select(ReportCost).where(ReportCost.kundli_id.in_(ids))):
            row.kundli_id = None
    db.execute(delete(Kundli).where(Kundli.user_id == me.id))
    db.execute(delete(Profile).where(Profile.user_id == me.id))
    if me.email_hash:
        db.execute(delete(OtpCode).where(OtpCode.email_hash == me.email_hash))
    db.execute(delete(User).where(User.id == me.id))
    db.commit()
    return {"deleted": True, "kundlis": len(ids)}


# -- profiles ----------------------------------------------------------------------------------------------


def _owned(db: Session, model, item_id: str, me: User):
    item = db.get(model, item_id)
    if item is None or item.user_id != me.id:
        raise HTTPException(404, "not found")
    return item


@router.get("/profiles")
def list_profiles(db: DB, me: Me):
    rows = db.scalars(select(Profile).where(Profile.user_id == me.id).order_by(Profile.created_at))
    return {"profiles": [{"id": r.id, **decrypt(r.data_enc)} for r in rows]}


@router.post("/profiles", status_code=201)
def create_profile(db: DB, me: Me, body: ProfileData):
    if db.scalar(select(func.count()).select_from(Profile).where(Profile.user_id == me.id)) >= 20:
        raise HTTPException(409, "too many profiles")
    row = Profile(id=new_id(), user_id=me.id, data_enc=encrypt(body.model_dump(mode="json")))
    db.add(row)
    db.commit()
    return {"id": row.id}


@router.put("/profiles/{profile_id}")
def update_profile(profile_id: str, db: DB, me: Me, body: ProfileData):
    _owned(db, Profile, profile_id, me).data_enc = encrypt(body.model_dump(mode="json"))
    db.commit()
    return {"id": profile_id}


@router.delete("/profiles/{profile_id}", status_code=204)
def delete_profile(profile_id: str, db: DB, me: Me):
    db.delete(_owned(db, Profile, profile_id, me))
    db.commit()


# -- kundli ------------------------------------------------------------------------------------------------


@router.post("/kundli", status_code=202)
def create_kundli(request: Request, db: DB, me: Me, body: KundliRequest):
    if not (body.consent_age and body.consent_storage):
        raise HTTPException(422, "needConsent")
    if len(body.questions) > get_settings().max_questions:
        raise HTTPException(422, "tooManyQuestions")
    day = body.report_date
    born = body.birth.birth_date
    # past 120 years of age the Vimshottari cycle is over and there is nothing to read
    if day and not (
        REPORT_YEARS[0] <= day.year <= REPORT_YEARS[1]
        and born <= day <= max(now().date(), born + timedelta(days=round(120 * 365.25)))
    ):
        raise HTTPException(422, "reportDateRange")
    throttle(request, "kundli", get_settings().generate_limit_per_hour)
    kundli = engine_call(service.create_kundli, db, me, body)
    return {"id": kundli.id, "status": kundli.status}


@router.get("/kundli")
def list_kundlis(db: DB, me: Me):
    rows = db.scalars(select(Kundli).where(Kundli.user_id == me.id).order_by(Kundli.created_at.desc()))
    return {
        "kundlis": [
            {"id": r.id, "status": r.status, "lang": r.lang, "name": decrypt(r.input_enc)["name"],
             "created": r.created_at.date().isoformat()}
            for r in rows
        ]  # fmt: skip
    }


def _document(row: Kundli) -> dict:
    data, result = decrypt(row.input_enc), decrypt(row.result_enc)
    birth = data["birth"]
    return {
        "id": row.id, "status": row.status, "lang": row.lang, "name": data["name"],
        "birth": {k: birth[k] for k in ("birth_date", "birth_time", "time_accuracy", "place_name")},
        "part1": result["part1"],
        "sections": (result["analysis"] or {}).get("sections"),
    }  # fmt: skip


@router.get("/kundli/{kundli_id}")
def get_kundli(kundli_id: str, db: DB, me: Me):
    return _document(_owned(db, Kundli, kundli_id, me))


@router.post("/kundli/{kundli_id}/questions/{number}/topic", status_code=204)
def choose_topic(kundli_id: str, number: int, db: DB, me: Me, body: TopicChoice):
    kundli = _owned(db, Kundli, kundli_id, me)
    sections = (decrypt(kundli.result_enc)["analysis"] or {}).get("sections") or []
    chosen = next((s for s in sections if s["id"] == f"question_{number}"), None)
    if not chosen or body.topic not in chosen.get("choices", []):
        raise HTTPException(404, "notFound")
    engine_call(service.choose_topic, db, kundli, number, body.topic)


@router.delete("/kundli/{kundli_id}", status_code=204)
def delete_kundli(kundli_id: str, db: DB, me: Me):
    row = _owned(db, Kundli, kundli_id, me)
    db.execute(delete(Job).where(Job.kundli_id == row.id))
    db.delete(row)
    db.commit()


@router.get("/kundli/{kundli_id}/pdf-key")
def pdf_key(kundli_id: str, db: DB, me: Me):
    """A short-lived key, so that the browser or phone can download the file without the sign-in header."""
    _owned(db, Kundli, kundli_id, me)
    return {"key": make_download_key(kundli_id)}


@router.get("/kundli/{kundli_id}/pdf")
def get_pdf(
    kundli_id: str,
    db: DB,
    theme: str = Query("light", pattern="^(light|dark)$"),
    key: str = Query("", max_length=200),
    authorization: str = Header(""),
):
    if key:
        if not check_download_key(key, kundli_id):
            raise HTTPException(401, "not signed in")
        row = db.get(Kundli, kundli_id)
        if row is None:
            raise HTTPException(404, "not found")
    else:
        row = _owned(db, Kundli, kundli_id, current_user(db, authorization))
    document = _document(row)
    pdf = render_pdf(document, row.lang, theme)
    filename = pdf_filename(document["name"], row.lang)
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})  # fmt: skip


@router.get("/privacy")
def privacy(lang: Lang = "en"):
    email = get_settings().privacy_contact_email
    return {"title": i18n.t("privacyNotice", lang), "body": i18n.t("privacyBody", lang).replace("{email}", email)}


# -- admin -------------------------------------------------------------------------------------------------


@router.get("/admin/stats")
def stats(db: DB, me: Me):
    admins = {keyed_hash("email:" + a.strip().lower()) for a in get_settings().admin_emails.split(",") if a.strip()}
    if me.email_hash not in admins:
        raise HTTPException(403, "admin only")
    by_status = dict(db.execute(select(Kundli.status, func.count()).group_by(Kundli.status)).all())
    durations = [
        (ready - created).total_seconds()
        for created, ready in db.execute(select(Kundli.created_at, Kundli.ready_at).where(Kundli.ready_at.is_not(None)))
    ]
    costs = db.execute(
        select(ReportCost.model, func.sum(ReportCost.input_tokens), func.sum(ReportCost.output_tokens),
               func.sum(ReportCost.cached_tokens), func.sum(ReportCost.cost_inr)).group_by(ReportCost.model)
    ).all()  # fmt: skip
    return json.loads(json.dumps({
        "reports": by_status,
        "average_generation_seconds": round(sum(durations) / len(durations), 1) if durations else None,
        "llm": [{"model": m, "input_tokens": i, "output_tokens": o, "cached_tokens": c, "cost_inr": round(x, 2)}
                for m, i, o, c, x in costs],
        "total_cost_inr": round(sum(row[4] for row in costs), 2),
    }))  # fmt: skip
