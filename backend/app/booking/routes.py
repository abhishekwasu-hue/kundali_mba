"""Purohit and in-person bookings, for the customer and the partner.

Route stubs of PROMPT 17: paths and guards are the contract; the part "booking and money" fills the bodies."""

from typing import Annotated

from fastapi import APIRouter, HTTPException

from backend.app.db import User
from backend.app.deps import DB, Me, require, write_limit
from backend.app.flags import feature

router = APIRouter(prefix="/api/v1/bookings", tags=["P17"])
intro_router = APIRouter(prefix="/api/v1/intro", tags=["P17"])
admin = APIRouter(prefix="/api/v1/admin/bookings", tags=["P17"])
Manager = Annotated[User, require("admin", "store.manage")]
Finance = Annotated[User, require("finance", "money.refund")]


def _todo():
    raise HTTPException(501, "notBuilt")


@router.get("/dates", dependencies=[feature("purohit_booking")])
def dates(db: DB, me: Me):
    _todo()


@router.get("/matches", dependencies=[feature("purohit_booking")])
def matches(db: DB, me: Me):
    _todo()


@router.post("", dependencies=[feature("purohit_booking"), write_limit])
def book(db: DB, me: Me):
    _todo()


@router.get("")
def my_bookings(db: DB, me: Me):
    _todo()


@router.get("/{booking_id}")
def booking(booking_id: str, db: DB, me: Me):
    _todo()


@router.post("/{booking_id}/accept", dependencies=[write_limit])
def accept(booking_id: str, db: DB, me: Me):
    _todo()


@router.post("/{booking_id}/decline", dependencies=[write_limit])
def decline(booking_id: str, db: DB, me: Me):
    _todo()


@router.post("/{booking_id}/done", dependencies=[write_limit])
def done(booking_id: str, db: DB, me: Me):
    _todo()


@router.post("/{booking_id}/proof", dependencies=[write_limit])
def proof(booking_id: str, db: DB, me: Me):
    _todo()


@router.post("/{booking_id}/confirm", dependencies=[write_limit])
def confirm(booking_id: str, db: DB, me: Me):
    _todo()


@router.post("/{booking_id}/cancel", dependencies=[write_limit])
def cancel(booking_id: str, db: DB, me: Me):
    _todo()


@router.post("/{booking_id}/rating", dependencies=[write_limit])
def rate(booking_id: str, db: DB, me: Me):
    _todo()


@intro_router.get("")
def intro_left(db: DB, me: Me):
    _todo()


@admin.get("")
def monitor(db: DB, staff: Manager):
    _todo()


@admin.post("/{booking_id}/refund", dependencies=[write_limit])
def refund(booking_id: str, db: DB, staff: Finance):
    _todo()
