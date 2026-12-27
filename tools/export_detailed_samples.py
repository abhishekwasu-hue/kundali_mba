"""Change order 14, D4.4: the review pack of the detailed patrika. Ten made-up births in each of mr, hi and en.

    python tools/export_detailed_samples.py     # docs/review/samples/detailed/ (needs fonttools, see below)

All thirty PDFs are committed as <lang>/NN_<id>.pdf. To keep the repository small they are the product's pages with
two changes (B610): no accessibility tag tree (bookmarks and contents links stay), and the Latin font Inter cut into
two static weights, because Chromium embeds the variable font as Type 3 glyphs. Screenshots of every section, as a
desktop and as a phone show it (the top of the section), are committed for the births in SHOT. The script fails when
a page is wider than the screen.
"""

import base64
import io
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fontTools.ttLib import TTFont  # noqa: E402  (pip install fonttools)
from fontTools.varLib import instancer  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from pypdf import PdfReader, PdfWriter  # noqa: E402

from backend.app import pdf as report_pdf  # noqa: E402
from backend.app.detailed import render  # noqa: E402
from tools.detailed_regression import LANGS, document, people  # noqa: E402

OUT = ROOT / "docs" / "review" / "samples" / "detailed"
SCREENS = {"desktop": (1000, 1100), "phone": (390, 1300)}  # width, height kept of each section
QUALITY = 30  # WebP
SHOT = ("dummy_rohan", "dummy_rohan_unknown_time")  # an ordinary birth, and one without a birth time
WEIGHTS = ((400, "100 500"), (700, "600 900"))  # static Inter instance, the CSS weights it serves


def static_inter() -> str:
    """@font-face rules for two static instances of the variable Inter font."""
    faces = []
    for weight, serves in WEIGHTS:
        font = TTFont(report_pdf.TEMPLATES / "fonts" / "Inter.ttf")
        axes = {a.axisTag: a.defaultValue for a in font["fvar"].axes}
        buffer = io.BytesIO()
        instancer.instantiateVariableFont(font, {**axes, "wght": weight}).save(buffer)
        data = base64.b64encode(buffer.getvalue()).decode()
        faces.append(f"@font-face{{font-family:'Inter';font-weight:{serves};"
                     f"src:url(data:font/ttf;base64,{data}) format('truetype')}}")  # fmt: skip
    return "".join(faces)


def small_pdf(html: str, product: bytes, faces: str, browser) -> bytes:
    """The untagged, compressed print of `html`, with the bookmarks of the product's own PDF."""
    html, found = re.subn(r"@font-face\{font-family:'Inter';[^}]*\}", lambda _: faces, html)
    if found != 1:
        raise SystemExit("the Inter @font-face rule was not found")
    page = browser.new_page(java_script_enabled=False)
    page.set_content(html, wait_until="load")
    printed = page.pdf(format="A4", print_background=True, prefer_css_page_size=True)
    page.close()
    tagged = PdfReader(io.BytesIO(product))
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(printed)))
    if len(writer.pages) != len(tagged.pages):
        raise SystemExit(f"the sample has {len(writer.pages)} pages, the product {len(tagged.pages)}")

    def bookmarks(items, parent=None) -> None:
        last = parent
        for item in items:
            if isinstance(item, list):
                bookmarks(item, last)
            else:
                last = writer.add_outline_item(
                    title=item.title, page_number=tagged.get_destination_page_number(item), parent=parent
                )

    bookmarks(tagged.outline)
    for sheet in writer.pages:
        sheet.compress_content_streams(level=9)
    writer.compress_identical_objects()
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def screenshots(html: str, folder: Path, browser) -> None:
    for screen, (width, height) in SCREENS.items():
        page = browser.new_page(viewport={"width": width, "height": 800})
        page.set_content(html, wait_until="load")
        wide = page.evaluate("document.documentElement.scrollWidth")
        if wide > width:
            raise SystemExit(f"{folder.name}: the {screen} page is {wide}px wide, the screen {width}px")
        target = folder / screen
        target.mkdir(parents=True, exist_ok=True)
        boxes = page.evaluate(
            "[...document.querySelectorAll('section[id]')].map(s => [s.id.slice(4),"
            " s.getBoundingClientRect().top + scrollY, s.getBoundingClientRect().height])"
        )
        for k, (name, top, tall) in enumerate(boxes, 1):
            shot = page.screenshot(full_page=True,
                                   clip={"x": 0, "y": top, "width": width, "height": min(tall, height)})  # fmt: skip
            Image.open(io.BytesIO(shot)).convert("RGB").save(target / f"{k:02d}_{name}.webp", quality=QUALITY, method=6)
        page.close()


def main() -> int:
    chosen = people(5)  # the five dummies and five random births
    faces = static_inter()
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    for lang in LANGS:
        folder = OUT / lang
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        for k, case in enumerate(chosen, 1):
            data = document(case, lang)
            product = render.render_pdf(data)
            html = render.render_html(data)
            with sync_playwright() as p:
                browser = p.chromium.launch(**options)
                (folder / f"{k:02d}_{case['id']}.pdf").write_bytes(small_pdf(html, product, faces, browser))
                if case["id"] in SHOT:
                    screenshots(html, folder / case["id"], browser)
                browser.close()
            print(lang, case["id"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
