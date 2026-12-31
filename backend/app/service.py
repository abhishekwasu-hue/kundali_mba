"""Build a kundli: deterministic part at once, narration through the job queue."""

import logging
from datetime import date, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.app import flags
from backend.app.config import get_settings
from backend.app.db import Job, Kundli, PastPeriodAnswers, Place, ReportCost, User, now
from backend.app.once import refill
from backend.app.part1 import build_part1
from backend.app.schemas import BirthData, KundliRequest, ProfileData
from backend.app.security import decrypt, encrypt, new_id
from backend.audience import Filter
from backend.findings import build
from backend.narrator import karma_cards
from backend.narrator.composer import RulesNarrator
from backend.narrator.llm import LLMNarrator
from backend.narrator.schema import Person
from backend.narrator.validator import drop_wrong_statements, validate
from engine import BirthInput, compute_chart
from engine.audience import reader_of
from engine.transits import compute_transits

log = logging.getLogger(__name__)
RETRY_MINUTES = [1, 5, 15, 60, 180, 720]


def birth_input(birth: BirthData) -> BirthInput:
    return BirthInput(**birth.model_dump())


def compute(birth: BirthData, as_of: date | None = None):
    chart = compute_chart(birth_input(birth))
    transits = compute_transits(chart, as_of)
    return chart, transits, build(chart, transits)


def check_person(data: ProfileData) -> None:
    """What every place that stores a person's details asks of them. The texts are stripped in place."""
    data.name, data.birth.place_name = data.name.strip(), data.birth.place_name.strip()
    if not data.name:
        raise HTTPException(422, "badContent")
    if not data.birth.place_name:
        raise HTTPException(422, "placeNeeded")
    if len(data.questions) > get_settings().max_questions:
        raise HTTPException(422, "tooManyQuestions")


def person_of(data: KundliRequest) -> Person:
    return Person(
        first_name=(data.name.split() or [""])[0],  # older rows may hold a blank name
        gender=data.gender,
        questions=[q.model_dump() for q in data.questions],
        private_name=data.name, private_places=(data.birth.place_name,),
        **data.karma.model_dump(exclude={"track"}),
        track=data.karma.track_input(),
        life=data.complete,
    )


def create_kundli(db: Session, user: User, data: KundliRequest) -> Kundli:
    chart, transits, report = compute(data.birth, data.report_date)
    part1 = build_part1(chart, transits, report, data.lang, vastu=flags.enabled(db, "vastu"), person=person_of(data))
    settings = get_settings()
    kundli = Kundli(
        id=new_id(),
        user_id=user.id,
        lang=data.lang,
        input_enc=encrypt(data.model_dump(mode="json")),
        # everything a report is made of is kept, so its PDF can be rebuilt at any time without calling the LLM again
        result_enc=encrypt({
            "part1": part1,  # engine summary
            "findings": report.model_dump(mode="json"),
            "analysis": None,
            "narration": None,  # which model wrote the text, and the tokens used
            "as_of": str(report.as_of),
        }),
        expires_at=now() + timedelta(days=settings.guest_retention_days) if user.is_guest else None,
    )
    db.add(kundli)
    db.flush()
    db.add(Job(kundli_id=kundli.id))
    db.commit()
    return kundli


def local_names(db: Session, birth: BirthData) -> tuple[str, ...]:
    """The birth town as the gazetteer writes it in each language, so that it is taken out of free text too."""
    town = birth.place_name.split(",")[0].strip()
    if not town:
        return ()
    near = select(Place).where(Place.latitude.between(birth.latitude - 0.1, birth.latitude + 0.1),
                               Place.longitude.between(birth.longitude - 0.1, birth.longitude + 0.1))  # fmt: skip
    found = [(p.name, p.name_mr, p.name_hi) for p in db.scalars(near)]
    return tuple(n for names in found if town in names for n in names if n)


def make_narrator() -> LLMNarrator | None:
    """The optional Claude narrator; None means the rules text is the report."""
    s = get_settings()
    if s.narrator_mode != "llm":
        return None
    if not s.anthropic_api_key:
        log.warning("NARRATOR_MODE is llm but ANTHROPIC_API_KEY is not set: using the rules narrator")
        return None
    return LLMNarrator(s.llm_model_analysis, s.llm_model_simple, s.llm_effort, api_key=s.anthropic_api_key)


def narrate(db: Session, kundli: Kundli) -> None:
    result = decrypt(kundli.result_enc)
    if result["analysis"]:  # already written: never pay for the same report twice
        return
    data = KundliRequest(**decrypt(kundli.input_enc))
    chart, transits, report = compute(data.birth, date.fromisoformat(result["as_of"]))
    person, rules = person_of(data), RulesNarrator()
    analysis = rules.narrate(chart, report, person, data.lang)
    if problems := validate(analysis, data.lang, chart, transits, report, person):
        # the library is fixed text, so this is a programming error worth seeing
        log.error("rules narration failed validation: %s", list(problems))
    name, usage, replaced = rules.name, [], []
    minor = reader_of(data.birth.birth_date, report.as_of).minor
    # a child's report is the rules text: nothing about a child is sent to a model
    if polisher := None if minor else make_narrator():
        person.private_places += local_names(db, data.birth)
        try:
            narration = polisher.narrate(chart, transits, report, person, data.lang, fallback=rules)
        except Exception as error:  # the report must never depend on the model being there
            log.warning("the Claude narrator failed (%s): using the rules text", type(error).__name__)
        else:
            analysis, usage, replaced = narration.analysis, narration.usage, narration.replaced_sections
            name = polisher.name
    if dropped := drop_wrong_statements(analysis, result["part1"], data.lang, chart, transits, report, person):
        log.error("sentences the chart does not bear out were taken out: %s", dropped)
    models = usage_by_model(usage, get_settings().usd_inr)
    for row in models:
        db.add(ReportCost(kundli_id=kundli.id, **row))
    karma_cards.compact_document(result["part1"], analysis.sections, data.lang)
    result["analysis"] = analysis.model_dump()
    result["narration"] = {"narrator": name, "models": models, "replaced_sections": replaced}
    kundli.result_enc = encrypt(result)
    kundli.status, kundli.ready_at = "ready", now()


def choose_topic(db: Session, kundli: Kundli, number: int, topic: str) -> None:
    """The user picked a topic for a question whose words did not settle it: that section is composed again."""
    data = KundliRequest(**decrypt(kundli.input_enc))
    data.questions[number - 1].topic = topic
    result = decrypt(kundli.result_enc)
    chart, transits, report = compute(data.birth, date.fromisoformat(result["as_of"]))
    sid, person = f"question_{number}", person_of(data)
    questions = [s["id"] for s in result["analysis"]["sections"] if s["id"].startswith("question_")]
    composed = []
    for one in dict.fromkeys([sid, *questions]):
        answer = RulesNarrator().narrate(chart, report, person, data.lang, only=[one])
        if dropped := drop_wrong_statements(answer, None, data.lang, chart, transits, report, person):
            log.error("sentences the chart does not bear out were taken out: %s", dropped)
        composed += [s.model_dump() for s in answer.sections]
    new = {s["id"]: s for s in composed if s["id"] == sid}
    result["analysis"]["sections"] = [new.get(s["id"], s) for s in result["analysis"]["sections"]]
    fit = Filter(reader_of(chart.birth.birth_date, report.as_of, person.life, person.activity), data.lang)
    refill(result["analysis"]["sections"], composed, data.lang, fit.card)  # what the replaced answer had said first
    karma_cards.compact_document(result["part1"], result["analysis"]["sections"], data.lang)
    kundli.input_enc = encrypt(data.model_dump(mode="json"))
    kundli.result_enc = encrypt(result)
    db.commit()


def usage_by_model(usage, usd_inr: float) -> list[dict]:
    """One row per model. Input includes the tokens written to the cache; cached means read from it."""
    rows: dict[str, dict] = {}
    for u in usage:
        row = rows.setdefault(
            u.model, {"model": u.model, "input_tokens": 0, "output_tokens": 0, "cached_tokens": 0, "cost_inr": 0.0}
        )
        row["input_tokens"] += u.input_tokens + u.cache_write_tokens
        row["output_tokens"] += u.output_tokens
        row["cached_tokens"] += u.cache_read_tokens
        row["cost_inr"] = round(row["cost_inr"] + u.cost_inr(usd_inr), 4)
    return list(rows.values())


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
        db.execute(delete(PastPeriodAnswers).where(PastPeriodAnswers.kundli_id.in_(ids)))
        db.execute(delete(Kundli).where(Kundli.id.in_(ids)))
        db.commit()
    return len(ids)
