import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

from backend.narrator import free_texts
from backend.narrator.horoscope import HoroscopeFacts, compose, sentence_hash
from engine.dashas_other import char_dasha, yogini_dasha
from engine.festivals import festival_calendar
from engine.manglik import manglik, manglik_from_signs, manglik_match
from engine.matching import MoonPosition, ashtakoota, match_charts
from engine.muhurta import find_muhurta
from engine.transits import compute_transits
from engine.varshaphal import varshaphal
from tools.lint_free import lint, word_problems

LANGS = ("mr", "hi", "en")
ROOT = Path(__file__).resolve().parents[2]
PUNE = (18.5204, 73.8567)


def check(doc: dict, lang: str) -> None:
    assert doc["title"] and doc["sections"]
    for s in doc["sections"]:
        assert s["id"] and s["heading"] and s["items"]
        for text in (doc["title"], s["heading"], *s["items"]):
            text = text.replace("Cancer", "Karka")  # the sign, not the illness
            assert "{" not in text
            assert word_problems(text, lang) == [], text


@pytest.fixture(scope="module")
def month_of_transits(cases):
    chart = cases[0][0]
    days = [date(2026, 12, 1) + timedelta(days=i) for i in range(30)]
    return [(day, compute_transits(chart, day, years_ahead=1).planets) for day in days]


def test_content_is_clean():
    assert lint(list(LANGS)) == []


def test_review_export_is_current():
    subprocess.run([sys.executable, str(ROOT / "tools" / "export_free_review.py"), "--check"], check=True)


@pytest.mark.parametrize("lang", LANGS)
def test_thirty_days_without_repeats(cases, month_of_transits, lang):
    chart = cases[0][0]
    moon = chart.planets["moon"].sign
    seen: set[str] = set()
    for offset, (day, transits) in enumerate(month_of_transits):
        periods = ["day"] + (["week"] if offset % 7 == 0 else []) + (["month", "year"] if offset == 0 else [])
        for period in periods:
            facts = HoroscopeFacts(
                period=period, date=day, moon_sign=moon, lagna=chart.lagna.sign, transits=transits,
                dasha="jupiter", pratyantar="mercury",
            )  # fmt: skip
            doc, used = compose(facts, lang, seen)
            items = [x for s in doc["sections"] for x in s["items"]]
            check(doc, lang)
            assert {"work", "people", "care"} <= {s["id"] for s in doc["sections"]}
            assert used == {sentence_hash(x) for x in items}
            assert len(items) == len(used) and not used & seen
            seen |= used


def test_horoscope_without_birth_time_or_transits():
    facts = HoroscopeFacts(period="day", date=date(2026, 12, 23), moon_sign=3)
    doc, used = compose(facts, "mr", set())
    check(doc, "mr")
    assert "timing" not in {s["id"] for s in doc["sections"]}
    assert compose(facts, "mr", set()) == (doc, used)


@pytest.mark.parametrize("lang", LANGS)
def test_matching_every_pair(lang):
    moons = [MoonPosition.from_longitude(i * 360 / 108 + 0.1) for i in range(108)]
    chart_like = {"groom": None, "bride": None}
    for i, groom in enumerate(moons):
        bride = moons[(i * 7 + 3) % 108]
        for key, mars in (("groom", i % 12), ("bride", (i // 3) % 12)):
            signs = {"mars": mars, "moon": groom.sign, "venus": i % 5, "jupiter": i % 11}
            chart_like[key] = manglik_from_signs(signs, i % 12)
        doc = free_texts.matching(ashtakoota(groom, bride), manglik_match(**chart_like), lang)
        check(doc, lang)
        ids = [s["id"] for s in doc["sections"]]
        assert ids[0] == "score"
        if "strengths" in ids and "attention" in ids:
            assert ids.index("strengths") < ids.index("attention")


@pytest.mark.parametrize("lang", LANGS)
def test_results_from_the_engine(cases, lang):
    chart, other = cases[0][0], cases[1][0]
    check(free_texts.matching(match_charts(chart, other), manglik_match(manglik(chart), manglik(other)), lang), lang)
    moons = [MoonPosition.from_longitude(c.planets["moon"].longitude) for c in (chart, other)]
    for kind in ("marriage", "vehicle"):
        result = find_muhurta(kind, date(2026, 11, 20), date(2026, 12, 20), *PUNE, birth_moons=moons)
        check(free_texts.muhurta(result, lang), lang)
    tradition = "mr" if lang == "mr" else "hi"
    check(free_texts.festivals(festival_calendar(2026, *PUNE, tradition=tradition), lang), lang)
    check(free_texts.varshaphal(varshaphal(chart, 2026), lang), lang)
    check(free_texts.alerts(compute_transits(chart, date(2026, 12, 23)).events, lang), lang)
    extra = [{"kind": k, "date": date(2027, 1, 1), "planet": "saturn"}
             for k in ("mahadasha", "antardasha", "sade_sati", "ashtama_shani")]  # fmt: skip
    check(free_texts.alerts(extra, lang), lang)
    check(free_texts.alerts([], lang), lang)
    labels = free_texts.dasha_labels(lang)["labels"]
    assert {p.lord for p in yogini_dasha(chart)} <= set(labels["yogini"])
    assert {p.lord for p in char_dasha(chart)} <= set(labels["char"])


@pytest.mark.parametrize("lang", LANGS)
def test_panchang_labels(lang):
    doc = free_texts.panchang_labels(lang)
    check(doc, lang)
    labels = doc["labels"]
    assert len(labels["tithi"]) == 30 and len(set(labels["tithi"].values())) == 30
    assert len(labels["nakshatra"]) == len(labels["yoga"]) == 27 and len(labels["karana"]) == 11
