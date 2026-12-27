"""Wellbeing and safety checks other parts call. Part "family and trust" implements them; until then nothing is
matched and nothing is held."""

from dataclasses import dataclass

from sqlalchemy.orm import Session


@dataclass(frozen=True)
class Screen:
    distress: bool = False  # show the wellbeing card
    hold: tuple[str, ...] = ()  # reasons to hold a partner's message: "remedy_selling", "fear"


def screen_user_text(db: Session, user_id: str, text: str, session_id: str | None = None) -> Screen:
    """Call on every chat message, question box and assistant input of a customer, before using the text. On a match
    it records the quiet period and marks the session; the caller commits."""
    return Screen()


def screen_partner_text(db: Session, session_id: str, text: str) -> Screen:
    """Call on an astrologer's or purohit's message before it is delivered."""
    return Screen()


def remedies_suppressed(db: Session, user_id: str, session_id: str | None = None) -> bool:
    """No puja, gem or paid-remedy suggestion while true."""
    return False


def marketing_quiet(db: Session, user_id: str) -> bool:
    """No marketing message to this user while true."""
    return False
