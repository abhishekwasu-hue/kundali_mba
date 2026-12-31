"""HTML and PDF of a detailed patrika document (the JSON of contract.py). The strings in it are already in its
language; only the template's own headings and marks come from i18n."""

import re

from markupsafe import Markup, escape

from backend import i18n
from backend.app import charts_svg, pdf
from backend.app.once import once

from . import rules
from .contract import Document, dump

TONE_MARKS = {"good": "▲", "mid": "■", "low": "▼"}
STATUS_MARKS = {"met": "✓", "partly": "±", "not_met": "!"}
_STATUS_KEYS = {"met": "dpMet", "partly": "dpPartly", "not_met": "dpNotMet"}
_POLARITY = {"good": ("▲", "dpGood"), "mixed": ("◆", "dpMixed"), "care": ("!", "dpCare")}
VARGAS_PER_PAGE = 4


def _has_tones(rows: list[list]) -> bool:
    return any(isinstance(c, dict) and c.get("tone") for row in rows for c in row)


# the claim status whose usual closing sentence is printed once, in the key, not under every small-print claim
STANDARD_NET = {"met": "net_good", "partly": "net_both", "not_met": "net_care"}


_DATE = re.compile(r"[0-9०-९]{2}-[0-9०-९]{2}-[0-9०-९]{4}")
SHORT_TABLE_ROWS, SHORT_TABLE_CHARS = 14, 900


def _nowrap(value) -> Markup:
    """A date is never broken at its hyphens."""
    return Markup(_DATE.sub(lambda m: f'<span class="nw">{m.group()}</span>', str(escape(value))))  # noqa: S704


def _short(rows: list[list]) -> bool:
    """A table kept on one page: few rows and little text. A wordy one must be free to start under its heading."""
    text = sum(len(str(c["v"] if isinstance(c, dict) else c)) for row in rows for c in row)
    return len(rows) <= SHORT_TABLE_ROWS and text <= SHORT_TABLE_CHARS


def _runs(blocks: list[dict]) -> list[tuple[int, bool, list[dict]]]:
    """Consecutive blocks of the same density, as (dense, starts a new page, blocks). A heading or collapse that
    only repeats the caption of its table is printed once."""
    seen = ""
    runs: list[tuple[int, bool, list[dict]]] = []
    for block in blocks:
        if block["type"] == "table" and block["caption"] == seen:
            block = {**block, "caption": ""}
        if block["type"] == "collapse":
            block = {**block, "blocks": [{**c, "caption": ""} if c.get("caption") == block["summary"] else c
                                         for c in block["blocks"]]}  # fmt: skip
        seen = block["text"] if block["type"] == "heading" else ""
        if runs and runs[-1][0] == block["dense"] and not block["page_break"]:
            runs[-1][2].append(block)
        else:
            runs.append((block["dense"], block["page_break"], [{**block, "page_break": False}]))
    return runs


def render_html(document: dict) -> str:
    doc = dump(Document.model_validate(once(document)))  # fills defaults and refuses anything outside the contract
    lang = doc["lang"]

    def t(key: str) -> str:
        return i18n.t(key, lang)

    def chart(block: dict) -> Markup:
        return Markup(charts_svg.detailed_chart(block["chart"], lang, doc["chart_style"], block["points"]))  # noqa: S704

    html = pdf._environment().get_template("detailed.html").render(
        doc=doc, lang=lang, t=t, chart=chart, font_css=Markup(pdf._font_css()), css=pdf.css_text,  # noqa: S704
        key=charts_svg.chart_key(lang), has_tones=_has_tones, nw=_nowrap, short=_short, per_page=VARGAS_PER_PAGE,
        tones=TONE_MARKS, statuses={k: (m, t(_STATUS_KEYS[k])) for k, m in STATUS_MARKS.items()},
        polarity={k: (m, t(label)) for k, (m, label) in _POLARITY.items()},
        titles={s["id"]: s["title"] for s in doc["sections"]},
        num=lambda v: i18n.num(v, lang), runs=_runs,
        usual={status: rules.say("common", key, lang) for status, key in STANDARD_NET.items()},
    )  # fmt: skip
    return pdf._plain_dashes(html, lang)


def render_pdf(document: dict) -> bytes:
    return pdf.html_to_pdf(render_html(document), outline=True)
