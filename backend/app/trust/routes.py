"""Second opinion, prediction diary, wellbeing and safety notes.

Route stubs of PROMPT 17: paths and guards are the contract; the part "family and trust" fills the bodies."""

from typing import Annotated

from fastapi import APIRouter, HTTPException

from backend.app.db import User
from backend.app.deps import DB, Me, require, write_limit
from backend.app.flags import feature

router = APIRouter(prefix="/api/v1/trust", tags=["P17"])
admin = APIRouter(prefix="/api/v1/admin/review-lists", tags=["P17"])
Manager = Annotated[User, require("moderator", "reviews.moderate")]


def _todo():
    raise HTTPException(501, "notBuilt")


@router.post("/second-opinions", dependencies=[feature("second_opinion"), write_limit])
def ask(db: DB, me: Me):
    _todo()


@router.get("/second-opinions", dependencies=[feature("second_opinion")])
def opinions(db: DB, me: Me):
    _todo()


@router.post("/second-opinions/{opinion_id}/review", dependencies=[feature("second_opinion"), write_limit])
def ask_review(opinion_id: str, db: DB, me: Me):
    _todo()


@router.get("/predictions", dependencies=[feature("prediction_diary")])
def predictions(db: DB, me: Me):
    _todo()


@router.post("/predictions", dependencies=[feature("prediction_diary"), write_limit])
def add_prediction(db: DB, me: Me):
    _todo()


@router.put("/predictions/{prediction_id}", dependencies=[feature("prediction_diary"), write_limit])
def answer_prediction(prediction_id: str, db: DB, me: Me):
    _todo()


@router.delete("/predictions/{prediction_id}", dependencies=[feature("prediction_diary"), write_limit])
def delete_prediction(prediction_id: str, db: DB, me: Me):
    _todo()


@router.get("/wellbeing-card", dependencies=[feature("wellbeing_referral")])
def wellbeing_card(db: DB, me: Me):
    _todo()


@router.get("/safety-note")
def safety_note(db: DB, me: Me):
    _todo()


@admin.get("/{name}")
def review_list(name: str, db: DB, staff: Manager):
    _todo()
