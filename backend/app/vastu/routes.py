"""Module V, Vastu: properties, floor plans, compass, mandala, checks, Ayadi, muhurta and the site guide.
The rules and calculations are engine.vastu; nothing here states anything about a property by itself."""

from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from backend.app import free, free_narrator, notices
from backend.app import heavy as load
from backend.app.db import Profile, User, now
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import enabled, feature
from backend.app.security import decrypt, decrypt_bytes, encrypt, encrypt_bytes, new_id
from backend.app.vastu import content
from backend.app.vastu.models import VastuPlan, VastuProperty, VastuPropertyChange, VastuReading
from backend.app.vastu.schemas import AyadiIn, CompassIn, Floor, MuhurtaIn, NewPropertyIn, PlanFloor, PlanIn, PropertyIn
from backend.narrator.schema import Lang
from engine.constants import NAKSHATRAS

MAX_PROPERTIES = 50
MAX_READINGS = 50  # kept per property; the oldest go first
MAX_IMAGE = 5 * 1024 * 1024
MAX_IMAGES = 30  # per account
MAX_IMAGE_BYTES = 70 * 1024 * 1024  # per account, as stored (encryption adds a third): about 50 MB of files
IMAGE_KINDS = {"image/png": b"\x89PNG\r\n\x1a\n", "image/jpeg": b"\xff\xd8\xff", "application/pdf": b"%PDF-"}


def account(me: Me) -> User:
    """Every Vastu route needs an account: addresses and plans are not kept for a guest."""
    if me.is_guest:
        raise HTTPException(403, "signInFirst")
    return me


router = APIRouter(prefix="/api/v1/vastu", tags=["V"], dependencies=[feature("vastu"), Depends(account)])


def need_storage(db, user_id: str) -> None:
    """Every Vastu write needs the storage consent. Call it before any row is locked."""
    if not notices.holds(db, user_id, "storage"):
        raise HTTPException(422, "needConsent")


def writable(db, me: User, property_id: str) -> VastuProperty:
    """The person's property, locked for a write made under the storage consent."""
    property_of(db, me, property_id)  # "not found" before any question of consent
    need_storage(db, me.id)
    return property_of(db, me, property_id, lock=True)


def property_of(db, me: User, property_id: str, lock: bool = False) -> VastuProperty:
    query = select(VastuProperty).where(VastuProperty.id == property_id, VastuProperty.user_id == me.id)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    row = db.scalar(query)
    if row is None:
        raise HTTPException(404, "not found")
    return row


def _profiles_owned(db, me: User, body: PropertyIn) -> None:
    for profile_id in (body.owner_profile_id, body.spouse_profile_id):
        if profile_id:
            free.owned(db, Profile, profile_id, me)


def plan_rows(db, row: VastuProperty) -> list[VastuPlan]:
    return list(db.scalars(select(VastuPlan).where(VastuPlan.property_id == row.id).order_by(VastuPlan.floor)))


def view(db, row: VastuProperty) -> dict:
    floors = [{"floor": p.floor, "version": p.version, "plan": p.data_enc is not None, "image": p.image_type}
              for p in plan_rows(db, row)]  # fmt: skip
    return decrypt(row.data_enc) | {
        "id": row.id, "floors": floors,
        "created_at": row.created_at.isoformat() + "Z", "updated_at": row.updated_at.isoformat() + "Z",
    }  # fmt: skip


def touch(row: VastuProperty) -> None:
    row.updated_at = now()  # the retention period counts from the last change


# -- properties --------------------------------------------------------------------------------------------


@router.post("/properties", status_code=201, dependencies=[write_limit])
def create_property(db: DB, me: Me, body: NewPropertyIn, lang: Lang = "en"):
    if not notices.holds(db, me.id, "storage"):  # the consent the app asks for before anything is saved
        if not body.consent:
            raise HTTPException(422, "needConsent")
        notices.give(db, me, "storage", notices.NOTICES["storage"][-1])
    _profiles_owned(db, me, body)
    db.execute(select(User.id).where(User.id == me.id).with_for_update())  # the limit holds for two at once
    count = db.scalar(select(func.count()).select_from(VastuProperty).where(VastuProperty.user_id == me.id))
    if count >= MAX_PROPERTIES:
        raise HTTPException(409, "vastuLimit")
    data = body.model_dump(mode="json", exclude={"consent"})
    row = VastuProperty(id=new_id(), user_id=me.id, data_enc=encrypt(data), created_at=now(), updated_at=now())
    db.add(row)
    db.commit()
    return view(db, row) | {"disclaimer": content.disclaimer(lang)}


@router.get("/properties")
def list_properties(db: DB, me: Me, lang: Lang = "en"):
    rows = db.scalars(select(VastuProperty).where(VastuProperty.user_id == me.id)
                      .order_by(VastuProperty.created_at.desc()))  # fmt: skip
    return {"items": [view(db, r) for r in rows], "next_cursor": None, "disclaimer": content.disclaimer(lang)}


@router.get("/properties/{property_id}")
def get_property(property_id: str, db: DB, me: Me, lang: Lang = "en"):
    return view(db, property_of(db, me, property_id)) | {"disclaimer": content.disclaimer(lang)}


@router.put("/properties/{property_id}", dependencies=[write_limit])
def put_property(property_id: str, db: DB, me: Me, body: PropertyIn, lang: Lang = "en"):
    row = writable(db, me, property_id)
    _profiles_owned(db, me, body)
    before, data = decrypt(row.data_enc), body.model_dump(mode="json")
    changed = sorted(k for k in data if data[k] != before.get(k))
    if changed:
        row.data_enc = encrypt(data)
        touch(row)
        db.add(VastuPropertyChange(property_id=row.id, user_id=me.id, fields=",".join(changed), changed_at=now()))
    db.commit()
    return view(db, row) | {"disclaimer": content.disclaimer(lang)}


@router.delete("/properties/{property_id}", status_code=204, dependencies=[write_limit])
def delete_property(property_id: str, db: DB, me: Me):
    from backend.app.vastu.privacy import delete_properties

    delete_properties(db, [property_of(db, me, property_id, lock=True).id])
    db.commit()


@router.get("/properties/{property_id}/history")
def history(property_id: str, db: DB, me: Me):
    row = property_of(db, me, property_id)
    changes = db.scalars(select(VastuPropertyChange).where(VastuPropertyChange.property_id == row.id)
                         .order_by(VastuPropertyChange.id.desc()).limit(200))  # fmt: skip
    return {"items": [{"fields": c.fields.split(","), "at": c.changed_at.isoformat() + "Z"} for c in changes],
            "next_cursor": None}  # fmt: skip


# -- plans -------------------------------------------------------------------------------------------------


def _plan_row(db, row: VastuProperty, floor: int) -> VastuPlan | None:
    return db.scalar(select(VastuPlan).where(VastuPlan.property_id == row.id, VastuPlan.floor == floor)
                     .execution_options(populate_existing=True))  # fmt: skip


def _new_plan_row(db, row: VastuProperty, floor: int) -> VastuPlan:
    plan = VastuPlan(id=new_id(), property_id=row.id, user_id=row.user_id, floor=floor, version=0, updated_at=now())
    db.add(plan)
    return plan


def _plan_view(plan: VastuPlan) -> dict:
    return {"floor": plan.floor, "version": plan.version, "image": plan.image_type,
            "plan": decrypt(plan.data_enc) if plan.data_enc else None}  # fmt: skip


@router.get("/properties/{property_id}/plans/{floor}")
def get_plan(property_id: str, floor: Floor, db: DB, me: Me, lang: Lang = "en"):
    plan = _plan_row(db, property_of(db, me, property_id), floor)
    if plan is None:
        raise HTTPException(404, "not found")
    return _plan_view(plan) | {"disclaimer": content.disclaimer(lang)}


@router.put("/properties/{property_id}/plans/{floor}", dependencies=[write_limit])
def put_plan(property_id: str, floor: PlanFloor, db: DB, me: Me, body: PlanIn, lang: Lang = "en"):
    """Saved only over the version the change was made on, so that two devices do not undo each other."""
    row = writable(db, me, property_id)
    plan = _plan_row(db, row, floor)
    if (plan.version if plan else 0) != body.version:
        db.rollback()
        raise HTTPException(409, "vastuVersionConflict")
    plan = plan or _new_plan_row(db, row, floor)
    try:
        db.flush()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "vastuVersionConflict") from error
    data = encrypt(body.plan.model_dump(mode="json", exclude_unset=True, exclude_none=True))
    saved = db.execute(update(VastuPlan).where(VastuPlan.id == plan.id, VastuPlan.version == body.version)
                       .values(data_enc=data, version=body.version + 1, updated_at=now()))  # fmt: skip
    if saved.rowcount != 1:
        db.rollback()
        raise HTTPException(409, "vastuVersionConflict")
    touch(row)
    db.commit()
    return _plan_view(_plan_row(db, row, floor)) | {"disclaimer": content.disclaimer(lang)}


@router.delete("/properties/{property_id}/plans/{floor}", status_code=204, dependencies=[write_limit])
def delete_plan(property_id: str, floor: Floor, db: DB, me: Me):
    row = property_of(db, me, property_id, lock=True)
    plan = _plan_row(db, row, floor)
    if plan is None:
        raise HTTPException(404, "not found")
    db.delete(plan)
    touch(row)
    db.commit()


@router.post("/properties/{property_id}/plans/{floor}/image", status_code=201, dependencies=[write_limit])
async def put_image(property_id: str, floor: PlanFloor, request: Request, db: DB, me: Me):
    """The file itself is the body (main.py allows it the larger size); its first bytes must be of the named kind."""
    kind = request.headers.get("content-type", "").split(";")[0].strip().lower()
    body = await request.body()
    if len(body) > MAX_IMAGE:
        raise HTTPException(413, "vastuBadFile")
    if kind not in IMAGE_KINDS or not body.startswith(IMAGE_KINDS[kind]):
        raise HTTPException(415, "vastuBadFile")
    # off the event loop: waiting for a row lock there would stop every other request, the lock's holder included
    return await run_in_threadpool(_store_image, db, me, property_id, floor, kind, body)


def _store_image(db, me: User, property_id: str, floor: int, kind: str, body: bytes) -> dict:
    property_of(db, me, property_id)
    need_storage(db, me.id)
    # the account's limits hold for two uploads at once
    db.execute(select(User.id).where(User.id == me.id).with_for_update(key_share=True))
    row = property_of(db, me, property_id, lock=True)
    plan = _plan_row(db, row, floor) or _new_plan_row(db, row, floor)
    stored = encrypt_bytes(body)
    count, size = db.execute(
        select(func.count(), func.coalesce(func.sum(func.length(VastuPlan.image)), 0))
        .where(VastuPlan.user_id == me.id, VastuPlan.image.is_not(None), VastuPlan.id != plan.id)
    ).one()  # fmt: skip
    if count >= MAX_IMAGES or size + len(stored) > MAX_IMAGE_BYTES:
        raise HTTPException(409, "vastuImageLimit")
    plan.image, plan.image_type, plan.updated_at = stored, kind, now()
    touch(row)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "vastuVersionConflict") from error
    return {"floor": floor, "image": kind}


@router.get("/properties/{property_id}/plans/{floor}/image")
def get_image(property_id: str, floor: Floor, db: DB, me: Me):
    plan = _plan_row(db, property_of(db, me, property_id), floor)
    if plan is None or plan.image_type is None:
        raise HTTPException(404, "not found")
    return Response(decrypt_bytes(plan.image), media_type=plan.image_type,
                    headers={"Content-Disposition": "attachment", "Content-Security-Policy": "sandbox"})  # fmt: skip


@router.delete("/properties/{property_id}/plans/{floor}/image", status_code=204, dependencies=[write_limit])
def delete_image(property_id: str, floor: Floor, db: DB, me: Me):
    row = property_of(db, me, property_id, lock=True)
    plan = _plan_row(db, row, floor)
    if plan is None or plan.image_type is None:
        raise HTTPException(404, "not found")
    plan.image = plan.image_type = None
    if plan.data_enc is None:
        db.delete(plan)
    touch(row)
    db.commit()


def chosen_plan(db, row: VastuProperty, floor: int | None) -> tuple[int | None, dict]:
    """The plan of `floor`; without one named, the property's own floor, else the lowest floor drawn."""
    drawn = {p.floor: p for p in plan_rows(db, row) if p.data_enc}
    if floor is None:
        own = decrypt(row.data_enc).get("floor")
        floor = own if own in drawn else min(drawn, default=None)
    elif floor not in drawn:
        raise HTTPException(404, "not found")
    return floor, facts(decrypt(drawn[floor].data_enc)) if floor is not None else {}


def facts(plan: dict) -> dict:
    """The plan as the engine reads it. The editor sends every list and map, empty when nothing was marked, and
    nothing marked does not say that there is nothing: such a fact stays "not checked"."""
    return {k: v for k, v in plan.items() if v not in ([], {})}


# -- compass -----------------------------------------------------------------------------------------------


def compass_result(readings: list[dict], latitude: float, longitude: float, day: date) -> dict:
    engine = content.engine()
    try:
        average = engine.average_heading(readings)
        declination = engine.declination(latitude, longitude, day)
    except ValueError as error:  # no mean direction, or a date outside the magnetic model
        raise HTTPException(422, "vastuReadings") from error
    true = (average["magnetic"] + declination) % 360
    accuracy = [r["accuracy"] for r in readings if r.get("accuracy") is not None]
    return {
        "magnetic": round(average["magnetic"], 2), "declination": round(declination, 2), "true": round(true, 2),
        "zone8": engine.zone_of(true, 8), "zone16": engine.zone_of(true, 16), "zone32": engine.zone_of(true, 32),
        "spread": average["spread"], "accuracy": max(accuracy) if accuracy else None,
    }  # fmt: skip


def latest_compass(db, row: VastuProperty) -> dict | None:
    found = db.scalar(select(VastuReading).where(VastuReading.property_id == row.id)
                      .order_by(VastuReading.created_at.desc(), VastuReading.id).limit(1))  # fmt: skip
    if found is None:
        return None
    return decrypt(found.data_enc)["result"] | {"at": found.created_at.isoformat() + "Z"}


@router.post("/properties/{property_id}/compass", dependencies=[write_limit])
def compass(property_id: str, db: DB, me: Me, body: CompassIn, lang: Lang = "en"):
    row = writable(db, me, property_id)
    data = decrypt(row.data_enc)
    if data.get("latitude") is None or data.get("longitude") is None:
        raise HTTPException(422, "vastuPlaceNeeded")
    readings = [r.model_dump() for r in body.readings]
    result = compass_result(readings, data["latitude"], data["longitude"], now().date())
    stored = encrypt({"readings": readings, "result": result})
    db.add(VastuReading(id=new_id(), property_id=row.id, user_id=me.id, data_enc=stored, created_at=now()))
    db.flush()
    old = db.scalars(select(VastuReading).where(VastuReading.property_id == row.id)
                     .order_by(VastuReading.created_at.desc(), VastuReading.id).offset(MAX_READINGS))  # fmt: skip
    for extra in old:
        db.delete(extra)
    touch(row)
    db.commit()
    return result | {"disclaimer": content.disclaimer(lang)}


# -- mandala and checks ------------------------------------------------------------------------------------


def overlay(plan: dict, grid: int, lang: str) -> dict:
    """The mandala over the outline, with the deity names in `lang`."""
    if not plan.get("outline") or plan.get("north_deg") is None:
        raise HTTPException(422, "vastuPlanNeeded")
    try:
        result = content.engine().mandala_overlay(content.library(), plan, grid=grid)
    except ValueError as error:
        raise HTTPException(422, "vastuPlanNeeded") from error
    if result.get("entrance_unclear"):  # the door's wall faces between two directions: measure again
        result["entrance_unclear_text"] = content.text("vastu.rule.entrance_unclear", lang)
    for square in result["squares"]:
        square["names"] = [d["names"].get(lang) or d["names"]["en"] for d in square["deities"]]
    return result


@router.get("/properties/{property_id}/mandala")
def mandala(
    property_id: str, db: DB, me: Me, grid: Literal["81", "64"] = "81", floor: Floor | None = None,
    lang: Lang = "en",
):  # fmt: skip
    floor, plan = chosen_plan(db, property_of(db, me, property_id), floor)
    free.heavy(me.id)
    result = overlay(plan, int(grid), lang)
    return content.resolve(result, lang) | {"floor": floor, "disclaimer": content.disclaimer(lang)}


def evaluation(db, plan: dict) -> tuple[dict, dict]:
    """(every rule's result, the summary) for a plan."""
    engine, library = content.engine(), content.library()
    found = engine.evaluate(library, plan, modern=enabled(db, "vastu_modern"))
    return found, engine.summarise(library, found)


def checks_view(floor, found: dict, summary: dict, lang: str) -> dict:
    return content.resolve(found | {"summary": summary}, lang) | {
        "floor": floor, "disclaimer": content.disclaimer(lang),
    }  # fmt: skip


@router.get("/properties/{property_id}/checks")
def checks(property_id: str, db: DB, me: Me, floor: Floor | None = None, lang: Lang = "en"):
    floor, plan = chosen_plan(db, property_of(db, me, property_id), floor)
    free.heavy(me.id)
    found, summary = evaluation(db, plan)
    return checks_view(floor, found, summary, lang)


# -- Ayadi -------------------------------------------------------------------------------------------------


def nakshatra_of(db, me: User, profile_id: str) -> int:
    return free.moon_of(db, me, profile_id).nakshatra + 1


def star_id(index: int | None) -> str | None:
    return None if index is None else NAKSHATRAS[index - 1]


def ayadi_values(length: float, breadth: float, unit: str, nakshatra: int | None, lang: str) -> dict:
    """`nakshatra` is 1 (Ashwini) to 27."""
    try:
        result = content.engine().ayadi(length, breadth, unit, nakshatra=star_id(nakshatra))
    except ValueError as error:
        raise HTTPException(422, "vastuDimensions") from error
    return content.ayadi_view(result, lang)


def _stars(db, me: User, body: AyadiIn) -> tuple[int | None, int | None]:
    star = body.nakshatra
    if star is None and body.profile_id:
        star = nakshatra_of(db, me, body.profile_id)
    return star, nakshatra_of(db, me, body.spouse_profile_id) if body.spouse_profile_id else None


@router.post("/ayadi", dependencies=[write_limit])
def ayadi(db: DB, me: Me, body: AyadiIn, lang: Lang = "en"):
    free.heavy(me.id)
    star, spouse = _stars(db, me, body)
    result = ayadi_values(body.length, body.breadth, body.unit, star, lang)
    if spouse is not None:
        other = ayadi_values(body.length, body.breadth, body.unit, spouse, lang)
        result["spouse_nakshatra_relation"] = other.get("nakshatra_relation")
    return result | {"nakshatra": star, "disclaimer": content.disclaimer(lang)}


@router.post("/ayadi/find", dependencies=[write_limit])
def ayadi_find(db: DB, me: Me, body: AyadiIn, lang: Lang = "en"):
    free.heavy(me.id)
    star, _ = _stars(db, me, body)
    try:
        with load.slot():
            found = content.engine().find_dimensions(body.length, body.breadth, body.unit, nakshatra=star_id(star))
    except ValueError as error:
        raise HTTPException(422, "vastuDimensions") from error
    items = [content.ayadi_view(f, lang) for f in found]
    return {"items": items, "nakshatra": star, "disclaimer": content.disclaimer(lang)}


# -- muhurta and site guide --------------------------------------------------------------------------------


def muhurta_of(db, me: User, row: VastuProperty, kind: str, start: date, end: date, lang: str,
               utc_offset_minutes: float | None = None) -> dict:  # fmt: skip
    """The building muhurtas at the property's place, with the owner's (and spouse's) Tara and Chandra bala."""
    data = decrypt(row.data_enc)
    if data.get("latitude") is None or data.get("longitude") is None:
        raise HTTPException(422, "vastuPlaceNeeded")
    ids = [data.get("owner_profile_id"), data.get("spouse_profile_id")]
    present = [i for i in ids if i and (p := db.get(Profile, i)) is not None and p.user_id == me.id]
    moons = [free.moon_of(db, me, i) for i in present]
    result = free.muhurta_search(me, kind, start, end, data["latitude"], data["longitude"], moons,
                                 utc_offset_minutes)  # fmt: skip
    return {"result": free.public_data(result), "text": free_narrator.text("muhurta", lang, result)}


@router.post("/properties/{property_id}/muhurta", dependencies=[feature("muhurta"), write_limit])
def muhurta(property_id: str, db: DB, me: Me, body: MuhurtaIn, lang: Lang = "en"):
    row = property_of(db, me, property_id)
    reply = muhurta_of(db, me, row, body.kind, body.start, body.end, lang, body.utc_offset_minutes)
    return reply | {"disclaimer": content.disclaimer(lang)}


@router.get("/guide/site")
def guide(lang: Lang = "en"):
    return content.site_guide(lang) | {"disclaimer": content.disclaimer(lang)}
