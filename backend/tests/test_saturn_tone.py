from datetime import date

from backend.findings import build
from engine import BirthInput, compute_chart
from engine.transits import compute_transits


def test_saturn_windows_are_never_called_favourable():
    # 23 March 1989 has an Ashtama Shani window from mid 2027
    chart = compute_chart(
        BirthInput(birth_date=date(1989, 3, 23), birth_time="07:45", latitude=18.52, longitude=73.86)
    )
    report = build(chart, compute_transits(chart, date(2026, 12, 22)))
    windows = [f.timing[0] for f in report.findings if f.id.startswith("saturn_")]
    assert windows
    health = [t for f in report.findings if f.area == "health_mind" for t in f.timing]
    months = [c for m in report.months for c in (m.model_copy(update={
        "end": m.changes[0].start if m.changes else m.end}), *m.changes)]  # fmt: skip
    for t in [*months, *health]:
        if t.tone == "support":
            assert not any(t.start < w.end and t.end > w.start for w in windows), (t.start, t.end)


def test_a_birth_older_than_the_dasha_cycle_still_builds():
    chart = compute_chart(BirthInput(birth_date=date(1860, 1, 1), birth_time="06:00", latitude=18.52, longitude=73.86))
    report = build(chart, compute_transits(chart, date(2026, 12, 22)))
    assert len(report.months) == 12 and all(m.dasha for m in report.months)
