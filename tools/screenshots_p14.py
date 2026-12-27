"""Change order 14: the detailed patrika of an invented chart, as the PDF pages and as a phone would show the HTML.

    python tools/screenshots_p14.py [--styles]     # docs/screenshots/p14/*.png
"""

import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402

from backend.app.detailed.render import render_html, render_pdf  # noqa: E402
from engine.constants import PLANETS  # noqa: E402

OUT = ROOT / "docs" / "screenshots" / "p14"
VARGAS = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)


def _chart(seed: int) -> dict:
    cells: list[list[dict]] = [[] for _ in range(12)]
    for i, planet in enumerate(PLANETS):
        # several planets together in some signs, as real charts have
        sign = (seed * (i % 4 + 1) + i // 3) % 12
        flags = {"retrograde": i in (3, 6), "combust": i == 3, "exalted": i == 0 and sign == 0}
        cells[sign].append({"id": planet, **flags})
    return {"lagna_sign": seed % 12, "planets_by_sign": cells}


def sample(style: str = "north") -> dict:
    """The contract fixture plus a cover, sixteen varga charts, a very wide table and a long table."""
    base = json.loads((ROOT / "backend/tests/fixtures/detailed_document.json").read_text(encoding="utf-8"))
    charts = copy.deepcopy(base["sections"][0])
    cover = {"id": "cover", "title": "मुखपृष्ठ", "intro": [], "blocks": [
        {"type": "kv", "rows": [["नाव", "नमुना"], ["जन्मस्थान", "पुणे (१८.५२, ७३.८६)"], ["अयनांश", "२४°०८′"]]}]}
    signs = ["मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तूळ", "वृश्चिक", "धनु"]
    vargas = {"id": "vargas", "title": "षोडशवर्ग", "intro": ["सोळा वर्ग कुंडल्या.", "एका पानावर चार."], "blocks": [
        {"type": "grid", "columns": 2, "items": [
            {"type": "chart", "title": f"D{v}", "chart": _chart(v), "mark": "लग्न ±५ मिनिटांत बदलते" if v == 60 else None}
            for v in VARGAS]},
        {"type": "table", "caption": "ग्रह × वर्ग राशी", "wide": True,
         "head": ["ग्रह"] + [f"D{v}" for v in VARGAS],
         "rows": [[p] + [signs[(i + v) % 9] for v in VARGAS] for i, p in enumerate(["सूर्य", "चंद्र", "मंगळ", "बुध"])]},
    ]}
    long = {"id": "dashas", "title": "दशा", "intro": ["विंशोत्तरी दशा."], "blocks": [
        {"type": "table", "caption": "अंतर्दशा", "head": ["महादशा", "अंतर्दशा", "आरंभ", "समाप्ती"],
         "rows": [["शनी", "बुध", "०१/०१/२०२७", "०१/०१/२०२९"]] * 70},
        {"type": "grid", "columns": 2, "items": [
            {"type": "chart", "title": "SAV", "chart": {"lagna_sign": 3, "planets_by_sign": [[] for _ in range(12)]},
             "points": [28, 30, 25, 22, 31, 27, 29, 26, 33, 30, 21, 28]}]},
    ]}
    kp = {"id": "kp", "title": "के.पी.", "intro": ["के.पी. विश्लेषण."], "system": "kp",
          "blocks": [{"type": "note", "text": "तपशील."}]}
    return {**base, "chart_style": style, "sections": [cover, charts, vargas, long, kp]}


def main(styles: bool = False) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    with tempfile.TemporaryDirectory() as folder:
        for style in ("north", "south", "east") if styles else ("north",):
            path = Path(folder) / f"{style}.pdf"
            path.write_bytes(render_pdf(sample(style)))
            pages = ["-f", "3", "-l", "4"] if style != "north" else []
            subprocess.run(["pdftoppm", "-r", "55", "-png", *pages, str(path), str(OUT / f"pdf_{style}")], check=True)  # noqa: S603, S607
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 390, "height": 800})
        page.set_content(render_html(sample()))
        for section in ("charts", "vargas"):
            page.locator(f"#sec-{section}").screenshot(path=OUT / f"phone_{section}.png")
        browser.close()


if __name__ == "__main__":
    main("--styles" in sys.argv)
