"""S3: providers, queue, fallback, limits, webhooks. Owner: agent C. Stubs until built."""

from datetime import datetime

from sqlalchemy.orm import Session


def enqueue(db: Session, message_id: str, at: datetime | None = None) -> list[str]:
    return []


def run_one(db: Session, at: datetime | None = None) -> bool:
    return False


def service_notice(db: Session, user_id: str, code: str, params: dict, category: str) -> None:
    from backend.app.notify import notify

    notify(db, user_id, category, code, params)
