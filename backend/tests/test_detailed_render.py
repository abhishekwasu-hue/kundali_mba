"""PROMPT 14 D1/D3: the HTML and PDF of a detailed patrika document."""

import io

import pytest
from pydantic import ValidationError
from pypdf import PdfReader

from backend import i18n
from backend.app import charts_svg
from backend.app.detailed.render import render_html, render_pdf
from engine.constants import PLANETS
from tools.screenshots_p14 import VARGAS, sample


@pytest.mark.parametrize("lang", i18n.LANGS)
def test_html_has_contents_boxes_and_marks(lang):
    document = sample() | {"lang": lang}
    html = render_html(document)
    for section in document["sections"]:
        assert f'href="#sec-{section["id"]}"' in html and f'id="sec-{section["id"]}"' in html
    for key in ("dpContents", "dpWhatTells", "dpSeparateSystem", "dpRetro", "dpDebilitated"):
        assert i18n.t(key, lang) in html
    # tones differ by a mark as well as by colour, in cells and bars
    assert "▲ " in html and "▼ " in html and "■ " in html
    assert "BPHS 12.2" in html and 'class="collapse"' in html


def test_text_is_escaped():
    document = sample()
    document["name"] = '<script>x</script>"}'
    html = render_html(document)
    assert "<script>x" not in html


def test_only_the_contract_is_rendered():
    with pytest.raises(ValidationError):
        render_html(sample() | {"extra": 1})


@pytest.mark.parametrize("style", charts_svg.STYLES)
@pytest.mark.parametrize("lang", i18n.LANGS)
def test_every_style_draws_every_planet_once(style, lang):
    cells = [[] for _ in range(12)]
    cells[0] = [{"id": p, "retrograde": True, "combust": True, "exalted": False} for p in PLANETS]
    for lagna in range(12):
        svg = charts_svg.detailed_chart({"lagna_sign": lagna, "planets_by_sign": cells}, lang, style)
        for planet in PLANETS:
            assert svg.count(charts_svg.marked_label(cells[0][PLANETS.index(planet)], 0, lang)) == 1


def test_exalted_and_debilitated_arrows():
    planet = {"id": "sun", "retrograde": False, "combust": False, "exalted": False}
    assert charts_svg.marked_label(planet, 6, "en").endswith("↓")
    assert charts_svg.marked_label(planet | {"exalted": True}, 0, "en").endswith("↑")
    assert charts_svg.marked_label(planet | {"id": "rahu"}, 7, "en").endswith("↓")
    assert not charts_svg.marked_label(planet, 1, "en").endswith(("↑", "↓"))


def test_point_bands_follow_the_scale():
    assert charts_svg.points_tone([28, 33], 33) == "good" and charts_svg.points_tone([28, 24], 24) == "low"
    assert charts_svg.points_tone([8, 3], 5) == "good" and charts_svg.points_tone([8, 3], 3) == "low"


def test_pdf_contents_links_pages_and_heads():
    document = sample()
    table = next(s for s in document["sections"] if s["id"] == "dashas")["blocks"][0]
    table["head"][0] = "REPEATED"  # Latin, so that the text of the PDF can be searched
    reader = PdfReader(io.BytesIO(render_pdf(document)))
    texts = [p.extract_text() for p in reader.pages]
    links = [a.get_object() for p in reader.pages[:2] for a in p.get("/Annots", [])]
    assert len([a for a in links if a["/Subtype"] == "/Link"]) >= len(document["sections"])
    assert reader.outline, "no bookmarks"

    def pages_with(word: str) -> list[int]:
        return [i for i, text in enumerate(texts) if word in text]

    # four varga charts a page: D1-D4 together, D7 on the next one
    per_page = [[v for v in VARGAS if f"D{v}\n" in texts[i] + "\n"] for i in range(len(texts))]
    assert [1, 2, 3, 4] in per_page and [7, 9, 10, 12] in per_page
    # the head of the long table is printed again on every page it runs onto
    assert len(pages_with("REPEATED")) >= 3
    assert len(texts) >= len(document["sections"])


def test_the_name_of_a_side_is_not_left_alone_at_the_foot_of_a_page():
    def claim(n):  # its own words in every section, as what a report has said is not printed again
        rule = {"type": "rule", "text": f"Reason {n} is long and fills its card. " * 25, "rule_ids": ["r.1"],
                "source": "S", "polarity": "care"}  # fmt: skip
        return {"type": "claim", "title": "Verdict", "status": "partly", "label": "Mixed", "against": [rule],
                "net": f"Net {n}"}  # fmt: skip

    sections = [
        {"id": f"s{n}", "title": f"T{n}", "intro": [],
         "blocks": [*({"type": "note", "text": f"Filler line {n}.{i}"} for i in range(n)), claim(n)]}
        for n in range(26, 42)
    ]  # fmt: skip
    document = sample() | {"lang": "en", "sections": sections}
    side = i18n.t("dpWeakens", "en")
    seen = 0
    for page in PdfReader(io.BytesIO(render_pdf(document))).pages:
        text = page.extract_text()
        if side in text.split("\n"):
            seen += 1
            assert text.index("A long reason") > text.index(side)
    assert seen == len(sections)
