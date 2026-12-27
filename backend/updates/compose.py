"""S2: composition, merge and cap, digest, birthday PDF, review gate. Owner: agent B. Stubs until built."""

from datetime import datetime

from sqlalchemy.orm import Session


def run_one(db: Session, at: datetime | None = None) -> bool:
    """Register templates, then plan one eligible profile for today: store UpdateMessage rows and call
    contract.enqueue for those due. False when nothing is left."""
    return False


def templates() -> list[dict]:
    """[{"id", "lang", "body", "hash"}] of every message template, for registration and the admin's review screen."""
    return []


def pdf_of(message) -> bytes:
    """The PDF of a birthday message (contract.Message with pdf=True)."""
    raise NotImplementedError
