"""Wellbeing and safety checks other parts call (PROMPT 17 parts C and E). The matched words are never stored here
and nothing is logged: a customer's match leaves only a quiet period and a mark on the session."""

import re
from dataclasses import dataclass
from datetime import timedelta
from functools import cache
from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.consult import moderation
from backend.app.consult.models import ConsultSession, Message
from backend.app.db import now
from backend.app.flags import enabled
from backend.app.security import decrypt
from backend.app.trust.models import WellbeingHold
from backend.narrator.redact import plain

ROOT = Path(__file__).resolve().parents[3]
LANGS = ("mr", "hi", "en")
OUTSIDE = {"phone", "email", "payment", "link", "contact"}


@dataclass(frozen=True)
class Screen:
    distress: bool = False  # show the wellbeing card
    hold: tuple[str, ...] = ()  # reasons to hold a partner's message: "remedy_selling", "fear"


@cache
def wellbeing_config() -> dict:
    return yaml.safe_load((ROOT / "config" / "wellbeing_phrases.yaml").read_text(encoding="utf-8"))


@cache
def safety_config() -> dict:
    return yaml.safe_load((ROOT / "config" / "safety_phrases.yaml").read_text(encoding="utf-8"))


def normal(text: str) -> str:
    """One spelling for matching: no nukta or invisible characters, the candrabindu as anusvara, single spaces."""
    text = plain(moderation.plain_text(text)).replace("\u0901", "\u0902").replace("\u2019", "'")
    return " ".join(text.lower().split())


def _compile(patterns) -> re.Pattern:
    return re.compile("|".join(f"(?:{plain(p).replace(chr(0x901), chr(0x902))})" for p in patterns), re.I)


@cache
def _lists(name: str) -> re.Pattern:
    if name == "wellbeing":
        distress = yaml.safe_load((moderation.FOLDER / "distress.yaml").read_text(encoding="utf-8"))
        return _compile([*distress, *(p for lang in LANGS for p in wellbeing_config()["phrases"][lang])])
    return _compile([p for lang in LANGS for p in safety_config()[name][lang]])


def is_distress(text: str) -> bool:
    return bool(_lists("wellbeing").search(normal(text)))


def screen_user_text(db: Session, user_id: str, text: str, session_id: str | None = None) -> Screen:
    """Call on every chat message, question box and assistant input of a customer, before using the text. On a match
    it records the quiet period and marks the session; the caller commits."""
    if not enabled(db, "wellbeing_referral") or not is_distress(text):
        return Screen()
    until = now() + timedelta(days=wellbeing_config()["quiet_days"])
    row = db.get(WellbeingHold, user_id)
    if row is None:
        db.add(WellbeingHold(user_id=user_id, quiet_until=until))
    else:
        row.quiet_until = max(row.quiet_until, until)
    if session_id and (session := db.get(ConsultSession, session_id)) and session.user_id == user_id:
        session.wellbeing_at = session.wellbeing_at or now()
    db.flush()
    return Screen(distress=True)


def screen_questions(db: Session, user_id: str, texts: list[str], session_id: str | None = None) -> Screen:
    """The questions typed into a session request or a kundli, screened like any other words of the customer."""
    text = "\n".join(t for t in texts if t)
    return screen_user_text(db, user_id, text, session_id) if text else Screen()


def _customer_asked(db: Session, session_id: str) -> bool:
    rows = db.scalars(select(Message.body_enc).where(Message.session_id == session_id, Message.sender == "user")
                      .order_by(Message.seq.desc()).limit(50))  # fmt: skip
    return any(_lists("customer_asked").search(normal(decrypt(body))) for body in rows)


def screen_partner_text(db: Session, session_id: str, text: str) -> Screen:
    """Call on an astrologer's or purohit's message before it is delivered."""
    # a clause that says nothing need be paid or done is left out before looking for offers and threats
    clauses = re.split(r"[.!?\u0964;,\n]+", normal(text))
    said = ". ".join(c for c in clauses if not _lists("no_need").search(c))
    hold = []
    if _lists("remedy_selling").search(said):
        outside = OUTSIDE & set(moderation.flags(text)) or _lists("outside_app").search(said)
        if outside or not _customer_asked(db, session_id):
            hold.append("remedy_selling")
    if _lists("fear").search(said):
        hold.append("fear")
    return Screen(hold=tuple(hold))


def marketing_quiet(db: Session, user_id: str) -> bool:
    """No marketing message to this user while true."""
    row = db.get(WellbeingHold, user_id)
    return bool(row and row.quiet_until > now())


def remedies_suppressed(db: Session, user_id: str, session_id: str | None = None) -> bool:
    """No puja, gem or paid-remedy suggestion while true."""
    if marketing_quiet(db, user_id):
        return True
    session = db.get(ConsultSession, session_id) if session_id else None
    return bool(session and session.wellbeing_at)
