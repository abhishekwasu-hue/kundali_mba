"""Change order 13: the career, trade and comparison answers and the career blocks of one fictional report, as the
PDF draws them.

    python tools/screenshots_p13.py before|after      # docs/screenshots/p13/<tag>_<part>_<lang>.png
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402

from backend.app.part1 import build_part1  # noqa: E402
from backend.app.pdf import render_html  # noqa: E402
from backend.app.service import compute, person_of  # noqa: E402
from backend.narrator.composer import RulesNarrator  # noqa: E402
from tools import interchangeability as ic  # noqa: E402

OUT = ROOT / "docs" / "screenshots" / "p13"
QUESTIONS = {
    "mr": [("career", "नोकरी, व्यवसाय, शेती की व्यापार: कुठे लक्ष द्यावे?"),
           ("money", "मी हेज करून ऑप्शन ट्रेडिंग करतो; यात वाढ कधी करावी?")],
    "hi": [("career", "नौकरी, व्यवसाय, खेती या व्यापार: कहाँ ध्यान दूँ?"),
           ("money", "मैं हेज करके ऑप्शन ट्रेडिंग करता हूँ; इसे कब बढ़ाऊँ?")],
    "en": [("career", "Job, business, farming or trade: where should I focus?"),
           ("money", "I sell options with a hedge. When should I scale my trading?")],
}
# keep only the headed run of one section, or the Part B blocks of career
KEEP = """title => {
  const out = document.createElement('div'); out.id = 'shot'; out.style.padding = '16px';
  if (title === null) {
    for (const node of document.querySelectorAll('.partb')) {
      if ([...node.classList].some(x => x.startsWith('career_'))) out.appendChild(node.cloneNode(true));
    }
  } else {
    let on = false;
    for (const node of [...document.querySelector('.analysis').children]) {
      if (node.tagName === 'H2') on = node.textContent.trim() === title;
      if (on) out.appendChild(node.cloneNode(true));
    }
  }
  document.body.replaceChildren(out);
}"""


def document(lang: str) -> dict:
    data = ic.request(ic.births(1, ic.config()["seed"])[0], lang)
    data = data.model_copy(update={"questions": type(data)(
        **{**data.model_dump(), "questions": [{"category": c, "text": t} for c, t in QUESTIONS[lang]]}
    ).questions})  # fmt: skip
    chart, transits, found = compute(data.birth, ic.AS_OF)
    part1 = build_part1(chart, transits, found, lang, person=person_of(data))
    analysis = RulesNarrator().narrate(chart, found, person_of(data), lang)
    return {
        "name": data.name, "lang": lang, "status": "ready",
        "birth": data.birth.model_dump(mode="json", include={"birth_date", "birth_time", "time_accuracy",
                                                              "place_name"}),
        "part1": part1, "sections": analysis.model_dump()["sections"],
    }  # fmt: skip


def main(tag: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 794, "height": 600}, device_scale_factor=1)
        for lang in ic.LANGS:
            doc = document(lang)
            html = render_html(doc, lang)
            shots = {s["id"]: s["title"] for s in doc["sections"] if s["id"] in ("career", "question_1", "question_2")}
            if any(b["id"].startswith("career_") for b in doc["part1"]["partb"]["blocks"]):
                shots["blocks"] = None
            for name, title in shots.items():
                page.set_content(html)
                page.evaluate(KEEP, title)
                page.locator("#shot").screenshot(path=OUT / f"{tag}_{name}_{lang}.png")
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1])
