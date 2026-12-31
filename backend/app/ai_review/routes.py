"""Admin page of the AI check: its settings, what it costs, and what it found."""

import shutil
from datetime import timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select

from backend.app.ai_review import providers, service
from backend.app.ai_review.models import AiReviewSpend
from backend.app.config import get_settings
from backend.app.consult.common import iso
from backend.app.db import User, now
from backend.app.deps import DB, require
from backend.app.flags import feature
from backend.app.money import billing
from backend.app.money.models import ReportOrder
from backend.app.security import decrypt

router = APIRouter(prefix="/api/v1/admin/ai-review", tags=["I"], dependencies=[feature("admin")])
Owner = Annotated[User, require("admin", "flags.edit")]
Auditor = Annotated[User, require("admin", "audit.view")]


@router.get("")
def overview(db: DB, staff: Owner):
    conf = service.settings(db)
    since = now() - timedelta(days=30)
    states = db.execute(
        select(ReportOrder.review_state, func.count(), func.sum(ReportOrder.review_cost_inr))
        .where(ReportOrder.review_state != "", ReportOrder.review_at >= since)
        .group_by(ReportOrder.review_state))  # fmt: skip
    recent = db.scalars(select(ReportOrder).where(ReportOrder.review_state != "")
                        .order_by(ReportOrder.review_at.desc()).limit(50))  # fmt: skip
    return {
        "settings": conf,
        "running": service.ready(conf),
        "key_set": bool(get_settings().anthropic_api_key),
        "cli_found": shutil.which(get_settings().claude_cli_path) is not None,
        "choices": {"mode": service.MODES, "model": providers.MODELS, "effort": providers.EFFORTS,
                    "reports": service.reviewable(billing.catalogue(db))},
        "spent": [{"month": s.month, "cost_inr": round(s.cost_inr, 2)} for s in db.scalars(
            select(AiReviewSpend).order_by(AiReviewSpend.month.desc()).limit(12))],
        "last_30_days": [{"state": state, "reports": count, "cost_inr": round(cost or 0, 2),
                          "average_inr": round((cost or 0) / count, 2)} for state, count, cost in states],
        "items": [_row(o) for o in recent],
    }  # fmt: skip


def _row(order: ReportOrder) -> dict:
    """Counts only: the words are read one report at a time, and that is logged."""
    done = order.review_enc and order.review_state not in service.OPEN
    result = decrypt(order.review_enc) if done else {}
    items = result.get("items", [])
    return {"id": order.id, "report_id": order.report_id, "lang": order.lang, "state": order.review_state,
            "at": iso(order.review_at), "mode": result.get("mode"), "model": result.get("model"),
            "cost_inr": round(order.review_cost_inr, 2), "found": len(items),
            "serious": sum(i["severity"] == "high" for i in items),
            "used": sum(i["outcome"] == "used" for i in items), "reason": result.get("reason", "")}  # fmt: skip


@router.get("/{order_id}")
def one(order_id: str, db: DB, staff: Auditor):
    order = db.get(ReportOrder, order_id)
    if order is None or not order.review_enc or order.review_state in service.OPEN:
        raise HTTPException(404, "not found")
    result = decrypt(order.review_enc)
    billing.audit(db, staff.id, "ai_review_read", order_id)
    db.commit()
    return _row(order) | {"items": result["items"], "scores": result["scores"]}


class SettingsIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Literal["off", "batch", "api", "cli"]
    model: Literal["claude-haiku-5-5", "claude-sonnet-5-6", "claude-opus-5-6"]
    effort: Literal["low", "medium", "high"]
    reports: list[str] = Field(max_length=20)
    monthly_cap_inr: int = Field(ge=0, le=1_000_000)
    report_cap_inr: int = Field(ge=1, le=1000)
    max_wait_minutes: int = Field(ge=10, le=1500)  # a batch may take a day
    use_edits: bool


@router.put("/settings")
def change(db: DB, staff: Owner, body: SettingsIn):
    conf = body.model_dump()
    if set(conf["reports"]) - set(service.reviewable(billing.catalogue(db))):
        raise HTTPException(422, "badSetting")
    if conf["mode"] != "off" and not get_settings().anthropic_api_key:
        raise HTTPException(409, "aiKeyNeeded")
    if conf["mode"] == "cli" and shutil.which(get_settings().claude_cli_path) is None:
        raise HTTPException(409, "aiCliNeeded")
    billing.set_setting(db, staff.id, service.KEY, conf)
    db.commit()
    return {"settings": conf, "running": service.ready(conf)}
