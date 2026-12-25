"""Help centre, tickets and legal pages (module J), and the staff side of tickets."""

from datetime import timedelta
from functools import cache
from pathlib import Path
from typing import Annotated, Literal

import yaml
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import delete, select, update

from backend import i18n
from backend.app import cms
from backend.app.config import get_settings
from backend.app.consult.common import iso
from backend.app.db import User, now
from backend.app.deps import DB, Me, require, write_limit
from backend.app.flags import feature
from backend.app.money import billing
from backend.app.notify import notify
from backend.app.security import decrypt, encrypt, limiter, new_id
from backend.app.staff import site
from backend.app.staff.models import Grievance, Ticket, TicketMessage

ROOT = Path(__file__).resolve().parents[3]
Lang = Literal["mr", "hi", "en"]
PageName = Literal["terms", "privacy", "refunds", "astrologer-terms", "disclaimer", "grievance", "contact"]
Category = Literal["account", "payment", "consultation", "report", "privacy", "grievance", "other"]
router = APIRouter(prefix="/api/v1", tags=["J"])
admin = APIRouter(prefix="/api/v1/admin", tags=["J admin"])
Agent = Annotated[User, require("support", "tickets.handle")]
ON = [feature("support")]


@cache
def _content(folder: str, lang: str) -> dict:
    return yaml.safe_load((ROOT / "content" / folder / f"{lang}.yaml").read_text(encoding="utf-8"))


@router.get("/help", dependencies=ON)
def help_centre(db: DB, lang: Lang = "en"):
    return {"items": (cms.live(db, "help", lang) or _content("help", lang))["items"]}


# the legal pages have no flag: they must be readable whatever is switched off
@router.get("/legal/{page}")
def legal(page: PageName, db: DB, lang: Lang = "en"):
    text = _content("legal", lang)
    filled = {"company_name": get_settings().seller_name} | {k: v for k, v in site.values(db).items() if v}
    missing = i18n.t("toBeFilled", lang)
    known = {key: str(filled.get(key) or f"[{missing}]") for key in site.TEXT_KEYS}
    settings = get_settings()
    known |= {"delete_days": i18n.num(settings.account_delete_after_days, lang),
              "guest_days": i18n.num(settings.guest_retention_days, lang),
              "webhook_days": i18n.num(settings.webhook_retention_days, lang)}  # fmt: skip

    def fill(value: str) -> str:
        for key, replacement in known.items():
            value = value.replace("{" + key + "}", replacement)
        return value

    body = cms.live(db, f"legal:{page}", lang) or text["pages"][page]
    return {"page": page, "title": body["title"], "draft": True, "notice": text["draft_notice"],
            "company": known["company_name"],
            "sections": [{"heading": fill(h), "text": fill(t)} for h, t in body["sections"]]}  # fmt: skip


# -- tickets -----------------------------------------------------------------------------------------------


class TicketIn(BaseModel):
    category: Category
    subject: str = Field(min_length=3, max_length=120)
    body: str = Field(min_length=3, max_length=2000)


class MessageIn(BaseModel):
    body: str = Field(min_length=1, max_length=2000)


class StatusIn(BaseModel):
    status: Literal["open", "closed"]


def view(t: Ticket) -> dict:
    return {"id": t.id, "category": t.category, "status": t.status, "subject": decrypt(t.subject_enc),
            "at": iso(t.created_at), "updated_at": iso(t.updated_at)}  # fmt: skip


def messages(db, ticket_id: str) -> list[dict]:
    rows = db.scalars(select(TicketMessage).where(TicketMessage.ticket_id == ticket_id).order_by(TicketMessage.id))
    return [{"from_staff": bool(m.staff_id), "body": decrypt(m.body_enc), "at": iso(m.created_at)} for m in rows]


def open_grievance(db, user_id: str, summary: str, source: str = "app", ticket_id: str = "") -> Grievance:
    values, received = site.values(db), now()
    hours, days = values.get("grievance_ack_hours"), values.get("grievance_resolve_days")
    row = Grievance(id=new_id(), user_id=user_id, ticket_id=ticket_id, source=source, summary_enc=encrypt(summary),
                    received_at=received, ack_by=received + timedelta(hours=hours) if hours else None,
                    resolve_by=received + timedelta(days=days) if days else None)  # fmt: skip
    db.add(row)
    return row


def _add(db, ticket: Ticket, body: str, staff_id: str = "") -> None:
    db.add(TicketMessage(ticket_id=ticket.id, user_id=ticket.user_id, staff_id=staff_id, body_enc=encrypt(body)))
    ticket.updated_at = now()


@router.post("/tickets", status_code=201, dependencies=[*ON, write_limit])
def create_ticket(db: DB, me: Me, body: TicketIn):
    if not limiter.allow(f"ticket:{me.id}", get_settings().tickets_per_day, window=86400):
        raise HTTPException(429, "rateLimited")
    ticket = Ticket(id=new_id(), user_id=me.id, category=body.category, subject_enc=encrypt(body.subject))
    db.add(ticket)
    _add(db, ticket, body.body)
    if body.category in ("grievance", "privacy"):
        open_grievance(db, me.id, body.subject, ticket_id=ticket.id)
    db.commit()
    return view(ticket)


@router.get("/tickets", dependencies=ON)
def my_tickets(db: DB, me: Me):
    rows = db.scalars(select(Ticket).where(Ticket.user_id == me.id).order_by(Ticket.updated_at.desc()).limit(100))
    return {"items": [view(t) for t in rows]}


def _mine(db, me: User, ticket_id: str, lock: bool = False) -> Ticket:
    row = db.get(Ticket, ticket_id, with_for_update=lock, populate_existing=True)
    if row is None or row.user_id != me.id:
        raise HTTPException(404, "not found")
    return row


@router.get("/tickets/{ticket_id}", dependencies=ON)
def my_ticket(ticket_id: str, db: DB, me: Me):
    return view(_mine(db, me, ticket_id)) | {"messages": messages(db, ticket_id)}


@router.post("/tickets/{ticket_id}/messages", status_code=201, dependencies=[*ON, write_limit])
def add_message(ticket_id: str, db: DB, me: Me, body: MessageIn):
    ticket = _mine(db, me, ticket_id, lock=True)
    _add(db, ticket, body.body)
    ticket.status, ticket.closed_at = "open", None
    db.commit()
    return view(ticket) | {"messages": messages(db, ticket_id)}


@admin.get("/tickets")
def tickets(db: DB, staff: Agent, status: str = Query("open", max_length=8)):
    rows = db.scalars(select(Ticket).where(Ticket.status == status).order_by(Ticket.updated_at).limit(100)).all()
    billing.audit(db, staff.id, "tickets_read", status)
    db.commit()
    return {"items": [view(t) | {"user_id": t.user_id} for t in rows]}


def _any(db, ticket_id: str, lock: bool = False) -> Ticket:
    row = db.get(Ticket, ticket_id, with_for_update=lock, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    return row


def _other(db, staff: User, ticket_id: str) -> Ticket:
    row = _any(db, ticket_id, lock=True)
    if row.user_id == staff.id:
        raise HTTPException(403, "notYourself")
    return row


@admin.get("/tickets/{ticket_id}")
def ticket(ticket_id: str, db: DB, staff: Agent):
    row = _any(db, ticket_id)
    billing.audit(db, staff.id, "ticket_read", row.id)
    db.commit()
    return view(row) | {"user_id": row.user_id, "messages": messages(db, ticket_id)}


@admin.post("/tickets/{ticket_id}/messages", status_code=201)
def reply(ticket_id: str, db: DB, staff: Agent, body: MessageIn):
    row = _other(db, staff, ticket_id)
    _add(db, row, body.body, staff.id)
    row.status, row.closed_at = "answered", None
    billing.audit(db, staff.id, "ticket_reply", row.id)
    if db.get(User, row.user_id):
        notify(db, row.user_id, "account", "ticketAnswered", {"ticket_id": row.id})
    db.commit()
    return view(row)


@admin.post("/tickets/{ticket_id}/status")
def set_status(ticket_id: str, db: DB, staff: Agent, body: StatusIn):
    row = _other(db, staff, ticket_id)
    billing.audit(db, staff.id, "ticket_status", row.id, row.status, body.status)
    row.status, row.updated_at = body.status, now()
    row.closed_at = now() if body.status == "closed" else None
    db.commit()
    return view(row)


def close_all_of(db, user_id: str) -> None:
    """The account is being deleted: nobody can answer any more. The caller commits."""
    db.execute(update(Ticket).where(Ticket.user_id == user_id, Ticket.status != "closed")
               .values(status="closed", closed_at=now()))  # fmt: skip


def purge(db, at) -> None:
    """Answered tickets left idle are closed; closed tickets and resolved grievances past retention are deleted."""
    settings = get_settings()
    idle = at - timedelta(days=settings.ticket_idle_days)
    db.execute(update(Ticket).where(Ticket.status == "answered", Ticket.updated_at < idle)
               .values(status="closed", closed_at=at))  # fmt: skip
    old = select(Ticket.id).where(Ticket.closed_at < at - timedelta(days=settings.ticket_retention_days))
    db.execute(delete(TicketMessage).where(TicketMessage.ticket_id.in_(old)))
    db.execute(delete(Ticket).where(Ticket.id.in_(old)))
    db.execute(delete(Grievance).where(
        Grievance.resolved_at < at - timedelta(days=settings.grievance_retention_days)))  # fmt: skip
