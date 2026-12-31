"""Change order 18, C6: the six answer-key patrikas of tests/fixtures/complete (fictional births).

    python tools/export_complete_samples.py --check   # CI: every validator and the page count of all six (C4.6)
    python tools/export_complete_samples.py           # docs/review/complete_patrika/ (needs fonttools)

The review pack holds the six in Marathi and one each in Hindi and English. To keep the repository small the PDFs are
printed like the detailed samples: no accessibility tag tree and two static cuts of Inter (B610).
"""

import io
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pypdf import PdfReader  # noqa: E402

from backend.app import service  # noqa: E402
from backend.app.complete import builder, validator  # noqa: E402
from backend.app.detailed import builder as detailed  # noqa: E402
from backend.app.detailed import render  # noqa: E402
from backend.app.detailed.contract import dump  # noqa: E402
from backend.app.schemas import ProfileData  # noqa: E402
from engine import compute_chart  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures" / "complete"
OUT = ROOT / "docs" / "review" / "complete_patrika"
EXTRA = (("hi", "lives_abroad"), ("en", "family_business"))  # beside the six Marathi ones


def fixtures() -> dict[str, dict]:
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(FIXTURES.glob("*.json"))}


def context(fixture: dict, lang: str) -> detailed.Ctx:
    person = ProfileData(**fixture["input"])
    return detailed.Ctx(
        chart=compute_chart(service.birth_input(person.birth)), birth=person.birth, name=person.name, lang=lang,
        as_of=date.fromisoformat(fixture["as_of"]),
        settings={"complete": person.complete, "gender": person.gender},
    )  # fmt: skip


def build(fixture: dict, lang: str) -> tuple[detailed.Ctx, dict, list[str]]:
    """(context, document, problems of every validator, the page count among them)."""
    ctx = context(fixture, lang)
    document = dump(builder.build(ctx))
    own = (ctx.name, *ctx.settings["complete"].own_words())
    problems = validator.validate(document, private=own, computed=ctx.cache["complete"], chart=ctx.chart)
    return ctx, document, problems


def check() -> int:
    bad = 0
    for name, fixture in fixtures().items():
        _, document, problems = build(fixture, "mr")
        data = render.render_pdf(document)
        pages = len(PdfReader(io.BytesIO(data)).pages)
        sections = validator.section_pages(data)
        problems += validator.page_problems(pages, sections=sections)
        print(f"{name}: {pages} pages, {len(problems)} problems")
        print("  " + " ".join(f"{k}={v}" for k, v in sections.items()))
        for problem in dict.fromkeys(problems):
            print(f"  {problem}")
        bad += bool(problems)
    return 1 if bad or len(fixtures()) != 6 else 0


def export() -> int:
    from playwright.sync_api import sync_playwright

    from backend.app.config import get_settings
    from tools.export_detailed_samples import small_pdf, static_inter

    OUT.mkdir(parents=True, exist_ok=True)
    faces, everything = static_inter(), fixtures()
    jobs = [("mr", name) for name in everything] + list(EXTRA)
    options = {"executable_path": path} if (path := get_settings().chromium_path) else {}
    for lang, name in jobs:
        _, document, problems = build(everything[name], lang)
        if problems:
            raise SystemExit(f"{lang} {name}: {problems[:5]}")
        product, html = render.render_pdf(document), render.render_html(document)
        count = len(PdfReader(io.BytesIO(product)).pages)
        if problems := validator.page_problems(count, sections=validator.section_pages(product)):
            raise SystemExit(f"{lang} {name}: {problems}")
        with sync_playwright() as play:  # not around render_pdf, which starts its own
            browser = play.chromium.launch(**options)
            data = small_pdf(html, product, faces, browser)
            browser.close()
        (OUT / f"{name}_{lang}.pdf").write_bytes(data)
        print(name, lang, len(PdfReader(io.BytesIO(data)).pages), "pages", len(data) // 1024, "KB", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv else export())
