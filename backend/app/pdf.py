"""HTML -> PDF with Playwright Chromium, so that Devanagari is shaped correctly."""

import base64
import re
import threading
import unicodedata
from datetime import date
from functools import lru_cache
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup
from playwright.sync_api import sync_playwright

from backend import i18n
from backend.app import charts_svg
from backend.app.config import get_settings

TEMPLATES = Path(__file__).resolve().parents[1] / "report_templates"
_FONTS = [
    ("Mukta", "Mukta-Regular.ttf", "400"),
    ("Mukta", "Mukta-Bold.ttf", "700"),
    ("Tiro mr", "TiroDevanagariMarathi-Regular.ttf", "400 700"),
    ("Tiro hi", "TiroDevanagariHindi-Regular.ttf", "400 700"),
    ("Inter", "Inter.ttf", "100 900"),
]


def css_text(value: str) -> Markup:
    """`value` for a quoted CSS string: no control characters, and CSS escapes, since a style element reads no
    HTML entities. `<` is escaped so that nothing can close the element."""
    bidi = "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
    value = "".join(" " if unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in bidi else c for c in value)
    return Markup(value.replace("\\", "\\\\").replace('"', '\\"').replace("<", "\\3C "))  # noqa: S704


@lru_cache(maxsize=1)
def _font_css() -> str:
    faces = []
    for family, file, weight in _FONTS:
        data = base64.b64encode((TEMPLATES / "fonts" / file).read_bytes()).decode()
        faces.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"src:url(data:font/ttf;base64,{data}) format('truetype')}}"
        )
    return "".join(faces)


@lru_cache(maxsize=1)
def _environment() -> Environment:
    return Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html"]))


def pdf_filename(person_name: str, lang: str) -> str:
    """ASCII-safe `<Name>_Kundli_<lang>.pdf`; Devanagari names are transliterated."""
    from backend.app.gazetteer import transliterate

    latin = person_name
    if any("\u0900" <= c <= "\u097f" for c in person_name):
        latin = " ".join(w.capitalize() for w in transliterate(person_name).split())
    ascii_name = unicodedata.normalize("NFKD", latin).encode("ascii", "ignore").decode()
    safe = re.sub(r"[^A-Za-z0-9]+", "_", ascii_name).strip("_")[:60]
    return f"{safe or 'Report'}_Kundli_{lang}.pdf"


def _plain_dashes(text: str, lang: str) -> str:
    return text if lang == "en" else text.replace("\u2014", "-").replace("\u2013", "-")


def render_html(document: dict, lang: str, theme: str = "light") -> str:
    part1 = document["part1"]
    header = part1["header"]
    birth = document["birth"]

    def d(value: str) -> str:
        return i18n.fmt_date(date.fromisoformat(value), lang)

    def n(value) -> str:
        return i18n.num(value, lang)

    def t(key: str, **values) -> str:
        text = i18n.t(key, lang)
        for k, v in values.items():
            text = text.replace("{" + k + "}", str(v))
        return text

    charts = {k: Markup(charts_svg.north_chart(v, lang)) for k, v in part1["charts"].items()}  # noqa: S704
    html = _environment().get_template("report.html").render(
        lang=lang, theme=theme, font_css=Markup(_font_css()), doc=document, part1=part1, header=header,  # noqa: S704
        birth=birth, charts=charts, t=t, d=d, n=n, i18n=i18n, css=css_text,
        sav_svg=Markup(charts_svg.sav_chart(part1["sav"], lang)),  # noqa: S704
        shadbala_svg=Markup(charts_svg.shadbala_chart(part1["shadbala"], lang)) if part1["shadbala"] else "",  # noqa: S704
    )  # fmt: skip
    return _plain_dashes(html, lang)


def render_matching_html(data: dict, people: list[tuple[str, dict]], lang: str) -> str:
    html = _environment().get_template("matching.html").render(
        lang=lang, font_css=Markup(_font_css()), document=data["text"], people=people,  # noqa: S704
        t=lambda key: i18n.t(key, lang), n=lambda value: i18n.num(value, lang),
        d=lambda value: i18n.fmt_date(date.fromisoformat(value), lang),
    )  # fmt: skip
    return _plain_dashes(html, lang)


_slots: threading.BoundedSemaphore | None = None
_slots_lock = threading.Lock()


def _semaphore() -> threading.BoundedSemaphore:
    global _slots
    with _slots_lock:
        _slots = _slots or threading.BoundedSemaphore(get_settings().pdf_workers)
    return _slots


def html_to_pdf(html: str, outline: bool = False) -> bytes:
    """`outline` adds PDF bookmarks from the headings (and tags the file)."""
    options = {}
    if path := get_settings().chromium_path:
        options["executable_path"] = path
    with _semaphore(), sync_playwright() as p:
        browser = p.chromium.launch(**options)
        try:
            page = browser.new_page(java_script_enabled=False)
            page.route("**/*", lambda route: route.abort())  # everything is inline; nothing may be fetched
            page.set_content(html, wait_until="load")
            return page.pdf(format="A4", print_background=True, prefer_css_page_size=True, outline=outline,
                            tagged=outline or None)
        finally:
            browser.close()


def render_pdf(document: dict, lang: str, theme: str = "light") -> bytes:
    return html_to_pdf(render_html(document, lang, theme))
