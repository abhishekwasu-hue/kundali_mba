"""Screenshots of the M7 screens with made-up data: public site, assistant, referral and share cards.
Needs a migrated scratch database, the API on it (CORS_ORIGINS set to the web address) and the web build served:
    python tools/screenshots_m7.py http://127.0.0.1:8317 http://127.0.0.1:8318"""

import json
import os
import sys
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

from backend.app import db
from backend.app.consult.models import Astrologer
from backend.app.deps import issue_token
from backend.app.security import encrypt, keyed_hash, new_id

API, WEB = (a.rstrip("/") for a in sys.argv[1:3])
OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"
SIZES = {390: 844, 1280: 900}
NAMES = {"mr": "स्नेहा पाटील", "hi": "राहुल शर्मा", "en": "Anita Rao"}
QUESTIONS = {
    "mr": "कामात प्रगतीसाठी मी काय करावे?",
    "hi": "काम में प्रगति के लिए मुझे क्या करना चाहिए?",
    "en": "What should I do to grow at work?",
}


def call(path: str, body=None, token=""):
    request = urllib.request.Request(  # noqa: S310
        API + "/api/v1" + path, data=None if body is None else json.dumps(body).encode(),
        headers={"content-type": "application/json", "authorization": f"Bearer {token}"},
        method="GET" if body is None else "POST",
    )  # fmt: skip
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310
        text = response.read()
        return json.loads(text) if text else {}


def seed() -> None:
    with db.session() as s:
        for name in ("assistant", "referrals", "share_cards", "public_site", "consult_chat"):
            s.merge(db.FeatureFlag(name=name, enabled=True))
        user = db.User(id=new_id())
        s.add(user)
        s.flush()
        s.add(Astrologer(id=new_id(), user_id=user.id, status="approved", display_name="Sample astrologer (test data)",
                         experience_years=8, languages=",mr,hi,", skills=",vedic,career,"))  # fmt: skip
        s.commit()


def account(lang: str) -> tuple[str, str]:
    token = call("/auth/guest", {})["token"]
    call("/me/consents", {"purpose": "storage", "version": "1"}, token)
    birth = {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "Pune", "latitude": 18.5204,
             "longitude": 73.8567}  # fmt: skip
    pid = call("/profiles", {"name": NAMES[lang], "birth": birth}, token)["id"]
    call(f"/profiles/{pid}/ask", {"text": QUESTIONS[lang], "lang": lang, "topic": "career"}, token)
    with db.session() as s:
        user = s.query(db.User).order_by(db.User.created_at.desc()).first()
        address = f"shot-{lang}-{new_id()[:6]}@example.com"
        user.email_hash, user.email_enc = keyed_hash("email:" + address), encrypt(address)
        s.commit()
        return issue_token(s, user), pid


def shot(page, folder: str, name: str, width: int, errors: list) -> None:
    (OUT / folder).mkdir(parents=True, exist_ok=True)
    wide = page.evaluate("document.documentElement.scrollWidth")
    if wide > width:
        errors.append(f"{name} {width}: scrolls sideways ({wide}px)")
    page.screenshot(path=OUT / folder / f"{name}_{width}.jpg", type="jpeg", quality=65)


def main() -> None:
    seed()
    accounts = {lang: account(lang) for lang in NAMES}
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    errors: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        for width, height in SIZES.items():
            context = browser.new_context(viewport={"width": width, "height": height})
            page = context.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            for lang, paths in (("mr", ("", "panchang", "horoscope", "horoscope/leo", "astrologers", "learn/houses",
                                        "legal/terms", "kundli", "matching")), ("hi", ("", "horoscope/leo")),
                                ("en", ("", "panchang"))):  # fmt: skip
                for path in paths:
                    reply = page.goto(f"{API}/{lang}/{path}".rstrip("/"))
                    if reply.status != 200:
                        errors.append(f"{lang}/{path}: {reply.status}")
                    page.wait_for_load_state("networkidle")
                    shot(page, "public_site", f"{path.replace('/', '_') or 'home'}_{lang}", width, errors)
            context.close()
            for lang, (token, pid) in accounts.items():
                context = browser.new_context(viewport={"width": width, "height": height})
                prefs = {"lang": lang, "theme": "light" if width == 1280 else "dark", "token": token,
                         "signedIn": True, "horoscopeFor": pid}  # fmt: skip
                script = "for (const [k, v] of Object.entries(PREFS)) "
                script += "localStorage.setItem('flutter.' + k, JSON.stringify(v))"
                context.add_init_script(script.replace("PREFS", json.dumps(prefs)))
                page = context.new_page()
                page.on("pageerror", lambda e: errors.append(str(e)))
                for folder, name, route in (
                    ("assistant", "ask", f"/profiles/{pid}/ask"), ("engagement", "referral", "/referral"),
                    ("engagement", "horoscope_share", "/horoscope"),
                    ("engagement", "profile_share", f"/profiles/{pid}"),
                ):  # fmt: skip
                    page.goto(f"{WEB}/#{route}")
                    page.wait_for_load_state("networkidle")
                    page.wait_for_timeout(3000)
                    if name.endswith("_share"):
                        page.mouse.move(width / 2, height / 2)
                        page.mouse.wheel(0, 3000)
                        page.wait_for_timeout(800)
                    shot(page, folder, f"{name}_{lang}", width, errors)
                context.close()
        browser.close()
    png = urllib.request.urlopen(f"{API}/api/v1/share/horoscope/4.png?lang=mr", timeout=60).read()  # noqa: S310
    (OUT / "engagement" / "share_card_mr.png").write_bytes(png)
    if errors:
        raise SystemExit("\n".join(sorted(set(errors))))


if __name__ == "__main__":
    main()
