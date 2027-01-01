"""Ancestors' tithi, the family board and its reminders (PROMPT 17 B1, B2).

The board holds no health or relationship text: names, periods, Saturn's passage, the next vrat and birthday only.
A member other than the account holder appears with details only after their own consent (PROMPT 16 S6)."""

import calendar as civil
import logging
from datetime import UTC, date, datetime, time, timedelta
from functools import lru_cache
from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend import i18n
from backend.app.db import Profile, User
from backend.app.family.models import Ancestor, FamilyPreference, FamilyReminder
from backend.app.flags import enabled
from backend.app.free import engine_call
from backend.app.notify import notify
from backend.app.schemas import BirthData
from backend.app.security import decrypt
from backend.app.service import birth_input
from backend.app.trust import guard
from backend.i18n.inflect import fill_known
from backend.updates.contract import has_consent, preferences, reminder_delivery, reminders_capped
from backend.updates.models import ProfileMember
from engine import compute_chart, shraddha
from engine.daily import _zone
from engine.festivals import FESTIVALS, VRATS, festival_calendar
from engine.lunar import MONTHS
from engine.transits import compute_transits

log = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
UNIX_JD = 2440587.5


@lru_cache(maxsize=1)
def config() -> dict:
    return yaml.safe_load((ROOT / "config" / "family.yaml").read_text(encoding="utf-8"))


@lru_cache(maxsize=3)
def _festival_names(lang: str) -> dict[str, str]:
    data = yaml.safe_load((ROOT / "content" / "free" / f"{lang}_texts.yaml").read_text(encoding="utf-8"))
    return data["festivals"]["name"]


def festival_name(key: str, lang: str) -> str:
    return _festival_names(lang).get(key, key)


def month_label(month: int, lang: str) -> str:
    return i18n.t(f"p17Month_{MONTHS[month]}", lang)


def rite(kind: str) -> str:
    return config()["rites"][kind]


def booking_link(db: Session, user_id: str, kind: str) -> str | None:
    """The rite to book a purohit for, or None: booking is off, or nothing paid may be suggested now."""
    if not enabled(db, "purohit_booking") or guard.remedies_suppressed(db, user_id):
        return None
    return rite(kind)


def local_today(city: dict, at: datetime) -> date:
    """`at` is UTC without tzinfo."""
    zone = _zone(at.date(), city["latitude"], city["longitude"], city.get("utc_offset_minutes"))[1]
    return at.replace(tzinfo=UTC).astimezone(zone).date()


def _days(city: dict) -> shraddha._Days:
    return shraddha.days_of(city["latitude"], city["longitude"], city.get("utc_offset_minutes"))


@lru_cache(maxsize=4096)
def _observance(number: int, month: int, after: date, latitude: float, longitude: float, offset: int | None,
                moment: str = "aparahna", death: date | None = None,
                died_adhik: bool = False) -> shraddha.Observance:  # fmt: skip
    days = shraddha.days_of(latitude, longitude, offset)
    return shraddha.next_observance(number, month, after, days, moment, death=death, died_adhik=died_adhik)


def observance(number: int, month: int, after: date, city: dict, moment: str = "aparahna",
               death: date | None = None, died_adhik: bool = False):  # fmt: skip
    return engine_call(lambda: _observance(number, month, after, city["latitude"], city["longitude"],
                                           city.get("utc_offset_minutes"), moment, death, died_adhik))  # fmt: skip


# -- ancestors -------------------------------------------------------------------------------------------------------


def _death_tithi(death: dict):
    day = date.fromisoformat(death["date"])
    clock = time.fromisoformat(death.get("time") or "12:00")
    jd = _days(death["place"]).midnight(day) + (clock.hour * 60 + clock.minute) / 1440
    return engine_call(lambda: shraddha.tithi_at(jd))


def observed_tithi(data: dict) -> tuple[int, int, str] | None:
    """(tithi 1..30, amanta month, note flag) of what is remembered; None when the tithi is not known."""
    if given := data.get("tithi"):
        number = given["tithi"] + (15 if given["paksha"] == "krishna" else 0)
        month = shraddha.amanta_month(MONTHS.index(given["month"]), number, data["month_system"])
        return number, month, ""
    if death := data.get("death"):
        found = _death_tithi(death)
        return found.number, found.month, "" if death.get("time") else "time_unknown"
    return None


def death_day(data: dict) -> date | None:
    value = (data.get("death") or {}).get("date") or data.get("death_date")
    return date.fromisoformat(value) if value else None


def _occurrence(found: shraddha.Observance, extra: list[str], lang: str) -> dict:
    flags = [*found.flags, *filter(None, extra)]
    return {"date": found.date.isoformat(), "candidates": [d.isoformat() for d in found.candidates],
            "notes": [i18n.t(f"p17Note_{f}", lang) for f in flags], "flags": flags}  # fmt: skip


def occurrences(data: dict, today: date, city: dict | None = None) -> dict[str, shraddha.Observance | None]:
    """The next annual day, Pitru Paksha day and Sarva Pitru Amavasya on or after `today`. The Pitru Paksha days are
    offered from the first anniversary on; Sarva Pitru when the tithi is not known."""
    city = city or data["city"]
    tithi, died = observed_tithi(data), death_day(data)
    out: dict[str, shraddha.Observance | None] = {"next": None, "pitru_paksha": None, "sarva_pitru": None}
    start = today
    # a tithi typed in by name does not tell an adhik month
    died_adhik = bool(not data.get("tithi") and data.get("death") and _death_tithi(data["death"]).adhik)
    kept = {"death": died, "died_adhik": died_adhik}
    if tithi:
        number, month, _ = tithi
        after = max(today, died + timedelta(days=200)) if died else today  # the first one is about a year later
        out["next"] = observance(number, month, after, city, **kept)
    if died:
        number, month = (tithi[0], tithi[1]) if tithi else (None, None)
        first = observance(number, month, died + timedelta(days=200), city, **kept).date if tithi \
            else died + timedelta(days=354)
        start = max(today, first)
    key = "pitru_paksha" if tithi else "sarva_pitru"
    number = shraddha.pitru_paksha_tithi(tithi[0]) if tithi else shraddha.AMAVASYA
    out[key] = observance(number, shraddha.BHADRAPADA, start, city)
    return out


def ancestor_view(db: Session, user_id: str, row: Ancestor, lang: str, at: datetime) -> dict:
    data = decrypt(row.data_enc)
    today = local_today(data["city"], at)
    tithi = observed_tithi(data)
    observed = None
    if tithi:
        number, month, _ = tithi
        shown = month
        if data["month_system"] == "purnimanta" and number > 15:
            shown = (month + 1) % 12
        observed = {"tithi": number, "paksha": "krishna" if number > 15 else "shukla", "month": MONTHS[shown],
                    "month_name": month_label(shown, lang),
                    "tithi_name": i18n.name("tithis", number, lang)}  # fmt: skip
    extra = {"next": [tithi[2]], "pitru_paksha": [tithi[2]], "sarva_pitru": []} if tithi else {}
    if tithi and tithi[0] % 15 in (0, 14) and tithi[0] != shraddha.AMAVASYA:
        extra["pitru_paksha"].append("sarva_pitru_tithi")
    found = occurrences(data, today)
    return {"id": row.id, **{k: data.get(k) for k in ("name", "relation", "month_system", "city", "death", "tithi",
                                                      "death_date", "remind")},
            "observed": observed,
            **{k: _occurrence(v, extra.get(k, []), lang) if v else None for k, v in found.items()},
            "book": {"rite_key": booking_link(db, user_id, "shraddha")}}  # fmt: skip


# -- family board ----------------------------------------------------------------------------------------------------


def consented(db: Session, profile: Profile) -> bool:
    """The holder's own profile, or a member who gave their own consent (a minor: the parent's)."""
    if profile.relation == "self":  # one profile of an account can be its holder; a second needs consent
        first = db.scalar(select(Profile.id).where(Profile.user_id == profile.user_id, Profile.relation == "self")
                          .order_by(Profile.created_at, Profile.id).limit(1))  # fmt: skip
        if profile.id == first:
            return True
    member = db.get(ProfileMember, profile.id)
    if member is None or member.user_id != profile.user_id or member.status != "active":
        return False
    return bool(member.parent_consent_at if member.is_minor else member.consented_at)


def profiles_of(db: Session, user_id: str) -> list[Profile]:
    query = select(Profile).where(Profile.user_id == user_id).order_by(Profile.created_at, Profile.id)
    return list(db.scalars(query.limit(12)))


def settings_of(db: Session, profile: Profile, birth: dict) -> dict:
    row = db.get(FamilyPreference, profile.id)
    stored = decrypt(row.data_enc) if row else {}
    born = {"place_name": birth.get("place_name", ""), "latitude": birth["latitude"],
            "longitude": birth["longitude"], "utc_offset_minutes": None}  # fmt: skip
    return {"city": stored.get("city") or born, "vrats": stored.get("vrats", []),
            "festivals": stored.get("festivals", []), "tithi_birthday": stored.get("tithi_birthday", True),
            "remind": stored.get("remind", False)}  # fmt: skip


@lru_cache(maxsize=256)
def _calendar(year: int, latitude: float, longitude: float, offset: int | None, tradition: str, system: str) -> tuple:
    found = festival_calendar(year, latitude, longitude, tradition, system, offset)
    return tuple((f.date, f.id, f.kind) for f in found.festivals)


def chosen_days(settings: dict, year: int, lang: str) -> list[tuple[date, str, str]]:
    """(date, id, kind) of the member's chosen vrats and festivals of a civil year, for their own city."""
    wanted = {*settings["vrats"], *settings["festivals"]}
    if not wanted:
        return []
    city = settings["city"]
    tradition = "hi" if lang == "hi" else "mr"
    found = engine_call(lambda: _calendar(year, city["latitude"], city["longitude"], city.get("utc_offset_minutes"),
                                          tradition, config()["month_system"]))  # fmt: skip
    return [f for f in found if f[1] in wanted]


def chart_of(birth: dict):
    return engine_call(lambda: compute_chart(birth_input(BirthData(**birth))))


def janma_tithi(birth: dict) -> tuple[int, int] | None:
    """(tithi, amanta month) of the birth; None when an unknown birth time leaves it in doubt."""
    chart = chart_of(birth)
    found = engine_call(lambda: shraddha.tithi_at(chart.time.jd_ut))
    if chart.time_dependent:
        around = {engine_call(lambda j=j: shraddha.tithi_at(j)).number
                  for j in (chart.time.jd_ut - 0.49, chart.time.jd_ut + 0.49)}  # fmt: skip
        if around != {found.number}:
            return None
    return found.number, found.month


def next_birthday(birth: dict, city: dict, today: date) -> date | None:
    tithi = janma_tithi(birth)
    return observance(*tithi, today, city, "sunrise").date if tithi else None


def periods(chart, today: date) -> tuple[dict | None, date | None, str | None]:
    """The running maha, antar and pratyantar periods, and the next antar (or maha) change with its lord."""
    if chart.time_dependent:
        return None, None, None
    running, antars = {}, []
    for maha in chart.timeline:
        for antar in maha.children:
            antars.append((antar.start, antar.lord))
            if antar.start <= today < antar.end:
                running = {"maha": maha, "antar": antar}
                running["pratyantar"] = next((p for p in antar.children if p.start <= today < p.end), None)
    coming = min((a for a in antars if a[0] > today), default=(None, None))
    return running or None, coming[0], coming[1]


def card(db: Session, profile: Profile, lang: str, at: datetime) -> dict:
    data = decrypt(profile.data_enc)
    out = {"profile_id": profile.id, "name": data["name"], "relation": profile.relation, "consent": "needed",
           "report": None, "dasha": None, "saturn": None, "next_change": None, "next_vrat": None,
           "next_birthday": None, "settings": None}  # fmt: skip
    if not consented(db, profile):
        return out
    settings = settings_of(db, profile, data["birth"])
    today = local_today(settings["city"], at)
    chart = chart_of(data["birth"])
    running, change, lord = periods(chart, today)
    if running:
        out["dasha"] = {level: {"lord": p.lord, "name": i18n.planet(p.lord, lang), "start": p.start.isoformat(),
                                "end": p.end.isoformat()} if p else None for level, p in running.items()}  # fmt: skip
    transits = engine_call(lambda: compute_transits(chart, today, years_ahead=8))
    saturn = next((s for s in transits.saturn_periods if s.end >= today), None)
    if saturn:
        out["saturn"] = {"kind": saturn.kind, "label": i18n.t(f"p17Saturn_{saturn.kind}", lang),
                         "current": saturn.current, "start": saturn.start.isoformat(),
                         "end": saturn.end.isoformat()}  # fmt: skip
    changes = []
    if change:
        changes.append((change, fill_known(i18n.t("p17DashaChange", lang), lang, planet=i18n.planet(lord, lang))))
    if saturn:
        day = saturn.end if saturn.current else saturn.start
        changes.append((day, i18n.t(f"p17Saturn_{saturn.kind}", lang)))
    if changes:
        day, label = min(changes)
        out["next_change"] = {"date": day.isoformat(), "label": label}
    coming = sorted(d for year in (today.year, today.year + 1) for d in chosen_days(settings, year, lang)
                    if d[0] >= today)  # fmt: skip
    if coming:
        day, key, _ = coming[0]
        out["next_vrat"] = {"date": day.isoformat(), "id": key, "label": festival_name(key, lang)}
    if settings["tithi_birthday"] and (day := next_birthday(data["birth"], settings["city"], today)):
        out["next_birthday"] = {"date": day.isoformat(), "label": i18n.t("p17TithiBirthday", lang)}
    return out | {"consent": "ok", "report": {"profile_id": profile.id}, "settings": settings}


def choices(lang: str) -> dict:
    def listed(rules):
        return [{"id": i, "label": festival_name(i, lang)} for i in dict.fromkeys(r.id for r in rules)]

    return {"vrats": listed(VRATS), "festivals": listed(FESTIVALS)}


def month_view(db: Session, user_id: str, year: int, month: int, lang: str) -> list[dict]:
    first, last = date(year, month, 1), date(year, month, civil.monthrange(year, month)[1])
    out = []

    def add(day, profile_id, name, kind, key, label):
        if day and first <= day <= last:
            out.append({"date": day.isoformat(), "profile_id": profile_id, "name": name, "kind": kind, "id": key,
                        "label": label})  # fmt: skip

    for profile in profiles_of(db, user_id):
        if not consented(db, profile):
            continue
        data = decrypt(profile.data_enc)
        settings = settings_of(db, profile, data["birth"])
        for day, key, kind in chosen_days(settings, year, lang):
            add(day, profile.id, data["name"], kind, key, festival_name(key, lang))
        if settings["tithi_birthday"]:
            day = next_birthday(data["birth"], settings["city"], first)
            add(day, profile.id, data["name"], "tithi_birthday", "tithi_birthday", i18n.t("p17TithiBirthday", lang))
        _, change, lord = periods(chart_of(data["birth"]), first - timedelta(days=1))
        if change:
            label = fill_known(i18n.t("p17DashaChange", lang), lang, planet=i18n.planet(lord, lang))
            add(change, profile.id, data["name"], "dasha", lord, label)
    if enabled(db, "family_tithi"):
        for row in db.scalars(select(Ancestor).where(Ancestor.user_id == user_id)):
            data = decrypt(row.data_enc)
            found = occurrences(data, first)
            for key, value in found.items():
                if value:
                    add(value.date, None, data["name"], "shraddha", row.id, i18n.t(f"p17Shraddha_{key}", lang))
    return sorted(out, key=lambda e: (e["date"], e["name"], e["kind"], e["id"]))


# -- reminders (worker) ----------------------------------------------------------------------------------------------


def _due(today: date, day: date) -> int | None:
    """The reminder that is due: the nearest configured number of days not yet passed (a missed run catches up)."""
    left = (day - today).days
    return min((n for n in config()["reminder_days_before"] if 0 < left <= n), default=None)


def _once(db: Session, user_id: str, subject: str, kind: str, day: date) -> bool:
    key = (user_id, subject, kind, day)
    if db.get(FamilyReminder, key):
        return False
    db.add(FamilyReminder(user_id=user_id, subject_id=subject, kind=kind, on_date=day))
    db.flush()
    return True


def _shraddha_reminders(db: Session, row: Ancestor, at: datetime) -> int:
    data = decrypt(row.data_enc)
    # outside the monthly limit (B953), but not sent while updates are paused; a later run catches up
    if not data.get("remind", True) or preferences(db, row.user_id).paused(at):
        return 0
    today = local_today(data["city"], at)
    sent = 0
    for key, found in occurrences(data, today + timedelta(days=1)).items():
        days = _due(today, found.date) if found else None
        if days is None or not _once(db, row.user_id, row.id, f"shraddha:{days}", found.date):
            continue
        code = "sarvaPitruReminder" if key == "sarva_pitru" else "shraddhaReminder"
        copies, push = reminder_delivery(db, row.user_id)
        notify(db, row.user_id, "alerts", code, {"on": found.date.isoformat(), "days": (found.date - today).days,
                                                 "ancestor_id": row.id,
                                                 "rite_key": booking_link(db, row.user_id, "shraddha")},
               copies=copies, push=push)  # fmt: skip
        sent += 1
    return sent


def _member_reminders(db: Session, row: FamilyPreference, at: datetime) -> int:
    profile = db.get(Profile, row.profile_id)
    if profile is None or profile.user_id != row.user_id or not consented(db, profile):
        return 0
    data = decrypt(profile.data_enc)
    settings = settings_of(db, profile, data["birth"])
    if not settings["remind"]:
        return 0
    today = local_today(settings["city"], at)
    user = db.get(User, row.user_id)
    lang = (user.lang if user else None) or "mr"
    coming = [(d, key) for year in (today.year, today.year + 1) for d, key, _ in chosen_days(settings, year, lang)
              if today < d <= today + timedelta(days=max(config()["reminder_days_before"]))]  # fmt: skip
    if settings["tithi_birthday"] and (day := next_birthday(data["birth"], settings["city"], today)):
        coming.append((day, "tithi_birthday"))
    sent = 0
    for day, key in sorted(coming):
        days = _due(today, day)
        if days is None or reminders_capped(db, row.user_id, profile.id, at, on=day):
            continue
        if _once(db, row.user_id, profile.id, f"family:{key}:{days}"[:48], day):
            copies, push = reminder_delivery(db, row.user_id)
            notify(db, row.user_id, "alerts", "familyReminder",
                   {"on": day.isoformat(), "profile_id": profile.id, "id": key}, copies=copies, push=push)  # fmt: skip
            sent += 1
    return sent


def run_reminders(db: Session, at: datetime) -> int:
    """Send what is due (`at`: UTC without tzinfo). Safe to run often: each reminder goes once. Commits per row."""
    sent = 0
    jobs = []
    if enabled(db, "family_tithi"):
        jobs += [(Ancestor, i, _shraddha_reminders) for i in db.scalars(select(Ancestor.id))]
    if enabled(db, "family_board"):
        jobs += [(FamilyPreference, i, _member_reminders) for i in db.scalars(select(FamilyPreference.profile_id))]
    for model, key, job in jobs:
        try:
            row = db.get(model, key)
            user = db.get(User, row.user_id) if row else None
            if user is None or user.delete_after is not None or not has_consent(db, user.id, "storage"):
                continue
            sent += job(db, row, at)
            db.commit()
        except Exception as error:  # one bad row must not hold back the rest; no personal text in logs
            db.rollback()
            log.warning("a family reminder failed: %s", type(error).__name__)
    return sent
