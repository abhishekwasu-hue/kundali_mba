"""The shared contract of the subscription service (change order 16): data shapes, provider protocols, the rules
every part must agree on, and the entry points of the send pipeline.

Parts: events (S1, updates/events.py), composition (S2, updates/compose.py), delivery (S3, updates/delivery.py),
plans, consents and questions (S4-S6, updates/subscription.py), admin (S7, updates/admin.py).
"""

import hashlib
import importlib
import json
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Literal, Protocol

import yaml
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import get_settings

ROOT = Path(__file__).resolve().parents[2]
LANGS = ("mr", "hi", "en")
TOPICS = ("career", "business", "money", "family", "health_routine", "education", "property")
CHANNELS = ("app", "email", "whatsapp")  # what a user chooses; push follows the existing device settings
SEND_CHANNELS = (*CHANNELS, "push")
CHANNEL_FLAG = {"email": "email_notices", "whatsapp": "whatsapp", "push": "push"}
CONSENT_OF = {"email": "email_updates", "whatsapp": "whatsapp_updates"}  # purposes in backend/app/notices.py
EVENT_KINDS = ("ad_change", "pd_change", "slow_ingress", "natal_hit", "sade_sati_phase", "ashtama_shani", "station",
               "birthday")  # fmt: skip
MESSAGE_KINDS = (*EVENT_KINDS, "monthly_digest")
# WhatsApp pricing classes (S3.3): dasha and transit content is marketing, notices are utility
CATEGORIES = ("marketing", "utility", "authentication", "service")
MESSAGE_STATES = ("planned", "held", "queued", "sent", "skipped")  # held: a template still waits for review
SEND_STATES = ("queued", "sent", "delivered", "read", "failed", "fallback", "skipped")
MEMBER_STATES = ("invited", "active", "declined", "withdrawn")
QUESTION_STATES = ("answered", "queued_review", "reviewed", "failed")
MESSAGE_CODE = "updateMessage"  # the inbox code of a new message; params {message_id, profile_id}
NOTICE_CODES = ("preDebitNotice", "renewalReminder", "paymentReceipt", "renewalSkipped", "sampleEnding", "sampleEnded",
                "questionAnswered", "memberInvite", "dataDeletionNotice")  # fmt: skip


@lru_cache(maxsize=4)
def _load(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def config() -> dict:
    """config/updates.yaml."""
    return _load(get_settings().updates_file or str(ROOT / "config" / "updates.yaml"))


@lru_cache(maxsize=16)
def _texts(name: str) -> dict:
    return yaml.safe_load((Path(__file__).parent / "texts" / f"{name}.yaml").read_text(encoding="utf-8"))


def text(file: str, key: str, lang: str) -> str:
    """A server-side text from backend/updates/texts/<file>.yaml, shaped {key: {mr, hi, en}}."""
    return _texts(file)[key][lang]


# -- S1 --------------------------------------------------------------------------------------------------------


class Event(BaseModel):
    """One dated change for one chart. `planet` is the planet of a transit or the lord of the new period."""

    model_config = ConfigDict(extra="forbid")
    kind: Literal[EVENT_KINDS]
    date: date
    end: date | None = None  # the span: end of the period or of the stay
    planet: str = ""
    level: Literal["", "mahadasha", "antardasha", "pratyantar"] = ""  # dasha changes: the highest level that changes
    maha: str = ""
    antar: str = ""
    sign: int | None = None  # transits: the sign, 0 = Aries
    point: str = ""  # natal_hit: the natal point crossed
    phase: int | None = None  # sade_sati_phase: 1..3; ashtama_shani: 1
    edge: Literal["", "start", "end"] = ""  # saturn periods
    motion: Literal["", "retrograde", "direct"] = ""  # station
    house_from_lagna: int | None = None  # None when moon_based
    house_from_moon: int | None = None
    houses: list[int] = []  # houses ruled or occupied, from the lagna (from the Moon when moon_based)
    topics: list[str] = []  # TOPICS those houses speak for
    significance: float = 0.0
    importance: float = 0.0
    moon_based: bool = False  # the birth time or the lagna is not sure: the message says so

    @property
    def key(self) -> str:
        """Stable identity, for dedup."""
        parts = (self.kind, self.date.isoformat(), self.planet, self.level, self.sign, self.point, self.phase,
                 self.edge, self.motion)  # fmt: skip
        return "|".join("" if p is None else str(p) for p in parts)


# -- S2 --------------------------------------------------------------------------------------------------------


class Block(BaseModel):
    model_config = ConfigDict(extra="forbid")
    part: Literal["change", "meaning", "action", "focus", "note", "outline", "disclaimer"]
    heading: str = ""
    text: str
    source: str = ""  # the classical citation; required on every interpretive block
    topics: list[str] = []
    private: bool = False  # health or relationship detail: app page only, never WhatsApp, push or a subject


class Message(BaseModel):
    """What `update_messages.data_enc` holds. Composed in the user's language; every text is final."""

    model_config = ConfigDict(extra="forbid")
    kind: Literal[MESSAGE_KINDS]
    lang: Literal["mr", "hi", "en"]
    send_on: date
    events: list[Event]
    person: str = ""  # whose chart, when the account has more than one (family plan)
    templates: list[str]  # template ids used; all must be approved in `lang` or nothing is sent
    title: str  # in-app and email subject: no health or relationship detail
    short: str = Field(max_length=600)  # WhatsApp and push
    blocks: list[Block]  # the full page (app and email)
    whatsapp_template: str  # name in config/whatsapp_templates.yaml
    whatsapp_vars: dict[str, str] = {}  # name, dates, lord, meaning, link
    push_code: str = MESSAGE_CODE
    pdf: bool = False  # birthday: the email carries a PDF (compose.pdf_of)
    importance: float = 0.0
    link_path: str = ""  # of the in-app page: "/updates/<message id>", set when stored

    @property
    def dedup_key(self) -> str:
        joined = "\n".join(sorted(e.key for e in self.events)) or self.send_on.strftime("%Y-%m")
        return hashlib.sha256(f"{self.kind}\n{joined}\n{self.send_on}".encode()).hexdigest()


def app_link(path: str) -> str:
    """The full address of a page of the web app, which keeps its routes after "#"."""
    s = get_settings()
    return (s.app_url or s.public_base_url).rstrip("/") + "/#" + path


def send_key(message_id: str, channel: str) -> str:
    """`update_sends.dedup_key` of one message on one channel: it is queued once, fallback included."""
    return f"{message_id}:{channel}"


def text_hash(body: str) -> str:
    return hashlib.sha256(body.encode()).hexdigest()


# -- providers ---------------------------------------------------------------------------------------------------


class ProviderError(RuntimeError):
    """A provider refused. `code` is stored in the send log: never an address or a text."""

    def __init__(self, code: str, permanent: bool = False) -> None:
        super().__init__(code)
        self.code, self.permanent = code, permanent


class Attachment(BaseModel):
    filename: str
    content: bytes
    mime: str = "application/pdf"


class EmailProvider(Protocol):
    def send(
        self,
        address: str,
        subject: str,
        text: str,
        html: str | None = None,
        headers: dict[str, str] | None = None,
        attachments: list[Attachment] | None = None,
    ) -> str:
        """Returns the provider's reference. Raises ProviderError."""


class WhatsAppCloud(Protocol):
    """Also satisfies backend.app.notify.WhatsAppProvider through `send(phone, lang, text)`."""

    def send_template(self, phone: str, name: str, lang: str, variables: list[str]) -> str: ...
    def send_text(self, phone: str, text: str) -> str:  # only inside the 24-hour window
        ...

    def send(self, phone: str, lang: str, text: str) -> None: ...


# push: backend.app.notify.PushProvider (FCM implements it)


# -- templates and the owner's review (S2.7) -----------------------------------------------------------------------


def register_template(db: Session, template_id: str, lang: str, body: str) -> None:
    """A new or changed text waits for review. The caller commits."""
    from backend.app.db import now
    from backend.updates.models import UpdateTemplate

    row = db.get(UpdateTemplate, (template_id, lang))
    if row is None:
        db.add(UpdateTemplate(template_id=template_id, lang=lang, body_hash=text_hash(body)))
        db.flush()
    elif row.body_hash != text_hash(body):
        row.body_hash, row.status = text_hash(body), "review_pending"
        row.reviewed_by = row.reviewed_at = None
        row.meta_status, row.updated_at = "", now()


def approved(db: Session, template_ids: list[str], lang: str, hashes: dict[str, str]) -> bool:
    """Every template approved in this language with the text the repository holds now. `hashes`: {id: text_hash}."""
    from backend.updates.models import UpdateTemplate

    for template_id in template_ids:
        row = db.get(UpdateTemplate, (template_id, lang))
        if row is None or row.status != "approved" or row.body_hash != hashes.get(template_id):
            return False
    return bool(template_ids)


def review_template(db: Session, template_id: str, lang: str, status: str, staff_id: str) -> bool:
    """The admin's decision (approved | rejected | review_pending). The caller audits and commits."""
    from backend.app.db import now
    from backend.updates.models import UpdateTemplate

    row = db.get(UpdateTemplate, (template_id, lang))
    if row is None:
        return False
    row.status, row.reviewed_by, row.reviewed_at, row.updated_at = status, staff_id, now(), now()
    return True


# -- settings, grants, consent and the kill switch -----------------------------------------------------------------


class Preferences(BaseModel):
    topics: list[str] = []
    channels: list[str] = ["app"]
    lang: str = "mr"
    max_per_month: int = 4
    mercury_station: bool = False
    paused_until: datetime | None = None

    def paused(self, at: datetime) -> bool:
        return self.paused_until is not None and at < self.paused_until


def preferences(db: Session, user_id: str) -> Preferences:
    from backend.app.db import User
    from backend.updates.models import UpdateSettings

    user = db.get(User, user_id)
    lang = (user.lang if user else None) or "mr"
    row = db.get(UpdateSettings, user_id)
    if row is None:
        return Preferences(lang=lang, max_per_month=config()["messages"]["max_per_month"])
    return Preferences(
        topics=[t for t in json.loads(row.topics) if t in TOPICS],
        channels=[c for c in json.loads(row.channels) if c in CHANNELS], lang=row.lang or lang,
        max_per_month=max(1, min(row.max_per_month, config()["messages"]["max_per_month"])),
        mercury_station=row.mercury_station, paused_until=row.paused_until,
    )  # fmt: skip


def grants(db: Session, user_id: str, at: datetime | None = None) -> set[str]:
    """What the account's running plan or free month gives (the `grants` of config/billing.yaml)."""
    from backend.app.db import now
    from backend.app.money.models import Entitlement

    rows = db.scalars(
        select(Entitlement.key).where(
            Entitlement.user_id == user_id, Entitlement.expires_at > (at or now()), Entitlement.revoked_at.is_(None)
        )
    )
    return set(rows)


def eligible_profiles(db: Session, user_id: str, at: datetime | None = None) -> list[str]:
    """Profiles of the account that may get updates now: the user's own, and with the family plan the members who
    gave their own consent (a minor: the parent's). At most four in all (S4.1, S6.2)."""
    from backend.app.db import Profile
    from backend.updates.models import ProfileMember

    held = grants(db, user_id, at)
    if "updates" not in held:
        return []
    own = list(db.scalars(select(Profile.id).where(Profile.user_id == user_id, Profile.relation == "self")
                          .order_by(Profile.created_at, Profile.id).limit(1)))  # fmt: skip
    if "family" not in held:
        return own
    members = db.scalars(select(ProfileMember).where(
        ProfileMember.user_id == user_id, ProfileMember.status == "active")
        .order_by(ProfileMember.created_at, ProfileMember.profile_id))  # fmt: skip
    ready = [m.profile_id for m in members
             if m.profile_id not in own and (m.parent_consent_at if m.is_minor else m.consented_at)]  # fmt: skip
    return [*own, *ready][:4]


def reminder_delivery(db: Session, user_id: str) -> tuple[tuple[str, ...], bool]:
    """(copies, push) for a family or diary reminder: only the channels chosen in the update settings, each with its
    own consent. The inbox row is always kept; "app" covers push."""
    chosen = preferences(db, user_id).channels
    copies = tuple(c for c in ("email", "whatsapp") if c in chosen and has_consent(db, user_id, CONSENT_OF[c]))
    return copies, "app" in chosen


def own_profile(db: Session, user_id: str) -> str | None:
    """The holder's own profile: the oldest that says "self"."""
    from backend.app.db import Profile

    return db.scalar(select(Profile.id).where(Profile.user_id == user_id, Profile.relation == "self")
                     .order_by(Profile.created_at, Profile.id).limit(1))  # fmt: skip


def reminders_in_month(db: Session, user_id: str, profile_id: str, day: date) -> int:
    """Family and diary reminders of one profile in the month of `day`. A diary entry without a profile is the
    holder's own. Shraddha reminders are not counted (B953)."""
    from sqlalchemy import func, or_

    from backend.app.family.models import FamilyReminder
    from backend.app.trust.models import Prediction

    start = day.replace(day=1)
    end = (start + timedelta(days=32)).replace(day=1)
    of = Prediction.profile_id == profile_id
    if profile_id == own_profile(db, user_id):
        of = or_(of, Prediction.profile_id.is_(None))
    family = db.scalar(select(func.count()).select_from(FamilyReminder).where(
        FamilyReminder.user_id == user_id, FamilyReminder.subject_id == profile_id,
        FamilyReminder.kind.like("family:%"), FamilyReminder.on_date >= start,
        FamilyReminder.on_date < end))  # fmt: skip
    diary = db.scalar(select(func.count()).select_from(Prediction).where(
        Prediction.user_id == user_id, of, Prediction.reminded_at >= datetime(start.year, start.month, 1),
        Prediction.reminded_at < datetime(end.year, end.month, 1)))  # fmt: skip
    return family + diary


def reminders_capped(db: Session, user_id: str, profile_id: str | None, at: datetime,
                     on: date | None = None) -> bool:  # fmt: skip
    """Nothing while updates are paused, and no more messages in a month for one profile (update messages, family
    and diary reminders together; S2.4) than the user's limit. `on`: the day whose month counts."""
    from sqlalchemy import func

    from backend.updates.models import UpdateMessage

    prefs = preferences(db, user_id)
    if prefs.paused(at):
        return True
    day = on or at.date()
    profile_id = profile_id or own_profile(db, user_id)
    start = day.replace(day=1)
    end = (start + timedelta(days=32)).replace(day=1)
    messages = db.scalar(select(func.count()).select_from(UpdateMessage).where(
        UpdateMessage.profile_id == profile_id, UpdateMessage.send_on >= start, UpdateMessage.send_on < end,
        UpdateMessage.status.in_(("queued", "sent"))))  # fmt: skip
    return messages + reminders_in_month(db, user_id, profile_id, day) >= prefs.max_per_month


def channel_open(db: Session, channel: str) -> bool:
    """The module is on and the admin has not pulled the channel's kill switch. The inbox has no module flag."""
    from backend.app.flags import enabled
    from backend.updates.models import ChannelState

    row = db.get(ChannelState, channel)
    if row is not None and row.killed:
        return False
    return channel not in CHANNEL_FLAG or enabled(db, CHANNEL_FLAG[channel])


def has_consent(db: Session, user_id: str, purpose: str) -> bool:
    from backend.app.db import Consent

    return (
        db.scalar(
            select(Consent.id)
            .where(Consent.user_id == user_id, Consent.purpose == purpose, Consent.withdrawn_at.is_(None))
            .limit(1)
        )
        is not None
    )


def allowed_channels(db: Session, user_id: str, at: datetime | None = None) -> list[str]:
    """Where an update message may go now: chosen by the user, channel open, address present, consent standing,
    plan covering it. Empty when nothing is due (no plan, paused, deletion asked, storage consent withdrawn).
    "app" means the inbox page (and push, which `notify` rules)."""
    from backend.app.db import User, now

    at = at or now()
    user, prefs, held = db.get(User, user_id), preferences(db, user_id), grants(db, user_id, at)
    if user is None or user.delete_after is not None or "updates" not in held or prefs.paused(at):
        return []
    if not has_consent(db, user_id, "storage"):
        return []
    out = []
    for channel in prefs.channels:
        if not channel_open(db, channel):
            continue
        if channel == "email" and not (user.email_enc and has_consent(db, user_id, CONSENT_OF["email"])):
            continue
        if channel == "whatsapp" and not (
            user.phone_enc and "updates_whatsapp" in held and has_consent(db, user_id, CONSENT_OF["whatsapp"])
        ):
            continue
        out.append(channel)
    return out


# -- the send pipeline ---------------------------------------------------------------------------------------------
# The worker and the other parts call these; the named modules implement them.


def _part(name: str):
    return importlib.import_module(f"backend.updates.{name}")


def run_plan_one(db: Session, at: datetime | None = None) -> bool:
    """Plan one profile's (or one template registration's) work; False when nothing is left today."""
    return _part("compose").run_one(db, at)


def enqueue(db: Session, message_id: str, at: datetime | None = None) -> list[str]:
    """Queue a stored message on the channels allowed now; returns them. Idempotent. The caller commits."""
    return _part("delivery").enqueue(db, message_id, at)


def run_send_one(db: Session, at: datetime | None = None) -> bool:
    """Send one due row of `update_sends`; False when none is due."""
    return _part("delivery").run_one(db, at)


def service_notice(db: Session, user_id: str, code: str, params: dict | None = None,
                   category: str = "account") -> None:  # fmt: skip
    """A payment, renewal, answer or data notice (NOTICE_CODES): inbox, push, email and the utility WhatsApp.
    `category` is a backend.app.notify category. The caller commits."""
    _part("delivery").service_notice(db, user_id, code, params or {}, category)


def run_billing_one(db: Session, at: datetime | None = None) -> bool:
    """One due pre-debit notice, reminder, receipt, sample end or deletion; False when none is due."""
    return _part("subscription").run_one(db, at)


def ask_question(db: Session, user_id: str, text_: str, *, profile_id: str | None = None, key: str,
                 channel: str = "app") -> str:  # fmt: skip
    """A written question (S5); `key` makes a repeated delivery count once. Returns the reply to show or send."""
    return _part("subscription").ask_question(db, user_id, text_, profile_id=profile_id, key=key, channel=channel)


def day_before(day: date, days: int) -> date:
    return day - timedelta(days=days)
