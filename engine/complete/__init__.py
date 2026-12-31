"""The complete patrika (change order 18): computed chapters, no prose.

`compute_complete` is the one entry point. Each chapter generator is a pure function of a ChapterContext (chart,
profile inputs, report date) and returns the same shape:

    {id, provisional, verdicts: {name: {level: strong|good|moderate|weak, score}},
     reasons: [{id, polarity: supporting|weakening|neutral, condition_ids, rule_ids, params}],
     windows: {purpose: [{start, end, md, ad, pd, houses, factors, strength, mark, purpose}]},
     actions: [{id, params}], factors: [{condition_id, rule_ids}] (each needs a factor card),
     data: {...}, notes: [ids]}
"""

from datetime import date

from engine.complete.career import career_chapter
from engine.complete.compare import compare
from engine.complete.context import ChapterContext
from engine.complete.family import family_chapter
from engine.complete.income import income_chapter
from engine.complete.inputs import CompleteInputs
from engine.complete.questions import young_verdicts
from engine.complete.timeline import rows as timeline_rows
from engine.complete.validation import check_events
from engine.complete.wealth import wealth_chapter
from engine.models import Chart

__all__ = ["ChapterContext", "CompleteInputs", "compute_complete"]

CHAPTERS = (career_chapter, income_chapter, family_chapter, wealth_chapter)


def compute_complete(chart: Chart, as_of: date | None = None, inputs: CompleteInputs | None = None,
                     gender: str | None = None, activity: str = "other", settle=None) -> dict:  # fmt: skip
    """{as_of, provisional, validation (C4.2), sensitivity (C4.3), compare (C4.7), chapters: {career, income,
    family, wealth}, timeline (C3.6), dasha_phala (C2.11), career_engine: the PROMPT 13 result to the horizon,
    young: {matter: verdict} of what a child or teenager is read for, None for an adult}.
    `settle`: see compute_career; every chapter reads a period through it."""
    cx = ChapterContext(chart, as_of, inputs, gender, activity=activity, settle=settle)
    validation = check_events(cx)  # first: it sets the factors the windows need
    chapters = [make(cx) for make in CHAPTERS]
    return {
        "as_of": cx.as_of, "provisional": not cx.timed, "validation": validation,
        "sensitivity": cx.sensitivity, "compare": compare(cx), "chapters": {c["id"]: c for c in chapters},
        "timeline": timeline_rows(cx, chapters), "career_engine": cx.career, "dasha_phala": cx.phala,
        "young": young_verdicts(cx) if cx.reader.minor else None,
    }  # fmt: skip
