"""What other parts ask of bookings (contract: plan.md). Part "booking and money" implements them."""

from sqlalchemy.orm import Session

from backend.app.db import User


def bookings_of_partner(db: Session, partner_id: str) -> list[dict]:
    """For the partner dashboard: newest first, {id, kind, rite_key, mode, status, start_at, dakshina_paise,
    commission_bps, accept_by}; address and phone only once accepted."""
    return []


def earnings_of_partner(db: Session, partner_id: str) -> dict:
    """{outstanding_paise, paid_paise, payouts: [...]} of rite and in-person bookings."""
    return {"outstanding_paise": 0, "paid_paise": 0, "payouts": []}


def busy_partner_ids(db: Session, start_at, end_at) -> set[str]:
    """Service partners already booked in [start_at, end_at) (UTC), for matching and the marketplace."""
    return set()


def delete_blocker(db: Session, user: User) -> str | None:
    """A message code while the account (customer or partner) has an open booking or money owed."""
    return None
