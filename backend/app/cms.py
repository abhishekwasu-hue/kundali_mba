"""Edited help, learn and legal text over the files in content/, and the banners shown in the app. Calculated
astrology text (content/interpretations, content/free, content/questions) cannot be edited here."""

import json
from typing import Literal

from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db import now
from backend.app.deps import DB
from backend.app.flags import feature
from backend.app.staff.models import Banner, ContentVersion

router = APIRouter(prefix="/api/v1", tags=["content"])


def live(db: Session, key: str, lang: str) -> dict | None:
    """The published edit of a page, or None when the file's text stands."""
    row = db.scalars(
        select(ContentVersion)
        .where(ContentVersion.key == key, ContentVersion.lang == lang, ContentVersion.version > 0)
        .order_by(ContentVersion.version.desc()).limit(1)
    ).first()  # fmt: skip
    return json.loads(row.body) if row and row.status == "published" else None


@router.get("/banners", dependencies=[feature("banners")])
def banners(db: DB, lang: Literal["mr", "hi", "en"] = "en"):
    at = now()
    rows = db.scalars(
        select(Banner).where(Banner.lang == lang, Banner.active, Banner.starts_at <= at, Banner.ends_at > at)
        .order_by(Banner.starts_at.desc(), Banner.id).limit(3)
    )  # fmt: skip
    return {"items": [{"id": b.id, "title": b.title, "body": b.body, "link": b.link} for b in rows]}
