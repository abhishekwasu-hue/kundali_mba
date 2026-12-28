"""Transit alerts: the events ahead for a chart, and the daily job that puts the near ones in the inbox."""

import json
import logging
from datetime import date, datetime, timedelta

from sqlalchemy import or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app import notices
from backend.app.db import AlertState, NotificationSettings, Profile, User, now
from backend.app.flags import enabled
from backend.app.notify import notify
from backend.app.schemas import BirthData
from backend.app.security import decrypt, encrypt
from backend.updates.events import detect as events_of
from engine import BirthInput, compute_chart
from engine.transits import compute_transits

log = logging.getLogger(__name__)
SHOW_DAYS = 90  # the alerts page
NOTICE_DAYS = 3  # how early the inbox is told
SLOW = ("mars", "jupiter", "saturn", "rahu", "ketu")


def upcoming(chart, today: date, days: int, *, detailed: bool = False, topics: tuple[str, ...] = (),
             mercury: bool = False) -> list:  # fmt: skip
    """Changes of the slow planets, Saturn's phases over the Moon and new sub-periods within `days`.

    With `detailed`, the events of the subscription service instead (change order 16, S1): a list of
    backend.updates.contract.Event, with houses, topics and importance for the chosen `topics`."""
    if detailed:
        return events_of(chart, today, days, topics, mercury=mercury)
    until = today + timedelta(days=days)
    transits = compute_transits(chart, today, years_ahead=2)
    events = [
        {"kind": e.kind, "planet": e.planet, "date": e.date.isoformat(), "sign": e.sign, "point": e.point}
        for e in transits.events
        if e.planet in SLOW and today <= e.date <= until
    ]
    events += [
        {"kind": s.kind, "planet": "saturn", "date": s.start.isoformat(), "phase": s.phase}
        for s in transits.saturn_periods
        if today <= s.start <= until
    ]
    if not chart.time_dependent:
        events += [
            {"kind": "mahadasha" if sub.start == maha.start else "antardasha", "planet": sub.lord,
             "date": sub.start.isoformat(), "maha": maha.lord}
            for maha in chart.timeline
            for sub in maha.children
            if today <= sub.start <= until
        ]
    return sorted(events, key=lambda e: (e["date"], e["kind"], e["planet"]))


def _key(event: dict) -> str:
    return "|".join(str(event.get(k, "")) for k in ("date", "kind", "planet", "sign", "point", "phase"))


def _due(db: Session, today: date) -> Profile | None:
    """A profile not yet looked at today: the user's own, the horoscope one and those marked for a daily one."""
    query = (
        select(Profile)
        .join(User, User.id == Profile.user_id)
        .outerjoin(AlertState, AlertState.profile_id == Profile.id)
        .where(
            or_(Profile.relation == "self", Profile.daily_horoscope, User.horoscope_profile_id == Profile.id),
            or_(AlertState.profile_id.is_(None), AlertState.checked_on < today),
        )
        .limit(1)
    )
    return db.scalars(query).first()


def _claim(db: Session, profile_id: str, user_id: str, today: date) -> bool:
    """Mark the profile as looked at today before any work, so that only one worker sends its alerts."""
    if db.get(AlertState, profile_id) is None:
        db.add(AlertState(profile_id=profile_id, user_id=user_id, checked_on=today, sent_enc=encrypt([])))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return False
        return True
    taken = db.execute(
        update(AlertState)
        .where(AlertState.profile_id == profile_id, AlertState.checked_on < today)
        .values(checked_on=today)
    ).rowcount
    db.commit()
    return taken == 1


def run_one(db: Session, at: datetime | None = None) -> bool:
    """Look at one profile. Returns False when there is none left for today."""
    if not enabled(db, "alerts"):
        return False
    current = at or now()
    today = (current + timedelta(minutes=330)).date()
    profile = _due(db, today)
    if profile is None:
        return False
    profile_id, user_id, data_enc = profile.id, profile.user_id, profile.data_enc
    if not _claim(db, profile_id, user_id, today):
        return True
    user = db.get(User, user_id)
    settings = db.get(NotificationSettings, user_id)
    events: list[dict] = []
    try:
        wanted = (json.loads(settings.categories) if settings else {}).get("alerts", True)
        if wanted and user.delete_after is None and notices.active(db, user, "storage"):
            chart = compute_chart(BirthInput(**BirthData(**decrypt(data_enc)["birth"]).model_dump()))
            events = upcoming(chart, today, NOTICE_DAYS)
    except Exception as error:  # one bad profile must not stop the others
        log.warning("alerts failed for one profile: %s", type(error).__name__)
    # the profile may have been edited or deleted meanwhile: its row is then gone and nothing is sent
    state = db.get(AlertState, profile_id, populate_existing=True)
    if state is None:
        return True
    try:
        sent = set(decrypt(state.sent_enc))
    except Exception as error:
        log.warning("alert history could not be read: %s", type(error).__name__)
        sent = set()
    for event in events:
        if _key(event) not in sent:
            notify(db, user_id, "alerts", "transitAlert", {"profile_id": profile_id, **event})
            sent.add(_key(event))
    state.sent_enc = encrypt(sorted(k for k in sent if k[:10] >= today.isoformat()))
    db.commit()
    return True
