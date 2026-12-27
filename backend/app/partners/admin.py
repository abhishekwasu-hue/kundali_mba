"""Staff: partner queues per role, rites editor, marketplace numbers.

Route stubs of PROMPT 17: paths and guards are the contract; the part "partners" fills the bodies."""

from typing import Annotated

from fastapi import APIRouter, HTTPException

from backend.app.db import User
from backend.app.deps import DB, require, write_limit

router = APIRouter(prefix="/api/v1/admin/service-partners", tags=["P17"])
rites_router = APIRouter(prefix="/api/v1/admin/rites", tags=["P17"])
Manager = Annotated[User, require("moderator", "astrologers.manage")]


def _todo():
    raise HTTPException(501, "notBuilt")


@router.get("")
def queue(db: DB, staff: Manager):
    _todo()


@router.get("/report")
def marketplace_report(db: DB, staff: Manager):
    _todo()


@router.get("/{partner_id}")
def detail(partner_id: str, db: DB, staff: Manager):
    _todo()


@router.post("/{partner_id}/roles/{role}/decision", dependencies=[write_limit])
def decide(partner_id: str, role: str, db: DB, staff: Manager):
    _todo()


@router.post("/references/{reference_id}", dependencies=[write_limit])
def reference_outcome(reference_id: str, db: DB, staff: Manager):
    _todo()


@router.post("/temple-authorisations/{temple_id}", dependencies=[write_limit])
def temple_decision(temple_id: str, db: DB, staff: Manager):
    _todo()


@rites_router.get("")
def catalogue(db: DB, staff: Manager):
    _todo()


@rites_router.put("/{rite_key}", dependencies=[write_limit])
def put_rite(rite_key: str, db: DB, staff: Manager):
    _todo()
