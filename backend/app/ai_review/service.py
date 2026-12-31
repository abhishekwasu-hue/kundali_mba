"""The review of one paid report, between writing it and giving it to the buyer.

`ReportOrder.status` stays "queued" meanwhile, so that a refund or an erasure works as before. `review_state`:
"" not reviewed (or not yet), "queued", "sent" (a batch is being worked on), then "used", "clean", "failed", "late" or
"capped". In every end state the order is "ready": the review may improve a paid report, never withhold it.
"""

import json
import logging
import shutil
from datetime import date, datetime, timedelta
from functools import cache
from pathlib import Path

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app import once
from backend.app import service as kundlis
from backend.app.ai_review import providers
from backend.app.ai_review.apply import Answer, apply
from backend.app.ai_review.digest import Digest, digest
from backend.app.ai_review.models import AiReviewSpend
from backend.app.config import get_settings
from backend.app.db import User, now
from backend.app.free import today_ist
from backend.app.money.models import MoneySetting, ReportOrder
from backend.app.notify import notify
from backend.app.schemas import ProfileData
from backend.app.security import decrypt, encrypt
from backend.narrator.redact import Private
from engine.audience import years_on

log = logging.getLogger(__name__)
KEY = "ai_review"
PROMPTS = Path(__file__).parent / "prompts"
MODES = ("off", "batch", "api", "cli")
OPEN = ("queued", "sent")
MAX_EDITS = 40
DEFAULTS = {
    "mode": "off",
    "model": "claude-haiku-5-5",
    "effort": "medium",
    "reports": ["complete", "detailed"],
    "monthly_cap_inr": 0,
    "report_cap_inr": 25,
    "max_wait_minutes": 180,
    "use_edits": True,  # off = the findings are only shown to staff
}


def settings(db: Session) -> dict:
    row = db.get(MoneySetting, KEY)
    return DEFAULTS | (json.loads(row.value) if row else {})


def reviewable(catalogue: dict) -> list[str]:
    """Paid reports made of prose; the Vastu report is a table of measurements."""
    return [k for k, item in catalogue.items() if item.get("kind") != "vastu"]


def ready(conf: dict) -> bool:
    if conf["mode"] == "off" or conf["monthly_cap_inr"] <= 0 or not get_settings().anthropic_api_key:
        return False
    return conf["mode"] != "cli" or shutil.which(get_settings().claude_cli_path) is not None


def start(db: Session, order: ReportOrder, document: dict) -> bool:
    """Called with the finished report. True when it waits for its review, False when it can go out."""
    conf = settings(db)
    if order.report_id not in conf["reports"] or not ready(conf):
        return False
    born = date.fromisoformat(decrypt(order.data_enc)["profile"]["birth"]["birth_date"])
    if years_on(born, today_ist()) < 18:  # nothing about a child is sent to a model
        return False
    order.review_enc = encrypt({"draft": document, "conf": conf, "tries": 0})
    order.review_state, order.review_at, order.locked_until = "queued", now(), None
    return True


@cache
def system_prompt(lang: str) -> str:
    texts = [(PROMPTS / f"{name}.md").read_text(encoding="utf-8") for name in ("system", lang)]
    return "\n".join(texts).replace("{max_edits}", str(MAX_EDITS))


def facts(profile: ProfileData, as_of: date) -> str:
    """What the reviewer may know: enough to judge whether advice fits, nothing that identifies."""
    born = profile.birth.birth_date
    age = as_of.year - born.year - ((as_of.month, as_of.day) < (born.month, born.day))
    known = {"age": age, "gender": profile.gender or "not given", "work": profile.karma.activity,
             "today": as_of.isoformat()}  # fmt: skip
    if profile.complete:
        extra = profile.complete.model_dump(mode="json")
        known |= {k: extra[k] for k in ("marital_status", "children_count") if extra.get(k) is not None}
    return "\n".join(f"{k}: {v}" for k, v in known.items())


def private_of(profile: ProfileData) -> Private:
    b = profile.birth
    return Private(profile.name, (b.place_name,), b.birth_date, b.birth_time)


def requests(given: Digest, about: str) -> list[str]:
    return [f"<facts>\n{about}\n</facts>\n<outline>\n{given.outline}\n</outline>\n<text>\n{chunk}\n</text>"
            for chunk in given.chunks]  # fmt: skip


def reader_copy(document: dict) -> dict:
    """What the buyer reads: a patrika is stored whole and says each thing once when read (once.py)."""
    return once.once(document) if document.get("kind") in ("complete", "detailed") else document


def prepare(document: dict, profile: ProfileData, as_of: date) -> tuple[Digest, list[str]]:
    own = tuple(profile.complete.own_words()) if profile.complete else ()
    own += tuple(q.text for q in profile.questions)
    given = digest(reader_copy(document), private_of(profile), own)
    return given, requests(given, facts(profile, as_of))


# -- spending ----------------------------------------------------------------------------------------------


def _reserve(db: Session, amount: float, cap: float) -> str | None:
    """Set aside the most the calls can cost. None when that would pass the month's cap."""
    month = today_ist().strftime("%Y-%m")
    if db.get(AiReviewSpend, month) is None:
        db.add(AiReviewSpend(month=month, cost_inr=0.0))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    taken = db.execute(update(AiReviewSpend)
                       .where(AiReviewSpend.month == month, AiReviewSpend.cost_inr + amount <= cap)
                       .values(cost_inr=AiReviewSpend.cost_inr + amount)).rowcount  # fmt: skip
    db.commit()
    return month if taken else None


def _settle(db: Session, work: dict, cost_inr: float) -> None:
    db.execute(update(AiReviewSpend).where(AiReviewSpend.month == work["month"])
               .values(cost_inr=AiReviewSpend.cost_inr + cost_inr - work["reserved"]))  # fmt: skip


# -- the worker --------------------------------------------------------------------------------------------


def _finish(db: Session, order_id: str, state: str, document: dict, result: dict) -> None:
    """The report goes to the buyer, with the usable edits or without them. Commits."""
    order = db.get(ReportOrder, order_id, with_for_update=True, populate_existing=True)
    if order is None or order.status != "queued" or order.review_state not in OPEN:  # refunded or erased meanwhile
        if order:
            order.review_enc, order.review_state = None, "failed"
        db.commit()
        return
    order.document_enc, order.status, order.locked_until = encrypt(document), "ready", None
    order.review_state, order.review_enc = state, encrypt(result)
    order.review_cost_inr = result.get("cost_inr", 0.0)
    if db.get(User, order.user_id):
        notify(db, order.user_id, "reports", "reportReady", {"order_id": order.id})
    db.commit()


def _still_valid(order: ReportOrder, document: dict, profile: ProfileData) -> bool:
    """The rules every report must pass, once more on the edited text."""
    from backend.app.complete.validator import validate as validate_complete
    from backend.app.detailed.validator import validate as validate_detailed

    if document.get("kind") not in ("complete", "detailed"):
        return True  # the shorter reports have only the checks on each edit
    chart = kundlis.compute(profile.birth, date.fromisoformat(document["as_of"]))[0]
    short, private = reader_copy(document), (profile.name, profile.birth.place_name)
    if document["kind"] == "complete":
        own = profile.complete.own_words() if profile.complete else []
        return not validate_complete(short, private=(*private, *own), chart=chart)
    return not validate_detailed(short, private=private, chart=chart)


def _conclude(db: Session, order: ReportOrder, work: dict, given: Digest, reply: providers.Reply) -> None:
    draft, conf = work["draft"], work["conf"]
    cost = round(reply.cost_usd * get_settings().usd_inr, 4)
    _settle(db, work, cost)
    edited, items = apply(draft, given, reply.answers, order.lang)
    used = [i for i in items if i["outcome"] == "used"]
    profile = ProfileData(**decrypt(order.data_enc)["profile"])
    if used and (not conf["use_edits"] or not _still_valid(order, edited, profile)):
        for item in used:
            item["outcome"] = "noted" if not conf["use_edits"] else "refused: report rules"
        edited, used = draft, []
    result = {"mode": conf["mode"], "model": conf["model"], "effort": conf["effort"], "cost_inr": cost,
              "input_tokens": reply.input_tokens, "output_tokens": reply.output_tokens, "items": items,
              "scores": [a.scores.model_dump() for a in reply.answers]}  # fmt: skip
    _finish(db, order.id, "used" if used else "clean", edited, result)


def _give_up(db: Session, order_id: str, work: dict, state: str, reason: str) -> None:
    log.warning("a report goes out without a review: %s", reason)
    conf = work["conf"]
    _finish(db, order_id, state, work["draft"],
            {"mode": conf["mode"], "model": conf["model"], "effort": conf["effort"], "items": [], "scores": [],
             "reason": reason, "cost_inr": work.get("cost_inr", 0.0)})  # fmt: skip


def run_one(db: Session, at: datetime | None = None) -> bool:
    """Take the oldest report that waits for its review one step further. Commits."""
    current = at or now()
    query = (
        select(ReportOrder)
        .where(ReportOrder.status == "queued", ReportOrder.review_state.in_(OPEN),
               (ReportOrder.locked_until.is_(None)) | (ReportOrder.locked_until < current))
        .order_by(ReportOrder.review_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )  # fmt: skip
    order = db.scalars(query).first()
    if order is None:
        db.rollback()
        return False
    work, order_id = decrypt(order.review_enc), order.id
    conf, sent = work["conf"], order.review_state == "sent"
    late = order.review_at + timedelta(minutes=conf["max_wait_minutes"]) < current
    work["tries"] += 0 if sent else 1
    order.locked_until = current + (timedelta(minutes=2) if sent else timedelta(minutes=40))
    order.review_enc = encrypt(work)
    db.commit()
    try:
        if late or work["tries"] > 2:  # the second try is for a server that stopped in the middle of the first
            _give_up(db, order_id, work, "late", "time limit" if late else "stopped twice")
            return True
        data = decrypt(order.data_enc)
        given, users = prepare(work["draft"], ProfileData(**data["profile"]), date.fromisoformat(data["as_of"]))
        if sent:
            reply = providers.read_batch(work["batch"])
            if reply is None:
                return True
        else:
            reply = _ask(db, order_id, work, system_prompt(order.lang), users)
            if reply is None:
                return True
        order = db.get(ReportOrder, order_id, populate_existing=True)
        if order.status == "queued":
            _conclude(db, order, work, given, reply)
        else:  # refunded or erased meanwhile: nothing is written, the money is spent all the same
            _settle(db, work, reply.cost_usd * get_settings().usd_inr)
            db.commit()
    except providers.ReviewError as error:
        db.rollback()
        if error.cost_usd is not None and work.get("month"):
            work["cost_inr"] = round(error.cost_usd * get_settings().usd_inr, 4)
            _settle(db, work, work["cost_inr"])
        elif work.get("month"):
            work["cost_inr"] = work["reserved"]  # it may have been billed: the reservation stays
        _give_up(db, order_id, work, "failed", str(error))
    except Exception as error:
        db.rollback()
        log.error("a review failed: %s", type(error).__name__)
        _give_up(db, order_id, work, "failed", type(error).__name__)
    return True


def _ask(db: Session, order_id: str, work: dict, system: str, users: list[str]) -> providers.Reply | None:
    """The answer, or None when the report went out without it or the batch has only been sent."""
    conf = work["conf"]
    if not users:
        _give_up(db, order_id, work, "clean", "no prose")
        return None
    worst = round(providers.worst_cost_usd(conf["mode"], conf["model"], system, users) * get_settings().usd_inr, 4)
    if worst > conf["report_cap_inr"]:
        _give_up(db, order_id, work, "capped", "the cap for one report")
        return None
    month = _reserve(db, worst, conf["monthly_cap_inr"])
    if month is None:
        _give_up(db, order_id, work, "capped", "the cap for the month")
        return None
    work |= {"month": month, "reserved": worst}
    if conf["mode"] == "batch":
        batch = providers.send_batch(order_id, conf["model"], conf["effort"], system, users)
        order = db.get(ReportOrder, order_id, with_for_update=True, populate_existing=True)
        if order.status == "queued" and order.review_state in OPEN:
            order.review_state, order.review_enc = "sent", encrypt(work | {"batch": batch})
            order.locked_until = now() + timedelta(minutes=2)
        db.commit()
        return None
    ask = providers.ask_cli if conf["mode"] == "cli" else providers.ask_api
    return ask(conf["model"], conf["effort"], system, users)


__all__ = ["Answer", "facts", "prepare", "run_one", "settings", "start", "system_prompt"]
