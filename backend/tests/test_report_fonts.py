import pytest

from backend.app import pdf


@pytest.mark.parametrize("lang", ["mr", "hi"])
def test_report_heading_font_is_not_html_escaped(lang):
    source = pdf._environment().loader.get_source(pdf._environment(), "report.html")[0]
    line = next(row for row in source.splitlines() if row.startswith("h1, h2, h3"))
    expression = line[line.index("{{") : line.index("}}") + 2]
    rendered = pdf._environment().from_string(expression).render(lang=lang)
    assert rendered == f"'Tiro {lang}', Mukta"
