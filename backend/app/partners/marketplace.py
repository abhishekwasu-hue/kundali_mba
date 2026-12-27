"""Rites catalogue and service partners near me.

Route stubs of PROMPT 17: paths and guards are the contract; the part "partners" fills the bodies."""

from fastapi import APIRouter, HTTPException

from backend.app.deps import DB
from backend.app.flags import feature

router = APIRouter(prefix="/api/v1", tags=["P17"])


def _todo():
    raise HTTPException(501, "notBuilt")


@router.get("/rites")
def rites(db: DB):
    _todo()


@router.get("/marketplace", dependencies=[feature("area_marketplace")])
def search(db: DB):
    _todo()


@router.get("/marketplace/{partner_id}", dependencies=[feature("area_marketplace")])
def profile(partner_id: str, db: DB):
    _todo()
