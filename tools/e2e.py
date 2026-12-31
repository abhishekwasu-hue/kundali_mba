"""End to end in the real web app: type the form, pick the place, generate, download the PDF, in three languages.

    python tools/e2e.py http://127.0.0.1:8000
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = sys.argv[1].rstrip("/")


def strings(lang: str) -> dict:
    return json.loads((ROOT / "backend" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))


def run(browser, lang: str) -> None:
    t = strings(lang)
    context = browser.new_context(viewport={"width": 390, "height": 1800}, accept_downloads=True)
    context.add_init_script(
        "if (!localStorage.getItem('flutter.lang')) localStorage.setItem('flutter.lang', JSON.stringify('%s'))" % lang  # noqa: UP031
    )
    page = context.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"{BASE}/#/new")
    page.locator("flt-semantics-placeholder").dispatch_event("click")

    def press(label: str, role: str = "button") -> None:
        # click the screen position, as a finger would: Flutter's accessibility layer overlaps elements
        target = page.get_by_role(role, name=label, exact=isinstance(label, str)).first
        try:
            target.wait_for(timeout=15000)
        except Exception:
            page.screenshot(path=os.environ.get("SHOT", str(Path(tempfile.gettempdir()) / "e2e-failure.png")))
            print("not found:", role, label)
            raise
        box = target.bounding_box()
        page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)

    def type_into(label: str, value: str) -> None:
        page.get_by_role("textbox", name=label).first.click()
        page.wait_for_timeout(200)
        page.keyboard.type(value, delay=30)
        page.wait_for_timeout(200)

    type_into(t["fullName"], "Asha Rao")
    for label, value in ((t["day"], "5"), (t["month"], "11"), (t["year"], "1991"), (t["hour"], "6"),
                         (t["minute"], "20")):  # fmt: skip
        type_into(label, value)
    press(t["am"], "checkbox")
    type_into(t["birthPlace"], "Nashik")
    press(re.compile("Maharashtra|महाराष्ट्र"))
    expect(page.get_by_text(t["yourLagna"].split("{")[0].strip()).first).to_be_visible(timeout=15000)
    for _ in range(2):
        press(t["next"])
        page.wait_for_timeout(500)
    press(t["ex1"])
    press(t["next"])
    page.wait_for_timeout(500)
    press(t["consentAge"], "checkbox")
    press(t["consentStore"], "checkbox")
    press(t["generate"])
    expect(page.get_by_role("button", name=t["downloadPdf"])).to_be_visible(timeout=60000)
    # the PDF opens in a new tab (headless Chromium then downloads it), so watch for the request
    with context.expect_event("request", lambda r: "/pdf?" in r.url) as wanted:
        press(t["downloadPdf"])
    url = wanted.value.url
    response = context.request.get(url)
    assert response.ok and response.body()[:4] == b"%PDF", response.status
    assert not errors, errors[:3]
    print(lang, "OK: form -> lagna shown -> report -> PDF", len(response.body()), "bytes")
    context.close()


def main() -> None:
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        for lang in ("mr", "hi", "en"):
            run(browser, lang)
        browser.close()


if __name__ == "__main__":
    main()
