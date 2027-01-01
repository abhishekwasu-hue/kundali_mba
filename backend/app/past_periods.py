"""S8: questions about past periods, the stored yes/no answers and, where the birth time is sensitive, the ranking
of candidate birth times. The stored birth time is never changed."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend import i18n
from backend.app import service
from backend.app.db import Kundli, PastPeriodAnswers, now
from backend.app.schemas import BirthData
from backend.app.security import decrypt, encrypt
from backend.i18n.inflect import fill_known
from engine import compute_chart
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.depth.past import birth_time_flagged, past_periods, rank_candidates

ADULT_AGE = 18
CHILD_HOUSES = (5, 7, 10)  # asked in words that fit a child
TOP_TIMES = 5


def periods_of(kundli: Kundli):
    """The chart of the stored birth details and its past periods as of the report date."""
    birth = BirthData(**decrypt(kundli.input_enc)["birth"])
    chart = compute_chart(service.birth_input(birth))
    as_of = date.fromisoformat(decrypt(kundli.result_enc)["as_of"])
    return chart, past_periods(Context(chart, as_of, load_settings(None)))


def question(period: dict, lang: str) -> str:
    child = period["age"] < ADULT_AGE
    keys = [f"pastHouse{h}{'Child' if child and h in CHILD_HOUSES else ''}" for h in period["houses"]]
    keys += [f"past{m.capitalize()}" for m in period["markers"]]
    return fill_known(i18n.t("pastQuestion", lang), lang, topics="; ".join(i18n.t(k, lang) for k in keys))


def stored(db: Session, kundli_id: str) -> dict:
    row = db.get(PastPeriodAnswers, kundli_id)
    return decrypt(row.answers_enc) if row else {}


def save(db: Session, kundli: Kundli, changes: dict[str, bool | None]) -> None:
    """Merge the answers; None takes an answer back. The same request twice leaves the same state."""
    kundli_id, user_id = kundli.id, kundli.user_id
    for attempt in (1, 2):
        query = select(PastPeriodAnswers).where(PastPeriodAnswers.kundli_id == kundli_id).with_for_update()
        row = db.scalars(query).first()
        answers = decrypt(row.answers_enc) if row else {}
        answers.update(changes)
        answers = {k: v for k, v in answers.items() if v is not None}
        if row is None:
            row = PastPeriodAnswers(kundli_id=kundli_id, user_id=user_id)
            db.add(row)
        row.answers_enc, row.updated_at = encrypt(answers), now()
        try:
            db.commit()
            return
        except IntegrityError:  # two first answers at once: merge into the row the other one made
            db.rollback()
            if attempt == 2:
                raise


def view(db: Session, kundli: Kundli, lang: str, chart, periods: list[dict]) -> dict:
    answers = stored(db, kundli.id)
    least = load_settings(None)["past"]["min_answers"]
    ranked = rank_candidates(chart, [{**p, "happened": answers.get(p["id"])} for p in periods])
    return {
        "lang": lang,
        "flagged": birth_time_flagged(chart),
        "time_unknown": chart.time_dependent,
        "questions": [
            {"id": p["id"], "start": p["start"].isoformat(), "end": p["end"].isoformat(), "age": p["age"],
             "text": question(p, lang), "happened": answers.get(p["id"])}
            for p in periods
        ],  # fmt: skip
        "answered": ranked["answered"],
        "min_answers": least,
        "ranking": [
            {"birth_time": r["birth_time"].strftime("%H:%M"), "offset_minutes": r["offset_minutes"],
             "match": round(100 * r["score"]), "lagna": r["lagna"], "d9_lagna": r["d9_lagna"],
             "d10_lagna": r["d10_lagna"], "d12_lagna": r["d12_lagna"]}
            for r in (ranked["ranking"][:TOP_TIMES] if ranked["answered"] >= least else [])
        ],  # fmt: skip
        "available": ranked["available"],
    }
