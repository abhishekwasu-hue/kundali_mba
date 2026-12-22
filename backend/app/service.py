"""Build a kundli: deterministic part at once, narration through the job queue."""

import logging
from datetime import date, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.db import Job, Kundli, ReportCost, User, now
from backend.app.part1 import build_part1
from backend.app.schemas import BirthData, KundliRequest
from backend.app.security import decrypt, encrypt, new_id
from backend.findings import build
from backend.narrator.llm import LLMNarrator, NarrationError
from backend.narrator.schema import Person
from backend.narrator.template import TemplateNarrator
from backend.narrator.validator import validate
from engine import BirthInput, compute_chart
from engine.transits import compute_transits

log = logging.getLogger(__name__)
RETRY_MINUTES = [1, 5, 15, 60, 180, 720]


def birth_input(birth: BirthData) -> BirthInput:
    return BirthInput(**birth.model_dump())


def compute(birth: BirthData, as_of: date | None = None):
    chart = compute_chart(birth_input(birth))
    transits = compute_transits(chart, as_of)
    return chart, transits, build(chart, transits)


def person_of(data: KundliRequest) -> Person:
    return Person(
        first_name=data.name.split()[0],
        gender=data.gender,
        questions=[q.model_dump() for q in data.questions],
        **data.karma.model_dump(),
    )


def create_kundli(db: Session, user: User, data: KundliRequest) -> Kundli:
    chart, transits, report = compute(data.birth)
    part1 = build_part1(chart, transits, report, data.lang)
    settings = get_settings()
    kundli = Kundli(
        id=new_id(),
        user_id=user.id,
        lang=data.lang,
        input_enc=encrypt(data.model_dump(mode="json")),
        result_enc=encrypt({"part1": part1, "analysis": None, "as_of": str(report.as_of)}),
        expires_at=now() + timedelta(days=settings.guest_retention_days) if user.is_guest else None,
    )
    db.add(kundli)
    db.flush()
    db.add(Job(kundli_id=kundli.id))
    db.commit()
    return kundli


def make_narrator():
    s = get_settings()
    if s.llm_provider == "template":
        return TemplateNarrator()
    if not s.anthropic_api_key:
        raise NarrationError("ANTHROPIC_API_KEY is not set")
    return LLMNarrator(s.llm_model_analysis, s.llm_model_simple, s.llm_effort, api_key=s.anthropic_api_key)


def narrate(db: Session, kundli: Kundli) -> None:
    data = KundliRequest(**decrypt(kundli.input_enc))
    result = decrypt(kundli.result_enc)
    chart, transits, report = compute(data.birth, date.fromisoformat(result["as_of"]))
    person, narrator = person_of(data), make_narrator()
    if isinstance(narrator, TemplateNarrator):
        analysis = narrator.narrate(chart, report, person, data.lang)
        problems = validate(analysis, data.lang, chart, transits, report, person)
        if problems:  # template text is fixed, so this is a programming error worth seeing
            log.error("template narration failed validation: %s", list(problems))
    else:
        narration = narrator.narrate(chart, transits, report, person, data.lang, fallback=TemplateNarrator())
        analysis = narration.analysis
        for u in narration.usage:
            db.add(
                ReportCost(
                    kundli_id=kundli.id, model=u.model, input_tokens=u.input_tokens + u.cache_write_tokens,
                    output_tokens=u.output_tokens, cached_tokens=u.cache_read_tokens,
                    cost_inr=u.cost_inr(get_settings().usd_inr),
                )  # fmt: skip
            )
    result["analysis"] = analysis.model_dump()
    kundli.result_enc = encrypt(result)
    kundli.status, kundli.ready_at = "ready", now()


def run_one_job(db: Session, at: datetime | None = None) -> bool:
    """Take the oldest due job. Returns False when there is none."""
    current = at or now()
    query = (
        select(Job)
        .where(Job.run_after <= current, (Job.locked_until.is_(None)) | (Job.locked_until < current))
        .order_by(Job.run_after)
        .limit(1)
    )
    if db.bind.dialect.name == "postgresql":
        query = query.with_for_update(skip_locked=True)
    job = db.scalars(query).first()
    if job is None:
        db.rollback()
        return False
    job.locked_until = current + timedelta(minutes=30)
    job.attempts += 1
    db.commit()
    kundli = db.get(Kundli, job.kundli_id)
    try:
        if kundli:
            narrate(db, kundli)
        db.delete(job)
        db.commit()
    except Exception as error:  # any failure keeps Part 1 available and retries later
        db.rollback()
        log.error("narration failed for job %s: %s", job.id, type(error).__name__)
        job = db.get(Job, job.id)
        if job:
            job.locked_until = None
            job.run_after = current + timedelta(minutes=RETRY_MINUTES[min(job.attempts, len(RETRY_MINUTES)) - 1])
            kundli = db.get(Kundli, job.kundli_id)
            if kundli:
                kundli.status = "delayed"
            db.commit()
    return True


def purge_expired(db: Session, at: datetime | None = None) -> int:
    """Delete guest reports past their retention date."""
    ids = db.scalars(select(Kundli.id).where(Kundli.expires_at < (at or now()))).all()
    if ids:
        db.execute(delete(Job).where(Job.kundli_id.in_(ids)))
        db.execute(delete(Kundli).where(Kundli.id.in_(ids)))
        db.commit()
    return len(ids)
