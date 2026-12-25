"""Regression tests for the minor findings of the independent review (RPT-10, 12, 14, 15, 16)."""

import re

import pytest

from backend.app import charts_svg, free, pdf
from backend.narrator import free_texts
from backend.narrator.composer import connectives
from backend.narrator.transit_section import _series
from engine.constants import SEVEN
from engine.manglik import Manglik, ManglikMatch
from engine.matching import MoonPosition, ashtakoota


def test_rpt10_the_hindi_month_line_does_not_put_a_habit_before_a_postposition():
    line = connectives("hi")["month_line"]
    assert "{habit} की" not in line and "{habit} अपनाएँ" in line


@pytest.mark.parametrize("lang", ["mr", "hi"])
def test_rpt12_devanagari_body_text_is_not_all_bold(lang):
    source = pdf._environment().loader.get_source(pdf._environment(), "report.html")[0]
    body = source[source.index("body {") : source.index("h1, h2, h3")]
    assert "font-weight" not in body


def test_rpt14_shadbala_values_stand_clear_of_the_guide_line():
    rows = [{"id": p, "ratio": r} for p, r in zip(SEVEN, (0.76, 1.2, 1.31, 1.06, 0.97, 0.91, 2.4), strict=True)]
    svg = charts_svg.shadbala_chart(rows, "en")
    guide = float(re.search(r'<line x1="([\d.]+)"', svg).group(1))
    places = {float(x) for x in re.findall(r'<text x="([\d.]+)"[^>]*text-anchor="start"', svg)}
    assert len(places) == 1 and places.pop() > max(guide, 80 + 300)


def _person() -> Manglik:
    return Manglik(status="absent", references=[])


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_rpt15_half_points_are_not_called_a_strength(lang):
    seen = False
    for sign in range(12):
        koota = ashtakoota(MoonPosition.from_longitude(15.0), MoonPosition.from_longitude(sign * 30 + 15.0))
        pair = ManglikMatch(groom=_person(), bride=_person(), status="none")
        sections = {s["id"]: s["items"] for s in free_texts.matching(koota, pair, lang)["sections"]}
        names = free_texts.texts(lang)["matching"]["koota"]
        for k in koota.kootas:
            if k.points == k.maximum / 2:
                seen = True
                assert not any(i.startswith(names[k.id]["name"] + ":") for i in sections.get("strengths", []))
    assert seen


def test_rpt15_matching_pdf_shows_both_births_and_the_page_furniture():
    birth = {"birth_date": "1990-08-15", "birth_time": "10:30:00", "time_accuracy": "exact", "place_name": "Pune"}
    data = {
        "a": {"name": "<b>A</b>", "birth": birth},
        "b": {"name": "B", "birth": birth | {"time_accuracy": "unknown", "place_name": "Nagpur"}},
        "text": {"title": "Guna milan report", "sections": [{"id": "score", "heading": "Score", "items": ["x"]}]},
    }
    html = free.matching_html(data, "en")
    assert "15 August 1990, 10:30, Pune" in html and "15 August 1990, Nagpur" in html
    assert "<b>A</b>" not in html and "@bottom-right" in html and "Groom" in html


def test_rpt16_a_list_of_houses_says_also_only_once():
    assert _series(["a", "b", "c"], "en") == "a; b; also c"
    assert _series(["a", "b"], "en") == "a; also b"
    assert _series(["a"], "en") == "a"
