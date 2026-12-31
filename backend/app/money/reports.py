"""Module C: paid report orders. The text is composed from the computed chart and the interpretation library."""

import logging
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app import flags, once, service
from backend.app.ai_review import service as ai_review
from backend.app.complete import builder as complete_builder
from backend.app.complete.validator import validate as validate_complete
from backend.app.db import User, now
from backend.app.detailed import builder as detailed_builder
from backend.app.detailed.contract import dump
from backend.app.detailed.facts import without_wrong_text
from backend.app.detailed.validator import validate as validate_detailed
from backend.app.money import billing
from backend.app.money.core import abandon_report_order, alert
from backend.app.money.models import ReportOrder
from backend.app.notify import notify
from backend.app.part1 import build_part1
from backend.app.schemas import ProfileData
from backend.app.security import decrypt, encrypt
from backend.app.vastu import report as vastu_report
from backend.narrator import karma_cards
from backend.narrator.composer import RulesNarrator
from backend.narrator.schema import section_ids
from backend.narrator.validator import drop_wrong_statements
from engine import compute_chart

log = logging.getLogger(__name__)
MAX_ATTEMPTS = 5


def compose(data: dict, lang: str, sections: list[str], vastu: bool = False) -> dict:
    """The document the PDF template prints, with only the sections this report sells."""
    profile = ProfileData(**data["profile"])
    chart, transits, report = service.compute(profile.birth, date.fromisoformat(data["as_of"]))
    person = service.person_of(profile)
    wanted = [s for s in section_ids(person)
              if s in sections or (s.startswith("question_") and "questions" in sections)]  # fmt: skip
    analysis = RulesNarrator().narrate(chart, report, person, lang, only=wanted)
    birth = profile.birth.model_dump(mode="json")
    part1 = build_part1(chart, transits, report, lang, vastu, person)
    if dropped := drop_wrong_statements(analysis, part1, lang, chart, transits, report, person):
        log.error("sentences the chart does not bear out were taken out: %s", dropped)
    karma_cards.compact_document(part1, analysis.sections, lang)
    return {
        "name": profile.name, "lang": lang, "status": "ready",
        "birth": {k: birth[k] for k in ("birth_date", "birth_time", "time_accuracy", "place_name")},
        "part1": part1,
        "sections": analysis.model_dump()["sections"],
    }  # fmt: skip


class DetailedInvalid(RuntimeError):
    """The finished detailed patrika failed its checks: it is retried, then reported to staff, never delivered."""


def _patrika_ctx(db: Session, order: ReportOrder, item: dict | None) -> tuple[detailed_builder.Ctx, ProfileData]:
    """What the detailed and the complete patrika are written from: the order's profile and options."""
    data = decrypt(order.data_enc)
    profile = ProfileData(**data["profile"])
    birth, options = profile.birth, data.get("detailed") or {}
    ctx = detailed_builder.Ctx(
        chart=compute_chart(service.birth_input(birth)), birth=birth, name=profile.name, lang=order.lang,
        as_of=date.fromisoformat(data["as_of"]), chart_style=options.get("chart_style", "north"),
        settings={
            **{m: options.get(m, True) and flags.enabled(db, f"detailed_{m}") for m in ("kp", "lalkitab")},
            # KP ruling planets: the moment of the order (stored as UTC), at the birth place
            "report_time": order.created_at.replace(tzinfo=UTC),
            "track": profile.karma.track_input(),
            "complete": profile.complete, "activity": profile.karma.activity,
            "kp_ayanamsa": (item or {}).get("kp_ayanamsa", "kp"),
        },
    )  # fmt: skip
    return ctx, profile


def compose_detailed(db: Session, order: ReportOrder, item: dict | None = None) -> dict:
    """The stored document of a detailed patrika: rules only, no language model. It is stored whole; the checks are
    made on what the reader gets (once)."""
    ctx, profile = _patrika_ctx(db, order, item)
    document = dump(detailed_builder.build(ctx, whole=True))
    private = (profile.name, ctx.birth.place_name)
    without_wrong_text(document, ctx.chart, private=private)
    short = once.once(document)
    if problems := validate_detailed(short, private=private, chart=ctx.chart) + once.problems(document, short):
        log.error("a detailed report failed validation: %s", problems[:10])  # no personal words in these
        raise DetailedInvalid()
    return document


def compose_complete(db: Session, order: ReportOrder, item: dict | None = None) -> dict:
    """The stored document of a complete patrika (PROMPT 18): rules only, fitted to its page budget."""
    ctx, profile = _patrika_ctx(db, order, item)
    ctx.settings |= {"gender": profile.gender}
    document = dump(complete_builder.build(ctx, whole=True))
    own = profile.complete.own_words() if profile.complete else []
    private = (profile.name, ctx.birth.place_name, *own)
    without_wrong_text(document, ctx.chart, private=private)
    short = once.once(document)
    if problems := validate_complete(short, private=private, computed=ctx.cache["complete"],
                                     chart=ctx.chart) + once.problems(document, short):  # fmt: skip
        log.error("a complete report failed validation: %s", problems[:10])  # no personal words in these
        raise DetailedInvalid()
    return document


def run_one(db: Session, at: datetime | None = None) -> bool:
    """Write the oldest paid report that is waiting. Commits."""
    current = at or now()
    query = (
        select(ReportOrder)
        .where(ReportOrder.status == "queued", ReportOrder.review_state == "",
               (ReportOrder.locked_until.is_(None)) | (ReportOrder.locked_until < current))
        .order_by(ReportOrder.created_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )  # fmt: skip
    order = db.scalars(query).first()
    if order is None:
        db.rollback()
        return False
    order.locked_until, order.attempts = current + timedelta(minutes=10), order.attempts + 1
    db.commit()
    order_id = order.id
    try:
        item = billing.catalogue(db)[order.report_id]
        if item.get("kind") == "vastu":
            document = vastu_report.compose(db, order)
        elif item.get("format") == "detailed":
            document = compose_detailed(db, order, item)
        elif item.get("format") == "complete":
            document = compose_complete(db, order, item)
        else:
            document = compose(decrypt(order.data_enc), order.lang, item["sections"], flags.enabled(db, "vastu"))
        order = db.get(ReportOrder, order_id, with_for_update=True, populate_existing=True)
        if order.status == "queued" and not ai_review.start(db, order, document):  # a refund may have arrived
            order.document_enc, order.status = encrypt(document), "ready"
            if db.get(User, order.user_id):
                notify(db, order.user_id, "reports", "reportReady", {"order_id": order.id})
        db.commit()
    except vastu_report.NothingToReport:
        db.rollback()
        abandon_report_order(db, order_id)
        db.commit()
    except Exception as error:
        db.rollback()
        log.error("a paid report could not be written: %s", type(error).__name__)
        order = db.get(ReportOrder, order_id, populate_existing=True)
        if order and order.status == "queued":
            order.locked_until = current + timedelta(minutes=5 * order.attempts)
            if order.attempts >= MAX_ATTEMPTS:
                order.status = "failed"
                alert(db, "reportFailed", order.id)
            db.commit()
    return True
