"""Second opinion, prediction diary, wellbeing and safety notes (PROMPT 17 parts C, D, E)."""

from datetime import date, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select

from backend.app.accounts import _need_storage
from backend.app.db import Profile, User, now
from backend.app.deps import DB, Me, require, write_limit
from backend.app.family.service import chart_of
from backend.app.family.service import config as family_config
from backend.app.flags import any_feature, enabled, feature
from backend.app.free import heavy, owned, today_ist
from backend.app.schemas import Lang
from backend.app.security import decrypt, encrypt, new_id
from backend.app.trust import guard, second_opinion, service
from backend.app.trust.models import Prediction, SecondOpinion

router = APIRouter(prefix="/api/v1/trust", tags=["P17"])
admin = APIRouter(prefix="/api/v1/admin/review-lists", tags=["P17"])
Manager = Annotated[User, require("moderator", "reviews.moderate")]
Source = Literal["app", "other", "self"]
Topic = Literal["career", "business", "money", "family", "health_routine", "education", "property", "other"]
Outcome = Literal["yes", "partly", "no"]


class OpinionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile_id: str = Field(max_length=32)
    claim: str = Field(min_length=3, max_length=1000)
    lang: Lang = "mr"


class PredictionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: Source
    topic: Topic
    text: str = Field(min_length=1, max_length=500)
    window_from: date
    window_to: date
    profile_id: str | None = Field(None, max_length=32)
    aggregate_opt_in: bool = False


class AnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    outcome: Outcome | None = None
    note: str | None = Field(None, max_length=500)
    aggregate_opt_in: bool | None = None


# No astrologer review can yet be taken, paid for or answered, so none is offered whatever price the config holds:
# accepting a request would promise work that nobody receives (docs/OPEN_QUESTIONS.md B990).
REVIEW_BUILT = False


def _price(db: DB) -> int:
    """The astrologer review is offered only once it is built, while consultations are on and a price is set."""
    price = family_config()["second_opinion"]["review_price_paise"]
    return price if REVIEW_BUILT and enabled(db, "consult_chat") else 0


def _opinion(row: SecondOpinion) -> dict:
    return {"id": row.id, "profile_id": row.profile_id, "review": row.review,
            "created_at": row.created_at.isoformat() + "Z", **decrypt(row.data_enc)}  # fmt: skip


@router.post("/second-opinions", status_code=201, dependencies=[feature("second_opinion"), write_limit])
def ask(body: OpinionIn, db: DB, me: Me):
    _need_storage(db, me)
    profile = decrypt(owned(db, Profile, body.profile_id, me).data_enc)
    screen = guard.screen_user_text(db, me.id, body.claim)
    db.commit()
    if screen.distress or guard.is_distress(body.claim):  # no astrology on such words
        raise HTTPException(409, "careFirst")
    heavy(me.id)
    today = today_ist()
    count = db.scalar(select(func.count()).select_from(SecondOpinion).where(
        SecondOpinion.user_id == me.id, SecondOpinion.created_at >= now() - timedelta(days=1)))  # fmt: skip
    if count >= 20:
        raise HTTPException(429, "rateLimited")
    results, notes = second_opinion.check(chart_of(profile["birth"]), body.claim, body.lang, today)
    row = SecondOpinion(id=new_id(), user_id=me.id, profile_id=body.profile_id, created_at=now(), review="none",
                        data_enc=encrypt({"claim": body.claim, "lang": body.lang, "results": results,
                                          "notes": notes}))  # fmt: skip
    db.add(row)
    db.commit()
    return _opinion(row)


@router.get("/second-opinions", dependencies=[feature("second_opinion")])
def opinions(db: DB, me: Me):
    rows = db.scalars(select(SecondOpinion).where(SecondOpinion.user_id == me.id)
                      .order_by(SecondOpinion.created_at.desc()).limit(50))  # fmt: skip
    price = _price(db)
    return {"items": [_opinion(r) for r in rows], "review": {"available": price > 0, "price_paise": price}}


@router.post("/second-opinions/{opinion_id}/review", dependencies=[feature("second_opinion"), write_limit])
def ask_review(opinion_id: str, db: DB, me: Me):
    row = owned(db, SecondOpinion, opinion_id, me)
    if _price(db) <= 0:
        raise HTTPException(409, "notAvailable")
    if row.review == "none":
        row.review = "asked"
        db.commit()
    return _opinion(row)


@router.get("/predictions", dependencies=[feature("prediction_diary")])
def predictions(db: DB, me: Me):
    newest = (Prediction.window_to.desc(), Prediction.created_at.desc())
    rows = list(db.scalars(select(Prediction).where(Prediction.user_id == me.id).order_by(*newest).limit(200)))
    today = today_ist()
    return {"items": [service.prediction_view(r, today) for r in rows], "app_record": service.app_record(rows)}


@router.post("/predictions", status_code=201, dependencies=[feature("prediction_diary"), write_limit])
def add_prediction(body: PredictionIn, db: DB, me: Me):
    _need_storage(db, me)
    if body.profile_id:
        owned(db, Profile, body.profile_id, me)
    if not (date(2000, 1, 1) <= body.window_from <= body.window_to <= date(2100, 1, 1)) or not body.text.strip():
        raise HTTPException(422, "badContent")
    if db.scalar(select(func.count()).select_from(Prediction).where(Prediction.user_id == me.id)) >= 200:
        raise HTTPException(409, "tooMany")
    row = Prediction(id=new_id(), user_id=me.id, profile_id=body.profile_id, source=body.source, topic=body.topic,
                     data_enc=encrypt({"text": body.text.strip()}), window_from=body.window_from,
                     window_to=body.window_to, outcome="", aggregate_opt_in=body.aggregate_opt_in,
                     created_at=now())  # fmt: skip
    db.add(row)
    db.commit()
    return service.prediction_view(row, today_ist())


@router.put("/predictions/{prediction_id}", dependencies=[feature("prediction_diary"), write_limit])
def answer_prediction(prediction_id: str, body: AnswerIn, db: DB, me: Me):
    row = owned(db, Prediction, prediction_id, me)
    if body.outcome:
        row.outcome, row.answered_at = body.outcome, now()
    if body.note is not None:
        row.data_enc = encrypt(decrypt(row.data_enc) | {"note": body.note})
    if body.aggregate_opt_in is not None:
        row.aggregate_opt_in = body.aggregate_opt_in
    db.commit()
    return service.prediction_view(row, today_ist())


@router.delete("/predictions/{prediction_id}", status_code=204,
               dependencies=[feature("prediction_diary"), write_limit])  # fmt: skip
def delete_prediction(prediction_id: str, db: DB, me: Me):
    db.delete(owned(db, Prediction, prediction_id, me))
    db.commit()
    return Response(status_code=204)


@router.get("/wellbeing-card", dependencies=[feature("wellbeing_referral")])
def wellbeing_card(db: DB, me: Me, session_id: str | None = Query(None, max_length=32), lang: Lang = "mr"):
    return service.wellbeing_card(db, me.id, session_id, lang)


@router.get("/safety-note", dependencies=[any_feature("partner_signup", "purohit_booking", "area_marketplace")])
def safety_note(db: DB, me: Me, lang: Lang = "mr"):
    return service.safety_note(db, me.id, lang)


@admin.get("/{name}")
def review_list(name: str, db: DB, staff: Manager):
    found = service.review_list(name)
    if found is None:
        raise HTTPException(404, "not found")
    return found
