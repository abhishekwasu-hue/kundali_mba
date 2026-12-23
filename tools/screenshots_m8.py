"""Screenshots of the M8 screens with made-up data: goods, puja booking, live sessions and orders.
Needs a migrated scratch database, the API on it (CORS_ORIGINS set to the web address) and the web build served:
    python tools/screenshots_m8.py http://127.0.0.1:8327 http://127.0.0.1:8328"""

import json
import os
import sys
import urllib.request
from datetime import timedelta
from pathlib import Path

from playwright.sync_api import sync_playwright

from backend.app import db
from backend.app.consult.models import Astrologer
from backend.app.deps import issue_token
from backend.app.security import encrypt, keyed_hash, new_id
from backend.app.store import orders
from backend.app.store.models import LiveSession, PujaSlot, StoreItem

API, WEB = (a.rstrip("/") for a in sys.argv[1:3])
OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots" / "store"
SIZES = {390: 844, 1280: 900}


def words(mr: str, hi: str, en: str) -> str:
    return json.dumps({"mr": mr, "hi": hi, "en": en}, ensure_ascii=False)


ABOUT = words("नमुना माहिती (चाचणी डेटा).", "नमूना विवरण (परीक्षण डेटा).", "Sample description (test data).")


def seed() -> None:
    with db.session() as s:
        for name in ("store", "puja", "live_sessions"):
            s.merge(db.FeatureFlag(name=name, enabled=True))
        host = db.User(id=new_id())
        s.add(host)
        astro = Astrologer(id=new_id(), user_id=host.id, status="approved", display_name="Sample host (test data)",
                           languages=",mr,", skills=",vedic,")  # fmt: skip
        s.add(astro)
        s.add(StoreItem(id=new_id(), kind="physical", price_paise=25000, stock=5, active=True, about=ABOUT,
                        names=words("पितळी दिवा", "पीतल का दीया", "Brass lamp")))  # fmt: skip
        puja = StoreItem(id=new_id(), kind="puja", price_paise=110000, active=True, about=ABOUT,
                         names=words("सत्यनारायण पूजा", "सत्यनारायण पूजा", "Satyanarayan puja"))  # fmt: skip
        s.add(puja)
        for days in (3, 10):
            s.add(PujaSlot(id=new_id(), item_id=puja.id, starts_at=db.now() + timedelta(days=days), capacity=5))
        for price in (0, 9900):
            s.add(LiveSession(id=new_id(), host_astrologer_id=astro.id, starts_at=db.now() + timedelta(days=2),
                              duration_minutes=45, capacity=50, price_paise=price, about=ABOUT,
                              titles=words("ध्यान सत्र", "ध्यान सत्र", "Meditation session")))  # fmt: skip
        s.commit()


def account(lang: str) -> str:
    with db.session() as s:
        address = f"shot-{lang}-{new_id()[:6]}@example.com"
        user = db.User(id=new_id(), email_hash=keyed_hash("email:" + address), email_enc=encrypt(address),
                       age_confirmed_at=db.now())  # fmt: skip
        s.add(user)
        s.flush()
        item = s.query(StoreItem).filter_by(kind="physical").first()
        line = {"item_id": item.id, "name": orders.names(item, lang), "qty": 1, "unit_paise": item.price_paise}
        row = orders.create(s, user.id, "physical", "", [line], None)
        row.status = "paid"
        s.commit()
        return issue_token(s, user)


def main() -> None:
    seed()
    accounts = {lang: account(lang) for lang in ("mr", "hi", "en")}
    OUT.mkdir(parents=True, exist_ok=True)
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    errors: list[str] = []
    urllib.request.urlopen(f"{API}/api/health", timeout=30)  # noqa: S310
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        for width, height in SIZES.items():
            for lang, token in accounts.items():
                context = browser.new_context(viewport={"width": width, "height": height})
                prefs = {"lang": lang, "theme": "light" if width == 1280 else "dark", "token": token,
                         "signedIn": True}  # fmt: skip
                script = "for (const [k, v] of Object.entries(PREFS)) "
                script += "localStorage.setItem('flutter.' + k, JSON.stringify(v))"
                context.add_init_script(script.replace("PREFS", json.dumps(prefs)))
                page = context.new_page()
                page.on("pageerror", lambda e: errors.append(str(e)))
                for name, route in (("shop", "/store"), ("puja", "/puja"), ("live", "/live"),
                                    ("orders", "/store/orders")):  # fmt: skip
                    page.goto(f"{WEB}/#{route}")
                    page.wait_for_load_state("networkidle")
                    page.wait_for_timeout(3000)
                    wide = page.evaluate("document.documentElement.scrollWidth")
                    if wide > width:
                        errors.append(f"{name} {width}: scrolls sideways ({wide}px)")
                    page.screenshot(path=OUT / f"{name}_{lang}_{width}.jpg", type="jpeg", quality=65)
                context.close()
        browser.close()
    if errors:
        raise SystemExit("\n".join(sorted(set(errors))))


if __name__ == "__main__":
    main()
