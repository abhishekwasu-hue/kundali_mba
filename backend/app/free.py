"""Module B, free astrology without a profile: horoscope, panchang, festivals, matching, muhurta and learn."""

import json
import re
from collections.abc import Callable
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend.app import cms, free_narrator, notices, pdf
from backend.app import heavy as load
from backend.app.config import get_settings
from backend.app.db import HoroscopeCache, Matching, MuhurtaSearch, Profile, SentenceSeen, now
from backend.app.deps import DB, Me, client_of, current_user, throttle, token_user, write_limit
from backend.app.flags import enabled, feature
from backend.app.schemas import BirthData
from backend.app.security import check_download_key, decrypt, encrypt, keyed_hash, limiter, make_download_key, new_id
from backend.app.service import birth_input
from backend.audience import reader_of_profile
from backend.i18n import t
from backend.narrator.schema import Lang
from engine import compute_chart
from engine.daily import day_panchang
from engine.ephemeris import EphemerisRangeError
from engine.festivals import festival_calendar
from engine.manglik import ManglikMatch, manglik, manglik_match
from engine.matching import Ashtakoota, match_charts
from engine.models import EngineSettings
from engine.muhurta import Kind, MoonPosition, MuhurtaResult, find_muhurta
from engine.positions import body_positions, point
from engine.timezones import TimeZoneError, zone_for

router = APIRouter(prefix="/api/v1", tags=["B"])
CONTENT = Path(__file__).resolve().parents[2] / "content" / "learn"
MAX_SAVED = 50  # matchings and muhurta searches kept per account; the oldest go first
HOROSCOPE_DAYS = 400  # how far from today a horoscope may be asked for
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")

Period = Literal["day", "week", "month", "year"]


def engine_call(function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except EphemerisRangeError as error:
        raise HTTPException(422, error.code) from error
    except TimeZoneError as error:
        raise HTTPException(422, "badTime") from error


def public_data(value):
    """Engine results as JSON data, without the `basis` notes, which are not for users."""
    if isinstance(value, BaseModel):
        value = value.model_dump(mode="json")
    if isinstance(value, dict):
        return {k: public_data(v) for k, v in value.items() if k not in ("basis", "month_basis")}
    if isinstance(value, list):
        return [public_data(v) for v in value]
    return value


def heavy(key: str) -> None:
    if not limiter.allow(f"compute:{key}", get_settings().compute_limit_per_hour):
        raise HTTPException(429, "rateLimited")


def owned(db: DB, model, item_id: str, me):
    row = db.get(model, item_id)
    if row is None or row.user_id != me.id:
        raise HTTPException(404, "not found")
    return row


def chart_of(birth: dict):
    return engine_call(lambda: compute_chart(birth_input(BirthData(**birth))))


Latitude = Query(18.52, ge=-66.5, le=66.5)
Longitude = Query(73.86, ge=-180, le=180)
Zone = Query(None, max_length=64)
Day = Query(None, alias="date")


# -- horoscope ---------------------------------------------------------------------------------------------


def period_start(period: str, day: date) -> date:
    if period == "week":
        return day - timedelta(days=day.weekday())
    if period == "month":
        return day.replace(day=1)
    if period == "year":
        return day.replace(month=1, day=1)
    return day


def period_end(period: str, start: date) -> date:
    if period == "week":
        return start + timedelta(days=6)
    if period == "month":
        return (start + timedelta(days=31)).replace(day=1) - timedelta(days=1)
    if period == "year":
        return start.replace(month=12, day=31)
    return start


def today_ist() -> date:
    return (now() + timedelta(minutes=330)).date()


@lru_cache(maxsize=512)
def _sky(day: date) -> list[tuple[str, float, bool]]:
    """Longitudes at noon IST of a day."""
    jd = day.toordinal() + 1721424.5 + 6.5 / 24
    positions = body_positions(jd, EngineSettings())
    return [(name, p.longitude, p.speed < 0) for name, p in positions.items()]


def horoscope_facts(period: str, start: date, moon_sign: int, chart=None) -> dict:
    """The transits are those of the middle of the period (the day itself for `day`)."""
    reference = start + (period_end(period, start) - start) // 2
    lagna = None if chart is None or chart.time_dependent else chart.lagna.sign
    transits = []
    for name, longitude, retrograde in engine_call(_sky, reference):
        sign = point(longitude)["sign"]
        transits.append({
            "id": name, "sign": sign, "degree": round(longitude % 30, 2), "retrograde": retrograde,
            "house_from_moon": (sign - moon_sign) % 12 + 1, "bav_bindus": None,
            "house_from_lagna": (sign - (moon_sign if lagna is None else lagna)) % 12 + 1,
        })  # fmt: skip
    bindus = {} if chart is None or chart.time_dependent else {
        t["id"]: chart.bav[t["id"]][t["sign"]] for t in transits if t["id"] in chart.bav
    }
    running = [] if chart is None or chart.time_dependent else [d.lord for d in chart.running_dasha(reference)]
    return {
        "period": period, "date": start, "moon_sign": moon_sign, "lagna": lagna, "transits": transits,
        "bav": bindus, "dasha": running[0] if running else None, "pratyantar": running[2] if len(running) > 2 else None,
    }  # fmt: skip


@router.get("/horoscope", dependencies=[feature("horoscope")])
def horoscope(
    request: Request,
    db: DB,
    profile: str | None = Query(None, max_length=32),
    moon_sign: int | None = Query(None, ge=0, le=11),
    period: Period = "day",
    day: date | None = Day,
    lang: Lang = "en",
    authorization: str = Header(""),
):
    throttle(request, "horoscope", 600)
    day = day or today_ist()
    if abs((day - today_ist()).days) > HOROSCOPE_DAYS:
        raise HTTPException(422, "dateRange")
    start = period_start(period, day)
    me = row = birth = reader = None
    if profile:
        found = token_user(db, authorization)
        if found is None:
            raise HTTPException(401, "not signed in")
        me = found[0]
        row = owned(db, Profile, profile, me)
        data = decrypt(row.data_enc)
        birth, reader = data["birth"], reader_of_profile(data, day)
    elif moon_sign is None:
        raise HTTPException(422, "profileNeeded")
    identity = f"{row.id}|{json.dumps(birth, sort_keys=True)}|{reader}" if row else f"moon{moon_sign}"
    key = keyed_hash(f"horoscope|{identity}|{period}|{start}|{lang}")
    cached = db.get(HoroscopeCache, key)
    if cached and cached.expires_at > now():
        return decrypt(cached.data_enc)
    if me:
        heavy(me.id)

    chart = chart_of(birth) if birth else None
    sign = chart.moon_sign if chart else moon_sign
    seen: set[str] = set()
    if row:
        span = timedelta(days=get_settings().horoscope_no_repeat_days)  # both ways: dates come in any order
        query = select(SentenceSeen.sentence_hash).where(
            SentenceSeen.profile_id == row.id, SentenceSeen.seen_on > start - span, SentenceSeen.seen_on < start + span
        )
        seen = set(db.scalars(query))
    document, used = free_narrator.compose_horoscope(horoscope_facts(period, start, sign, chart), lang, seen,
                                                      reader)  # fmt: skip
    reply = {"period": period, "date": start.isoformat(), "end": period_end(period, start).isoformat(),
             "moon_sign": sign, "text": document}  # fmt: skip
    if me and not notices.active(db, me, "storage"):
        return reply  # nothing new is kept after the consent is withdrawn
    if cached:
        db.delete(cached)
        db.flush()
    db.add(HoroscopeCache(key=key, user_id=me.id if me else None, profile_id=row.id if row else None,
                          data_enc=encrypt(reply), expires_at=now() + timedelta(days=35)))  # fmt: skip
    if row:
        for digest in set(used):
            db.merge(SentenceSeen(profile_id=row.id, user_id=me.id, sentence_hash=digest, seen_on=start))
    try:
        db.commit()
    except IntegrityError:  # the same horoscope was asked for twice at once
        db.rollback()
    return reply


# -- panchang ----------------------------------------------------------------------------------------------


def _offset(tz: str | None, day: date) -> float | None:
    if not tz:
        return None
    try:
        zone = ZoneInfo(tz)
    except (ZoneInfoNotFoundError, ValueError, OSError) as error:
        raise HTTPException(422, "badTime") from error
    return datetime.combine(day, time(12), zone).utcoffset().total_seconds() / 60


@lru_cache(maxsize=2048)
def _day(day: date, lat: float, lon: float, offset: float | None) -> dict:
    return public_data(day_panchang(day, lat, lon, offset))


def panchang_of(day: date, lat: float, lon: float, tz: str | None) -> dict:
    # about 1 km: near enough for sunrise, and it lets people of one town share the cache
    try:
        return engine_call(_day, day, round(lat, 2), round(lon, 2), _offset(tz, day))
    except ValueError as error:
        raise HTTPException(422, "noSunrise") from error


@router.get("/panchang", dependencies=[feature("panchang")])
def panchang(
    request: Request, day: date | None = Day, lat: float = Latitude, lon: float = Longitude,
    tz: str | None = Zone, lang: Lang = "en",
):  # fmt: skip
    throttle(request, "panchang", 600)
    _offset(tz, today_ist())  # a bad zone name is refused before it is used
    day = day or datetime.now(ZoneInfo(tz or zone_for(lat, lon))).date()
    found = panchang_of(day, lat, lon, tz)
    return {"panchang": found, "labels": free_narrator.panchang_labels(lang)}


month_cache = load.Shared(256)
calendar_cache = load.Shared(64)


def _charge_miss(request: Request) -> Callable[[], None]:
    return lambda: throttle(request, "compute-miss", get_settings().public_compute_limit_per_hour)


@router.get("/panchang/month", dependencies=[feature("panchang")])
def panchang_month(
    request: Request, year: int = Query(ge=1900, le=2100), month: int = Query(ge=1, le=12), lat: float = Latitude,
    lon: float = Longitude, tz: str | None = Zone, lang: Lang = "en",
):  # fmt: skip
    throttle(request, "panchang-month", 120)
    lat, lon = round(lat, 2), round(lon, 2)

    def compute() -> list[dict]:
        day, days = date(year, month, 1), []
        while day.month == month:
            full = panchang_of(day, lat, lon, tz)
            days.append({k: full[k] for k in ("date", "vara", "sunrise", "sunset", "moon_sign", "tithi", "nakshatra")})
            day += timedelta(days=1)
        return days

    days = month_cache.get((year, month, lat, lon, tz), _charge_miss(request), compute)
    return {"year": year, "month": month, "days": days, "labels": free_narrator.panchang_labels(lang)}


# -- festivals ---------------------------------------------------------------------------------------------


@router.get("/festivals", dependencies=[feature("calendar")])
def festivals(
    request: Request, year: int = Query(ge=1900, le=2100), tradition: Literal["mr", "hi"] = "mr",
    lat: float = Latitude, lon: float = Longitude, lang: Lang = "en",
):  # fmt: skip
    throttle(request, "festivals", 120)
    place = (float(round(lat)), float(round(lon)))  # a grid of one degree, so that a region shares one calendar
    try:
        calendar = calendar_cache.get(
            (year, tradition, *place), _charge_miss(request),
            lambda: engine_call(festival_calendar, year, *place, tradition),
        )  # fmt: skip
    except ValueError as error:
        raise HTTPException(422, "noSunrise") from error
    return {"calendar": public_data(calendar), "text": free_narrator.text("festivals", lang, calendar)}


# -- matching ----------------------------------------------------------------------------------------------


class Person(BaseModel):
    """A saved profile, or details typed for this matching."""

    profile_id: str | None = Field(None, max_length=32)
    name: str | None = Field(None, min_length=1, max_length=100)
    birth: BirthData | None = None
    permission_confirmed: bool = False

    @model_validator(mode="after")
    def one_source(self):
        if bool(self.profile_id) == bool(self.name and self.birth):
            raise ValueError("give either profile_id or name and birth")
        return self


class MatchingIn(BaseModel):
    a: Person  # the groom's side of the classical tables
    b: Person


def _person(db: DB, me, person: Person) -> tuple[str, dict]:
    if person.profile_id:
        data = decrypt(owned(db, Profile, person.profile_id, me).data_enc)
        return data["name"], data["birth"]
    if not person.permission_confirmed:
        raise HTTPException(422, "needPermission")
    return person.name, person.birth.model_dump(mode="json")


def _under_age(birth: dict) -> bool:
    return reader_of_profile({"birth": birth}, today_ist()).minor


def _keep(db: DB, me, model, row) -> None:
    db.add(row)
    db.flush()
    query = select(model).where(model.user_id == me.id).order_by(model.created_at.desc()).offset(MAX_SAVED)
    for old in db.scalars(query):
        db.delete(old)
    db.commit()


def _matching(row: Matching, lang: str) -> dict:
    data = decrypt(row.data_enc)
    koota = Ashtakoota.model_validate(data["ashtakoota"])
    dosha = ManglikMatch.model_validate(data["manglik"])
    text = free_narrator.text("matching", lang, koota, dosha)
    uncertain = data.get("star_uncertain", [False, False])
    if any(uncertain):  # shown before the score, on screen and in the PDF
        note = {"heading": t("matchingNoteHeading", lang), "items": [t("matchingStarUncertain", lang)]}
        text = {**text, "sections": [note, *text["sections"]]}
    return {
        "id": row.id, "created_at": row.created_at.isoformat() + "Z", "a": data["a"], "b": data["b"],
        "time_unknown": data["time_unknown"], "star_uncertain": uncertain, "ashtakoota": public_data(koota),
        "manglik": public_data(dosha), "text": text,
    }  # fmt: skip


@router.post("/matching", status_code=201, dependencies=[feature("matching"), write_limit])
def create_matching(db: DB, me: Me, body: MatchingIn, lang: Lang = "en"):
    if not notices.active(db, me, "storage"):
        raise HTTPException(422, "needConsent")
    heavy(me.id)
    (name_a, birth_a), (name_b, birth_b) = _person(db, me, body.a), _person(db, me, body.b)
    if any(_under_age(birth) for birth in (birth_a, birth_b)):  # marriage is for adults
        raise HTTPException(422, "matchingAdults")
    groom, bride = chart_of(birth_a), chart_of(birth_b)
    data = {
        "a": {"name": name_a, "birth": birth_a, "profile_id": body.a.profile_id},
        "b": {"name": name_b, "birth": birth_b, "profile_id": body.b.profile_id},
        "time_unknown": [chart.time_dependent for chart in (groom, bride)],
        "star_uncertain": [bool({"nakshatra", "moon_sign"} & set(chart.time_sensitive)) for chart in (groom, bride)],
        "ashtakoota": match_charts(groom, bride).model_dump(mode="json"),
        "manglik": manglik_match(manglik(groom), manglik(bride)).model_dump(mode="json"),
    }
    row = Matching(id=new_id(), user_id=me.id, a_profile_id=body.a.profile_id, b_profile_id=body.b.profile_id,
                   data_enc=encrypt(data), created_at=now())  # fmt: skip
    reply = _matching(row, lang)  # before saving, so that a text failure leaves nothing behind
    _keep(db, me, Matching, row)
    return reply


@router.get("/matching", dependencies=[feature("matching")])
def list_matchings(db: DB, me: Me):
    rows = db.scalars(select(Matching).where(Matching.user_id == me.id).order_by(Matching.created_at.desc()))
    items = []
    for row in rows:
        data = decrypt(row.data_enc)
        items.append({"id": row.id, "created_at": row.created_at.isoformat() + "Z", "a": data["a"]["name"],
                      "b": data["b"]["name"], "total": data["ashtakoota"]["total"]})  # fmt: skip
    return {"items": items, "next_cursor": None}


@router.get("/matching/{matching_id}", dependencies=[feature("matching")])
def get_matching(matching_id: str, db: DB, me: Me, lang: Lang = "en"):
    return _matching(owned(db, Matching, matching_id, me), lang)


@router.delete("/matching/{matching_id}", status_code=204, dependencies=[write_limit])
def delete_matching(matching_id: str, db: DB, me: Me):
    db.delete(owned(db, Matching, matching_id, me))
    db.commit()


@router.get("/matching/{matching_id}/pdf-key", dependencies=[feature("matching")])
def matching_pdf_key(matching_id: str, db: DB, me: Me):
    owned(db, Matching, matching_id, me)
    return {"key": make_download_key(matching_id)}


def matching_html(data: dict, lang: str) -> str:
    """The findings are the narrator document; the names and birth details are the user's."""
    sides = free_narrator.matching_sides(lang)
    return pdf.render_matching_html(data, [(sides["groom"], data["a"]), (sides["bride"], data["b"])], lang)


@router.get("/matching/{matching_id}/pdf", dependencies=[feature("matching")])
def matching_pdf(
    request: Request, matching_id: str, db: DB, lang: Lang = "en", key: str = Query("", max_length=200),
    authorization: str = Header(""),
):  # fmt: skip
    throttle(request, "matching-pdf", 60)
    if key:
        row = db.get(Matching, matching_id) if check_download_key(key, matching_id) else None
        if row is None:
            raise HTTPException(401, "not signed in")
    else:
        row = owned(db, Matching, matching_id, current_user(db, authorization))
    with load.pdf_slot(row.user_id, client_of(request)):
        content = pdf.html_to_pdf(matching_html(_matching(row, lang), lang))
    return Response(content, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="Matching_{lang}.pdf"'})  # fmt: skip


# -- muhurta -----------------------------------------------------------------------------------------------


class PlaceIn(BaseModel):
    latitude: float = Field(ge=-66.5, le=66.5)
    longitude: float = Field(ge=-180, le=180)
    place_name: str = Field("", max_length=200)
    utc_offset_minutes: float | None = Field(None, ge=-840, le=900)


class MuhurtaIn(BaseModel):
    kind: Kind
    start: date = Field(alias="from")
    end: date = Field(alias="to")
    place: PlaceIn
    profile_ids: list[str] = Field([], max_length=4)


def moon_of(db, me, profile_id: str) -> MoonPosition:
    chart = chart_of(decrypt(owned(db, Profile, profile_id, me).data_enc)["birth"])
    return MoonPosition.from_longitude(chart.planets["moon"].longitude)


def muhurta_search(me, kind: str, start: date, end: date, latitude: float, longitude: float, moons: list,
                   utc_offset_minutes: float | None) -> MuhurtaResult:  # fmt: skip
    """One search, within the limits every search of a person counts against."""
    days = (end - start).days + 1
    if not (date(1900, 1, 1) <= start <= end <= date(2100, 12, 31)) or days > get_settings().muhurta_max_days:
        raise HTTPException(422, "dateRange")
    try:
        with load.slot():
            if not limiter.allow(f"muhurta:{me.id}", get_settings().muhurta_days_per_hour, cost=days):
                raise HTTPException(429, "rateLimited")
            return engine_call(find_muhurta, kind, start, end, latitude, longitude, moons, utc_offset_minutes)
    except ValueError as error:
        raise HTTPException(422, "noSunrise") from error


@router.post("/muhurta", dependencies=[feature("muhurta"), write_limit])
def muhurta(db: DB, me: Me, body: MuhurtaIn, lang: Lang = "en"):
    """The search is saved only with storage consent; `id` is null otherwise."""
    if body.kind == "marriage" and any(
        _under_age(decrypt(owned(db, Profile, i, me).data_enc)["birth"]) for i in body.profile_ids
    ):
        raise HTTPException(422, "matchingAdults")
    moons = [moon_of(db, me, profile_id) for profile_id in body.profile_ids]
    result = muhurta_search(me, body.kind, body.start, body.end, body.place.latitude, body.place.longitude, moons,
                            body.place.utc_offset_minutes)  # fmt: skip
    reply = {"id": None, "result": public_data(result), "text": free_narrator.text("muhurta", lang, result)}
    if notices.active(db, me, "storage"):
        row = MuhurtaSearch(id=new_id(), user_id=me.id, created_at=now(), data_enc=encrypt({
            "request": body.model_dump(mode="json", by_alias=True), "result": reply["result"],
            "raw": result.model_dump(mode="json")}))  # fmt: skip
        reply["id"] = row.id
        _keep(db, me, MuhurtaSearch, row)
    return reply


@router.get("/muhurta", dependencies=[feature("muhurta")])
def list_muhurta(db: DB, me: Me):
    rows = db.scalars(select(MuhurtaSearch).where(MuhurtaSearch.user_id == me.id)
                      .order_by(MuhurtaSearch.created_at.desc()))  # fmt: skip
    items = [{"id": r.id, "created_at": r.created_at.isoformat() + "Z", **decrypt(r.data_enc)["request"]}
             for r in rows]  # fmt: skip
    return {"items": items, "next_cursor": None}


@router.get("/muhurta/{search_id}", dependencies=[feature("muhurta")])
def get_muhurta(search_id: str, db: DB, me: Me, lang: Lang = "en"):
    row = owned(db, MuhurtaSearch, search_id, me)
    data = decrypt(row.data_enc)
    result = MuhurtaResult.model_validate(data.pop("raw"))
    return {"id": row.id, **data, "text": free_narrator.text("muhurta", lang, result)}


@router.delete("/muhurta/{search_id}", status_code=204, dependencies=[write_limit])
def delete_muhurta(search_id: str, db: DB, me: Me):
    db.delete(owned(db, MuhurtaSearch, search_id, me))
    db.commit()


# -- learn -------------------------------------------------------------------------------------------------


def _article(db, lang: str, path: Path) -> dict:
    edited = cms.live(db, f"learn:{path.stem}", lang)
    body = edited["body"] if edited else path.read_text(encoding="utf-8")
    title = next((line[2:].strip() for line in body.splitlines() if line.startswith("# ")), path.stem)
    return {"slug": path.stem, "title": title, "body": body}


def _shown(db, slug: str) -> bool:
    """The articles about Vastu go with that module."""
    return not slug.startswith("vastu-") or enabled(db, "vastu")


@router.get("/learn", dependencies=[feature("learn")])
def learn(db: DB, lang: Lang = "en"):
    articles = (_article(db, lang, p) for p in sorted((CONTENT / lang).glob("*.md")) if _shown(db, p.stem))
    items = [{k: a[k] for k in ("slug", "title")} for a in articles]
    return {"items": items, "next_cursor": None}


@router.get("/learn/{slug}", dependencies=[feature("learn")])
def learn_article(slug: str, db: DB, lang: Lang = "en"):
    path = CONTENT / lang / f"{slug}.md"
    if not SLUG.fullmatch(slug) or not path.is_file() or not _shown(db, slug):
        raise HTTPException(404, "not found")
    return _article(db, lang, path)
