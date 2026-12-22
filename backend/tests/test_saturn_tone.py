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
    for t in [*report.months, *health]:
        if t.tone == "support":
            assert not any(t.start < w.end and t.end > w.start for w in windows), (t.start, t.end)
