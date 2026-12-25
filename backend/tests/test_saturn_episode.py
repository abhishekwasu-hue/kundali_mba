"""Independent review 2, AST2-4: a whole Sade Sati is told with its real span, returns after a break included."""

from datetime import date

import pytest

from backend.findings import build
from backend.narrator.composer import RulesNarrator, phrases
from backend.narrator.schema import Analysis, Person, Question
from backend.narrator.validator import validate
from engine import BirthInput, compute_chart
from engine.transits import compute_transits

TODAY = date(2026, 12, 25)


@pytest.fixture(scope="module", params=["exact", "unknown"])
def rohan(request):
    birth = BirthInput(
        birth_date="1990-08-15", birth_time="10:30", latitude=18.5204, longitude=73.8567, time_accuracy=request.param
    )
    chart = compute_chart(birth)
    transits = compute_transits(chart, TODAY)
    return chart, transits, build(chart, transits)


def test_the_episode_has_every_return(rohan):
    _, transits, report = rohan
    episode = next(e for e in transits.saturn_episodes if e.kind == "sade_sati")
    assert (episode.start, episode.end) == (date(2027, 6, 3), date(2034, 7, 13))
    spans = next(f for f in report.findings if f.id.startswith("saturn_sade_sati")).timing
    assert [(t.start.year, t.end.year) for t in spans] == [(2027, 2027), (2028, 2034)]
    assert report.saturn[-1].end == episode.end
    for t in [*report.phases, *(t for f in report.findings for t in f.timing)]:
        if t.tone == "support":
            covered = sum(max((min(t.end, w.end) - max(t.start, w.start)).days, 0) for w in report.saturn)
            assert 2 * covered <= (t.end - t.start).days, t


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_the_text_says_it_lies_ahead_and_how_long(rohan, lang):
    chart, transits, report = rohan
    person = Person(first_name="Rohan", questions=[Question(text="career", category="career", topic="career")])
    sections = RulesNarrator().narrate(chart, report, person, lang).sections
    assert not list(validate(Analysis(sections=sections), lang, chart, transits, report, person))
    health = " ".join(p.text for s in sections if s.id == "health_mind" for p in s.paragraphs)
    assert phrases()["saturn"]["sade_sati_ahead"][lang].rstrip(".।").lower() in health.lower()
    year = "2034" if lang == "en" else "२०३४"
    assert year in health


def test_a_running_period_keeps_its_start_of_years_ago():
    chart = compute_chart(BirthInput(birth_date="1990-08-15", birth_time="10:30", latitude=18.52, longitude=73.86))
    transits = compute_transits(chart, date(2034, 1, 1))
    episode = next(e for e in transits.saturn_episodes if e.kind == "sade_sati")
    assert episode.start == date(2027, 6, 3)
