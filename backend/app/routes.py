"""HTTP endpoints under /api/v1."""

import json
import logging
import smtplib
from datetime import UTC, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Header, HTTPException, Query, Request, Response
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend import i18n
from backend.app import accounts, gazetteer, notices, otp, past_periods, service
from backend.app import heavy as load
from backend.app import privacy as account_data
from backend.app.config import get_settings
from backend.app.db import Job, Kundli, PastPeriodAnswers, ReportCost, User, now
from backend.app.deps import DB, Me, Recent, client_of, current_user, issue_token, require, throttle, write_limit
from backend.app.flags import enabled, flags
from backend.app.free import panchang_of
from backend.app.mail import get_sender
from backend.app.money.gateway import NotConfigured, get_gateway, get_store
from backend.app.part1 import panchang_card
from backend.app.pdf import pdf_filename, render_pdf
from backend.app.schemas import (
    EmailVerify,
    IncomePlanRequest,
    KundliRequest,
    OtpRequest,
    PastAnswers,
    PreviewRequest,
    TopicChoice,
)
from backend.app.security import (
    check_download_key,
    decrypt,
    encrypt,
    keyed_hash,
    make_download_key,
    new_id,
)
from backend.app.signin import sign_in
from backend.app.trust import guard
from backend.narrator.schema import Lang
from engine import compute_chart
from engine.career import project
from engine.ephemeris import EphemerisRangeError
from engine.timezones import TimeZoneError, resolve_time, zone_for

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1")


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


def payments_ready() -> dict:
    """Which payment providers have their keys. The app offers no pay button for one that has not."""
    ready = {}
    for name, build in (("gateway", get_gateway), ("play", lambda: get_store("play"))):
        try:
            build()
            ready[name] = True
        except NotConfigured:
            ready[name] = False
    return ready


@router.get("/meta")
def meta(db: DB):
    s = get_settings()
    free = "*" if s.free_sections == "*" else s.free_sections.split(",")
    return {"max_questions": s.max_questions, "privacy_email": s.privacy_contact_email, "free_sections": free,
            "features": sorted(name for name, on in flags(db).items() if on), "payments": payments_ready()}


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
    unknown = chart.time_dependent  # no birth time: no noon lagna is given out
    return {
        "lagna_sign": None if unknown else chart.lagna.sign,
        "lagna_degree": None if unknown else round(chart.lagna.degree, 2),
        "near_border": not unknown and chart.lagna.near_border,
        "moon_sign": chart.moon_sign,
        "nakshatra": chart.planets["moon"].nakshatra,
        "pada": chart.planets["moon"].pada,
        "timezone": resolved.zone,
        "utc_offset_minutes": resolved.utc_offset_minutes,
        "time_standard": resolved.standard,
        "ambiguous": resolved.ambiguous,
        "options": [o.model_dump() for o in resolved.options],
        "time_unknown": chart.time_dependent,
        "time_sensitive": chart.time_sensitive,
    }


@router.post("/career/income-plan")
def income_plan(request: Request, body: IncomePlanRequest):
    throttle(request, "income-plan", 600)
    return project(**body.model_dump(exclude={"scenarios"}), scenarios=[s.model_dump() for s in body.scenarios])


@router.get("/panchang/today")
def panchang_today(
    request: Request, lat: float = Query(18.52, ge=-66.5, le=66.5), lon: float = Query(73.86, ge=-180, le=180),
    lang: Lang = "en",
):  # fmt: skip
    throttle(request, "panchang", 600)
    today = engine_call(lambda: now().replace(tzinfo=UTC).astimezone(ZoneInfo(zone_for(lat, lon))).date())
    return panchang_card(panchang_of(today, lat, lon, None), lang, today)


# -- accounts ----------------------------------------------------------------------------------------------


@router.post("/auth/guest")
def guest(request: Request, db: DB):
    throttle(request, "guest", 30)
    user = User(id=new_id())
    db.add(user)
    db.commit()
    return {"token": issue_token(db, user), "guest": True}


@router.post("/auth/otp/request", status_code=202)
def otp_request(request: Request, db: DB, body: OtpRequest):
    throttle(request, "otp", get_settings().otp_limit_per_hour)
    address = body.email.strip().lower()
    identity = keyed_hash("email:" + address)
    otp.send_allowed(identity, client_of(request))
    try:
        sender = get_sender()
    except RuntimeError as error:  # no SMTP relay configured outside development
        raise HTTPException(503, "somethingWrong") from error
    try:
        sender.send(address, otp.issue(db, identity))
    except (OSError, smtplib.SMTPException) as error:  # the relay is down or refuses us
        log.error("a sign-in code was not mailed: %s", type(error).__name__)
        raise HTTPException(503, "somethingWrong") from error
    return {"sent": True}


@router.post("/auth/otp/verify")
def otp_verify(request: Request, db: DB, body: EmailVerify, authorization: str = Header("")):
    throttle(request, "otp-verify", 30)
    address = body.email.strip().lower()
    digest = keyed_hash("email:" + address)
    otp.redeem(db, digest, body.code, client_of(request))
    return sign_in(db, authorization, "email_hash", digest, encrypted=encrypt(address), link=body.link, proven=True)


@router.delete("/me/data")
def delete_my_data(db: DB, me: Recent, response: Response):
    """Phase 1 route. A guest is deleted at once; a signed-in account goes through the cooling-off of /me/delete."""
    if not me.is_guest:
        response.status_code = 202
        return {"deleted": False, **accounts.schedule_deletion(db, me)}
    return {"deleted": True, "kundlis": account_data.delete_account(db, me)}


def _owned(db: Session, model, item_id: str, me: User):
    item = db.get(model, item_id)
    if item is None or item.user_id != me.id:
        raise HTTPException(404, "not found")
    return item


# -- kundli ------------------------------------------------------------------------------------------------


@router.post("/kundli", status_code=202)
def create_kundli(request: Request, db: DB, me: Me, body: KundliRequest):
    if not (body.consent_age and body.consent_storage):
        raise HTTPException(422, "needConsent")
    service.check_person(body)
    day = body.report_date
    born = body.birth.birth_date
    # past 120 years of age the Vimshottari cycle is over and there is nothing to read
    if day and not (
        REPORT_YEARS[0] <= day.year <= REPORT_YEARS[1]
        and born <= day <= max(now().date(), born + timedelta(days=round(120 * 365.25)))
    ):
        raise HTTPException(422, "reportDateRange")
    with load.calculation(db):
        throttle(request, "kundli", get_settings().generate_limit_per_hour)  # busy is not charged
        notices.record_kundli(db, me, body)  # committed together with the kundli
        guard.screen_questions(db, me.id, [q.text for q in body.questions])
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


def _visible(db: Session, document: dict) -> dict:
    """A report as it may be shown today: the Vastu block goes when the module has been switched off since."""
    partb = document["part1"].get("partb")  # reports stored before change order 10 have none
    if partb and not enabled(db, "vastu"):
        partb["blocks"] = [b for b in partb["blocks"] if b["id"] != "vastu"]
    return document


@router.get("/kundli/{kundli_id}")
def get_kundli(kundli_id: str, db: DB, me: Me):
    return _visible(db, account_data.document(_owned(db, Kundli, kundli_id, me)))


@router.post("/kundli/{kundli_id}/questions/{number}/topic", status_code=204, dependencies=[write_limit])
def choose_topic(kundli_id: str, number: int, db: DB, me: Me, body: TopicChoice):
    kundli = _owned(db, Kundli, kundli_id, me)
    sections = (decrypt(kundli.result_enc)["analysis"] or {}).get("sections") or []
    chosen = next((s for s in sections if s["id"] == f"question_{number}"), None)
    if not chosen or body.topic not in chosen.get("choices", []):
        raise HTTPException(404, "notFound")
    with load.calculation(db):
        engine_call(service.choose_topic, db, kundli, number, body.topic)


@router.get("/kundli/{kundli_id}/past-periods")
def get_past_periods(request: Request, kundli_id: str, db: DB, me: Me, lang: Lang | None = None):
    row = _owned(db, Kundli, kundli_id, me)
    with load.calculation(db):
        throttle(request, "past", 600)
        chart, periods = engine_call(past_periods.periods_of, row)
        return engine_call(past_periods.view, db, row, lang or row.lang, chart, periods)


@router.put("/kundli/{kundli_id}/past-periods", dependencies=[write_limit])
def answer_past_periods(kundli_id: str, db: DB, me: Me, body: PastAnswers, lang: Lang | None = None):
    row = _owned(db, Kundli, kundli_id, me)
    with load.calculation(db):
        chart, periods = engine_call(past_periods.periods_of, row)
        if set(body.answers) - {p["id"] for p in periods}:
            raise HTTPException(404, "notFound")
        past_periods.save(db, row, body.answers)
        return engine_call(past_periods.view, db, row, lang or row.lang, chart, periods)


@router.delete("/kundli/{kundli_id}", status_code=204)
def delete_kundli(kundli_id: str, db: DB, me: Me):
    row = _owned(db, Kundli, kundli_id, me)
    db.execute(delete(Job).where(Job.kundli_id == row.id))
    db.execute(delete(PastPeriodAnswers).where(PastPeriodAnswers.kundli_id == row.id))
    db.delete(row)
    db.commit()


@router.get("/kundli/{kundli_id}/pdf-key")
def pdf_key(kundli_id: str, db: DB, me: Me):
    """A short-lived key, so that the browser or phone can download the file without the sign-in header."""
    _owned(db, Kundli, kundli_id, me)
    return {"key": make_download_key(kundli_id)}


@router.get("/kundli/{kundli_id}/pdf")
def get_pdf(
    request: Request,
    kundli_id: str,
    db: DB,
    theme: str = Query("light", pattern="^(light|dark)$"),
    key: str = Query("", max_length=200),
    authorization: str = Header(""),
):
    throttle(request, "pdf", 120)
    if key:
        if not check_download_key(key, kundli_id):
            raise HTTPException(401, "not signed in")
        row = db.get(Kundli, kundli_id)
        if row is None:
            raise HTTPException(404, "not found")
    else:
        row = _owned(db, Kundli, kundli_id, current_user(db, authorization))
    document = _visible(db, account_data.document(row))
    with load.pdf_slot(row.user_id, client_of(request)):
        pdf = render_pdf(document, row.lang, theme)
    filename = pdf_filename(document["name"], row.lang)
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})  # fmt: skip


@router.get("/privacy")
def privacy(lang: Lang = "en"):
    email = get_settings().privacy_contact_email
    return {"title": i18n.t("privacyNotice", lang), "body": i18n.t("privacyBody", lang).replace("{email}", email)}


# -- admin -------------------------------------------------------------------------------------------------


@router.get("/admin/stats", dependencies=[require("admin", "stats.view")])
def stats(db: DB):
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
