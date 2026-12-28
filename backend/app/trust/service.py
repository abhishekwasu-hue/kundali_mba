"""Wellbeing card, safety note, prediction diary and the staff review lists (PROMPT 17 parts C, D, E)."""

import logging
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend import i18n
from backend.app.consult.models import Astrologer, ConsultSession
from backend.app.db import User
from backend.app.flags import enabled
from backend.app.notify import notify
from backend.app.partners.marketplace import listed_partners
from backend.app.security import decrypt
from backend.app.trust import guard
from backend.app.trust.models import Prediction
from backend.updates.contract import has_consent, reminder_delivery, reminders_capped

log = logging.getLogger(__name__)
DIARY_BATCH = 500


def wellbeing_card(db: Session, user_id: str, session_id: str | None, lang: str) -> dict:
    """The card for the customer; for the astrologer of the session only the note to reply with care."""
    config = guard.wellbeing_config()
    partner = config.get("counsellor_partner_id") or ""
    # offered only while the profile it leads to can be opened
    if not (enabled(db, "area_marketplace") and partner in {p.id for p in listed_partners(db)}):
        partner = ""
    out = {"show": False, "title": i18n.t("p17CareTitle", lang), "text": i18n.t("p17CareText", lang),
           "helpline": config["helpline"], "emergency": config["emergency"],
           "counsellor": {"partner_id": partner} if partner else None, "astrologer_note": None}  # fmt: skip
    session = db.get(ConsultSession, session_id) if session_id else None
    if session and session.user_id != user_id:
        mine = db.scalar(select(Astrologer.user_id).where(Astrologer.id == session.astrologer_id))
        if mine == user_id and session.wellbeing_at:
            out["astrologer_note"] = i18n.t("p17CareAstrologer", lang)
        return out
    out["show"] = guard.marketing_quiet(db, user_id) or bool(session and session.wellbeing_at)
    return out


def safety_note(db: Session, user_id: str, lang: str) -> dict:
    """Shown until the customer's first session is over."""
    done = db.scalar(select(func.count()).select_from(ConsultSession).where(
        ConsultSession.user_id == user_id, ConsultSession.ended_at.is_not(None),
        ConsultSession.started_at.is_not(None)))  # fmt: skip
    return {"show": not done, "text": i18n.t("p17SafetyNote", lang)}


def prediction_view(row: Prediction, today: date) -> dict:
    data = decrypt(row.data_enc)
    return {"id": row.id, "source": row.source, "topic": row.topic, "text": data["text"],
            "note": data.get("note", ""), "window_from": row.window_from.isoformat(),
            "window_to": row.window_to.isoformat(), "profile_id": row.profile_id, "outcome": row.outcome or None,
            "due": not row.outcome and row.window_to < today, "aggregate_opt_in": row.aggregate_opt_in,
            "created_at": row.created_at.isoformat() + "Z"}  # fmt: skip


def app_record(rows: list[Prediction]) -> dict:
    """How this app's guidance worked for this user; nothing across users is computed."""
    mine = [r.outcome or "open" for r in rows if r.source == "app"]
    return {key: mine.count(key) for key in ("yes", "partly", "no", "open")}


def run_diary_reminders(db: Session, at: datetime) -> int:
    """One "did it happen?" per prediction, the day after its window ends (IST). `at`: UTC without tzinfo."""
    if not enabled(db, "prediction_diary"):
        return 0
    today = (at + timedelta(minutes=330)).date()
    query = (select(Prediction.id).where(Prediction.window_to < today, Prediction.outcome == "",
                                         Prediction.reminded_at.is_(None))
             .order_by(Prediction.id).limit(DIARY_BATCH))  # fmt: skip
    sent, last = 0, ""
    # every due row is looked at, a batch at a time: rows that must wait never hold back the ones after them
    while batch := db.scalars(query.where(Prediction.id > last)).all():
        last = batch[-1]
        for key in batch:
            try:
                row = db.get(Prediction, key)
                user = db.get(User, row.user_id)
                if user is None or user.delete_after is not None or not has_consent(db, user.id, "storage"):
                    continue
                if reminders_capped(db, user.id, row.profile_id, at):  # asked again on a later run
                    continue
                row.reminded_at = at
                copies, push = reminder_delivery(db, user.id)
                notify(db, row.user_id, "alerts", "predictionDue", {"prediction_id": row.id}, copies=copies,
                       push=push)  # fmt: skip
                db.commit()
                sent += 1
            except Exception as error:
                db.rollback()
                log.warning("a diary reminder failed: %s", type(error).__name__)
    return sent


def review_list(name: str) -> dict | None:
    if name == "wellbeing":
        config = guard.wellbeing_config()
        items = [{"lang": lang, "pattern": p} for lang, listed in config["phrases"].items() for p in listed]
        return {"name": name, "reviewed_by": config["reviewed_by"], "file": "config/wellbeing_phrases.yaml",
                "items": items}  # fmt: skip
    if name == "safety":
        config = guard.safety_config()
        items = [{"list": kind, "lang": lang, "pattern": p}
                 for kind, langs in config.items() if isinstance(langs, dict)
                 for lang, listed in langs.items() for p in listed]  # fmt: skip
        return {"name": name, "reviewed_by": config["reviewed_by"], "file": "config/safety_phrases.yaml",
                "items": items}  # fmt: skip
    if name == "names":
        from backend.app.family.names import data

        return {"name": name, "reviewed_by": data()["reviewed_by"], "file": "data/names/names.yaml",
                "items": data()["names"]}  # fmt: skip
    if name == "rites":
        from backend.app.partners.config import rites_file

        return {"name": name, "reviewed_by": "", "file": "config/rites.yaml",
                "items": [{"key": k, **v} for k, v in rites_file().items()]}  # fmt: skip
    return None
