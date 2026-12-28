"""Change order 18: the order form of the complete patrika on a phone and a desktop, with an invented person.

    flutter build web            # in app/
    python tools/screenshots_p18.py     # docs/review/complete_patrika/order_form_*.jpg

The web build is served as it is; the API replies are fixed here, so no server or database is needed.
"""

import functools
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "app" / "build" / "web"
OUT = ROOT / "docs" / "review" / "complete_patrika"
SIZES = {"phone": (390, 844, 2), "desktop": (1280, 900, 1)}
PROFILE = {
    "id": "p1", "name": "नमुना व्यक्ती", "gender": "female", "relation": "self", "permission_confirmed": False,
    "daily_horoscope": False, "karma": {}, "questions": [],
    "birth": {"birth_date": "1990-04-12", "birth_time": "07:45:00", "time_accuracy": "exact", "place_name": "Pune",
              "latitude": 18.52, "longitude": 73.86},
    "complete": {
        "education": "वाणिज्य पदवी", "profession": "लेखापाल", "experience_years": 9, "current_role": "व्यवस्थापक",
        "employer_type": "job", "family_business": {"kind": "किराणा दुकान", "run_by": "वडील", "wish": "expand"},
        "country": "भारत", "abroad": "planning", "marital_status": "married", "spouse_profession": "शिक्षक",
        "children_count": 1, "children_birth_years": [2019], "trading": "learning", "trading_years": 1,
        "events": [{"kind": "first_job", "year": 2012, "month": 7}, {"kind": "marriage", "year": 2016, "month": 5}],
        "questions": ["पुढील तीन वर्षांत परदेशात जाणे जमेल का?"],
        "compare": {"lagna_sign": 0, "lagna_degree": 12.5, "moon_nakshatra": 3, "balance_lord": "moon",
                    "balance_years": 4, "balance_months": 2, "balance_days": 12},
    },
}  # fmt: skip
REPLIES = {
    "/meta": {"max_questions": 5, "free_sections": "*", "features": ["paid_reports", "report_complete"]},
    "/me": {"age_confirmed": True},
    "/me/wallet": {"balance_paise": 0, "lots": []},
    "/profiles": {"profiles": [PROFILE]},
    "/reports/catalogue": {"items": [{"id": "complete", "name": "reportComplete", "about": "reportCompleteAbout",
                                      "price_paise": 100, "max_questions": 0, "on_sale": True}]},
}  # fmt: skip


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def reply(route) -> None:
    path = route.request.url.split("/api/v1", 1)[1].split("?")[0]
    if path in REPLIES:
        route.fulfill(json=REPLIES[path])
    else:
        route.fulfill(status=404, json={})


def shoot(page: Page, name: str, size: str) -> None:
    page.wait_for_timeout(1500)
    page.screenshot(path=OUT / f"order_form_{size}_{name}.jpg", type="jpeg", quality=60)


def main() -> None:
    if not (WEB / "index.html").exists():
        raise SystemExit("build the web app first: cd app && flutter build web")
    OUT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(WEB)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    errors: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        for size, (width, height, scale) in SIZES.items():
            context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=scale)
            prefs = {"lang": "mr", "theme": "light", "token": "t", "signedIn": True}
            script = "for (const [k, v] of Object.entries(PREFS)) "
            script += "localStorage.setItem('flutter.' + k, JSON.stringify(v))"
            context.add_init_script(script.replace("PREFS", json.dumps(prefs)))
            page = context.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route("**/api/v1/**", reply)
            page.goto(f"{base}/#/reports/order/complete")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(4000)
            # the app draws on a canvas: its semantics tree gives the elements a script can press
            page.locator("flt-semantics-placeholder").dispatch_event("click")
            shoot(page, "1", size)
            page.get_by_text("अधिक माहिती (ऐच्छिक)").first.click()
            page.wait_for_timeout(1500)
            page.mouse.move(width / 2, height / 2)
            for number in range(2, 12):
                shoot(page, str(number), size)
                before = page.screenshot()
                page.mouse.wheel(0, (height - 180) * scale)
                page.wait_for_timeout(800)
                if page.screenshot() == before:
                    break
            context.close()
        browser.close()
    server.shutdown()
    print("errors:", errors[:5])


if __name__ == "__main__":
    main()
