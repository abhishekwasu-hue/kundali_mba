"""Ancestors' tithi, family board, baby names.

Route stubs of PROMPT 17: paths and guards are the contract; the part "family and trust" fills the bodies."""

from fastapi import APIRouter, HTTPException

from backend.app.deps import DB, Me, write_limit
from backend.app.flags import feature

router = APIRouter(prefix="/api/v1/family", tags=["P17"])


def _todo():
    raise HTTPException(501, "notBuilt")


@router.get("/ancestors", dependencies=[feature("family_tithi")])
def ancestors(db: DB, me: Me):
    _todo()


@router.post("/ancestors", dependencies=[feature("family_tithi"), write_limit])
def add_ancestor(db: DB, me: Me):
    _todo()


@router.put("/ancestors/{ancestor_id}", dependencies=[feature("family_tithi"), write_limit])
def put_ancestor(ancestor_id: str, db: DB, me: Me):
    _todo()


@router.delete("/ancestors/{ancestor_id}", dependencies=[feature("family_tithi"), write_limit])
def delete_ancestor(ancestor_id: str, db: DB, me: Me):
    _todo()


@router.get("/board", dependencies=[feature("family_board")])
def board(db: DB, me: Me):
    _todo()


@router.get("/calendar", dependencies=[feature("family_board")])
def calendar(db: DB, me: Me):
    _todo()


@router.put("/members/{profile_id}", dependencies=[feature("family_board"), write_limit])
def member_settings(profile_id: str, db: DB, me: Me):
    _todo()


@router.get("/names", dependencies=[feature("baby_names")])
def names(db: DB, me: Me):
    _todo()


@router.get("/names/shortlists", dependencies=[feature("baby_names")])
def shortlists(db: DB, me: Me):
    _todo()


@router.post("/names/shortlists", dependencies=[feature("baby_names"), write_limit])
def save_shortlist(db: DB, me: Me):
    _todo()


@router.delete("/names/shortlists/{shortlist_id}", dependencies=[feature("baby_names"), write_limit])
def delete_shortlist(shortlist_id: str, db: DB, me: Me):
    _todo()


@router.get("/names/shared/{token}", dependencies=[feature("baby_names")])
def shared_shortlist(token: str, db: DB):
    _todo()
