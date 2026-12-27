"""The partner's own side: /join, shared identity, roles, purohit details, dashboard.

Route stubs of PROMPT 17: paths and guards are the contract; the part "partners" fills the bodies."""

from fastapi import APIRouter, HTTPException

from backend.app.deps import DB, Me, write_limit
from backend.app.flags import feature

router = APIRouter(prefix="/api/v1/partners", tags=["P17"])


def _todo():
    raise HTTPException(501, "notBuilt")


@router.get("/join-info", dependencies=[feature("partner_signup")])
def join_info(db: DB):
    _todo()


@router.get("/me", dependencies=[feature("partner_signup")])
def my_partner(db: DB, me: Me):
    _todo()


@router.put("/me", dependencies=[feature("partner_signup"), write_limit])
def save_identity(db: DB, me: Me):
    _todo()


@router.post("/me/roles/{role}", dependencies=[feature("partner_signup"), write_limit])
def add_role(role: str, db: DB, me: Me):
    _todo()


@router.put("/me/rites", dependencies=[feature("partner_signup"), write_limit])
def put_rites(db: DB, me: Me):
    _todo()


@router.put("/me/areas/{role}", dependencies=[feature("partner_signup"), write_limit])
def put_areas(role: str, db: DB, me: Me):
    _todo()


@router.put("/me/hours", dependencies=[feature("partner_signup"), write_limit])
def put_hours(db: DB, me: Me):
    _todo()


@router.put("/me/references", dependencies=[feature("partner_signup"), write_limit])
def put_references(db: DB, me: Me):
    _todo()


@router.post("/me/temple-authorisations", dependencies=[feature("partner_signup"), write_limit])
def add_temple(db: DB, me: Me):
    _todo()


@router.get("/me/dashboard", dependencies=[feature("partner_signup")])
def dashboard(db: DB, me: Me):
    _todo()
