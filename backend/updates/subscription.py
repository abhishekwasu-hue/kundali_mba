"""S4-S6: mandates, notices, sample month, quota, settings, consents, family, deletion. Owner: agent D. Stubs."""

from datetime import datetime

from sqlalchemy.orm import Session


def run_one(db: Session, at: datetime | None = None) -> bool:
    return False


def ask_question(db: Session, user_id: str, text: str, *, profile_id: str | None = None, key: str,
                 channel: str = "app") -> str:  # fmt: skip
    raise NotImplementedError
