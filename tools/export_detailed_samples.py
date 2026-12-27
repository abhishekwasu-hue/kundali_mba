"""Change order 14, D4.4: the review pack of the detailed patrika. Ten made-up births in each of mr, hi and en.

    python tools/export_detailed_samples.py                    # committed set: docs/review/samples/detailed/
    python tools/export_detailed_samples.py --all /tmp/patrika # also all thirty PDFs, outside the repository

Committed: the PDF of the first birth in each language, and for every section a reduced screenshot as a desktop and
as a phone show it (the top of the section). The script fails when a page is wider than the screen.
"""

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402

from backend.app.detailed import render  # noqa: E402
from tools.detailed_regression import LANGS, document, people  # noqa: E402

OUT = ROOT / "docs" / "review" / "samples" / "detailed"
SCREENS = {"desktop": (1000, 1100), "phone": (390, 1300)}  # width, height kept of each section
QUALITY = 50


def screenshots(html: str, folder: Path, browser) -> None:
    for screen, (width, height) in SCREENS.items():
        page = browser.new_page(viewport={"width": width, "height": 800})
        page.set_content(html, wait_until="load")
        wide = page.evaluate("document.documentElement.scrollWidth")
        if wide > width:
            raise SystemExit(f"{folder.name}: the {screen} page is {wide}px wide, the screen {width}px")
        target = folder / screen
        target.mkdir(parents=True, exist_ok=True)
        for old in target.glob("*.jpg"):
            old.unlink()
        boxes = page.evaluate(
            "[...document.querySelectorAll('section[id]')].map(s => [s.id.slice(4),"
            " s.getBoundingClientRect().top + scrollY, s.getBoundingClientRect().height])"
        )
        for k, (name, top, tall) in enumerate(boxes, 1):
            page.screenshot(path=target / f"{k:02d}_{name}.jpg", type="jpeg", quality=QUALITY, full_page=True,
                            clip={"x": 0, "y": top, "width": width, "height": min(tall, height)})  # fmt: skip
        page.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--all", type=Path, help="write the PDFs of all ten births here as well")
    args = parser.parse_args(argv)
    chosen = people(5)  # the five dummies and five random births
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    for lang in LANGS:
        folder = OUT / lang
        folder.mkdir(parents=True, exist_ok=True)
        for k, case in enumerate(chosen if args.all else chosen[:1], 1):
            data = document(case, lang)
            pdf = render.render_pdf(data)
            if k == 1:
                (folder / f"{case['id']}.pdf").write_bytes(pdf)
                with sync_playwright() as p:
                    browser = p.chromium.launch(**options)
                    screenshots(render.render_html(data), folder, browser)
                    browser.close()
            if args.all:
                (args.all / lang).mkdir(parents=True, exist_ok=True)
                (args.all / lang / f"{k:02d}_{case['id']}.pdf").write_bytes(pdf)
            print(lang, case["id"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
