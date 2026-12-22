"""Screenshots of the web app at phone and desktop width, both themes, three languages.

Needs the API serving the built web app (see docs/RELEASE.md):  python tools/screenshots.py http://127.0.0.1:8000
"""

import json
import os
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip("/")
OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"
NAMES = {"mr": "स्नेहा पाटील", "hi": "राहुल शर्मा", "en": "Anita Rao"}
QUESTIONS = {
    "mr": "कामात प्रगतीसाठी मी काय करावे?",
    "hi": "काम में प्रगति के लिए मुझे क्या करना चाहिए?",
    "en": "What should I do to grow at work?",
}
SIZES = {"390": (390, 844), "1280": (1280, 900)}
PLACE = {"name": "Pune", "latitude": 18.5204, "longitude": 73.8567, "district": "Pune", "state": "Maharashtra",
         "country": "IN", "timezone": "Asia/Kolkata"}  # fmt: skip


def call(path: str, body=None, token=""):
    request = urllib.request.Request(  # noqa: S310
        BASE + "/api/v1" + path,
        data=None if body is None else json.dumps(body).encode(),
        headers={"content-type": "application/json", "authorization": f"Bearer {token}"},
        method="GET" if body is None else "POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310
        return json.load(response)


def sample(lang: str) -> tuple[str, str]:
    token = call("/auth/guest", {})["token"]
    body = {
        "name": NAMES[lang], "lang": lang, "consent_age": True, "consent_storage": True,
        "birth": {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "Pune", "latitude": 18.5204,
                  "longitude": 73.8567},
        "questions": [{"category": "career", "text": QUESTIONS[lang]}],
    }  # fmt: skip
    kundli = call("/kundli", body, token)["id"]
    for _ in range(60):
        if call(f"/kundli/{kundli}", token=token)["status"] == "ready":
            return token, kundli
        time.sleep(1)
    raise SystemExit("kundli did not become ready")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    errors: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        for lang in NAMES:
            token, kundli = sample(lang)
            draft = {"name": NAMES[lang], "day": "23", "month": "3", "year": "1989", "hour": "7", "minute": "45",
                     "pm": False, "time_accuracy": "exact", "place": PLACE, "lang": lang}  # fmt: skip
            for theme in ("dark", "light"):
                for width, (w, h) in SIZES.items():
                    context = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2)
                    prefs = {"lang": lang, "theme": theme, "token": token, "draft": json.dumps(draft)}
                    script = "for (const [k, v] of Object.entries(PREFS)) "
                    script += "localStorage.setItem('flutter.' + k, JSON.stringify(v))"
                    context.add_init_script(script.replace("PREFS", json.dumps(prefs)))
                    page = context.new_page()
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    for name, route in (("home", "/"), ("form", "/new"), ("result", f"/kundli/{kundli}")):
                        page.goto(f"{BASE}/#{route}")
                        page.wait_for_load_state("networkidle")
                        page.wait_for_timeout(2500)
                        page.screenshot(path=OUT / f"{name}_{lang}_{theme}_{width}.jpg", type="jpeg", quality=65)
                    context.close()
        browser.close()
    print("errors:", errors[:5])


if __name__ == "__main__":
    main()
