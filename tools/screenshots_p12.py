"""Change order 12: the "Planets now" and question sections of one fictional report, as the PDF draws them.

    python tools/screenshots_p12.py before|after      # docs/screenshots/p12/<tag>_<section>_<lang>.png
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402

from backend.app.pdf import render_html  # noqa: E402
from tools import interchangeability as ic  # noqa: E402
from tools.export_specific_samples import report  # noqa: E402

OUT = ROOT / "docs" / "screenshots" / "p12"
# keep only the headed run of one section
KEEP = """title => {
  const out = document.createElement('div'); out.id = 'shot'; out.style.padding = '16px';
  let on = false;
  for (const node of [...document.querySelector('.analysis').children]) {
    if (node.tagName === 'H2') on = node.textContent.trim() === title;
    if (on) out.appendChild(node.cloneNode(true));
  }
  document.body.replaceChildren(out);
}"""


def main(tag: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    birth = ic.births(1, ic.config()["seed"])[0]
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 794, "height": 600}, device_scale_factor=1)
        for lang in ic.LANGS:
            document = report(birth, lang)[1]
            html = render_html(document, lang)
            for section in document["sections"]:
                if section["id"] in ("planets_now", "question_1"):
                    name = "planets_now" if section["id"] == "planets_now" else "question"
                    page.set_content(html)
                    page.evaluate(KEEP, section["title"])
                    page.locator("#shot").screenshot(path=OUT / f"{tag}_{name}_{lang}.png")
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1])
