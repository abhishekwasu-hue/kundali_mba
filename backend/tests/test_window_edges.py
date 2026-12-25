"""Windows keep their own start and end, and reports stored before change order 10 still print."""

import random
from datetime import date, time, timedelta

from backend.app import pdf, service
from backend.app.part1 import build_part1
from backend.findings import windows
from backend.narrator import qa
from engine.models import BirthInput

TODAY = date(2026, 12, 25)


def _charts(accuracy: str, count: int = 30):
    rng = random.Random(3)
    for _ in range(count):
        birth = BirthInput(
            birth_date=date(1950, 1, 1) + timedelta(days=rng.randrange(25000)),
            birth_time=time(rng.randrange(24), rng.randrange(60)), latitude=20, longitude=75,
            utc_offset_minutes=330, time_accuracy=accuracy,
        )  # fmt: skip
        yield service.compute(birth, TODAY)


def test_unknown_time_windows_never_end_at_the_edge_of_the_computed_months():
    low = windows._month(TODAY, -windows.MONTHS_BACK)[0]
    high = windows._month(TODAY, windows.MONTHS_AHEAD - 1)[1]
    for chart, _, report in _charts("unknown"):
        for subject in windows.SUBJECT_HOUSES:
            for t in windows.subject_windows(chart, report.tones, TODAY, subject):
                assert t.start > low and t.end < high, (subject, t)


def test_running_question_window_keeps_its_start():
    """A window that was already open on the report date starts where it started, not at the last sign change."""
    earlier = TODAY - timedelta(days=900)
    for chart, _, report in _charts("exact"):
        for kind in ("career_direction", "business", "marriage"):
            parts = qa.core_planets(chart, kind), qa.care_lords(chart, kind), qa.target_signs(chart, kind)
            now = windows.type_windows(chart, report.tones, TODAY, *parts)
            then = windows.type_windows(chart, report.tones, earlier, *parts)
            for current, before in zip(now[:2], then[:2], strict=True):
                for t in current:
                    assert not [x for x in before if x.start < t.start < x.end], (kind, t)


def test_report_stored_before_the_change_prints():
    chart, transits, report = next(_charts("exact", 1))
    part1 = build_part1(chart, transits, report, "en")
    part1["focus"] = [{"id": "saturn", "score": 5, "reasons": []}]  # the old shape
    for row in [*part1["dashas"], *part1["pratyantar"]]:
        row.pop("continues")
    birth = {"birth_date": "1980-01-01", "birth_time": "10:00", "time_accuracy": "exact", "place_name": "X"}
    html = pdf.render_html(
        {"name": "A", "lang": "en", "status": "ready", "birth": birth, "part1": part1, "sections": []}, "en"
    )
    assert "Saturn: </p>" not in html
