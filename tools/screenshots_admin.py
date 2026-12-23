"""Screenshots of the admin web app with made-up data. Point DATABASE_URL at an empty, migrated scratch database,
start the API on it, then:  python tools/screenshots_admin.py http://127.0.0.1:8000"""

import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from backend.app import db
from backend.app.consult.common import iso
from backend.app.deps import issue_token, staff_session
from backend.app.security import encrypt, keyed_hash, new_id
from backend.app.staff import models as s
from backend.app.staff.support import open_grievance

BASE = sys.argv[1].rstrip("/")
OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots" / "admin"
PAGES = ("dashboard", "users", "money", "tickets", "grievances", "flags", "settings", "audit")


def seed() -> dict:
    with db.session() as session:
        address = "admin@example.com"
        user = db.User(id=new_id(), email_hash=keyed_hash("email:" + address), email_enc=encrypt(address),
                       email_proven=True)  # fmt: skip
        session.add(user)
        session.flush()
        session.add(db.UserRole(user_id=user.id, role="admin"))
        ticket = s.Ticket(id=new_id(), user_id=user.id, category="grievance", subject_enc=encrypt("Sample ticket"))
        session.add(ticket)
        session.add(s.TicketMessage(ticket_id=ticket.id, user_id=user.id, body_enc=encrypt("Sample message")))
        open_grievance(session, "", "Sample grievance received by letter", "letter")
        session.commit()
        print("seeded at", iso(db.now()))
        return {"token": issue_token(session, user), "second": staff_session(user)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    signed = seed()
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    errors: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        for width, height in ((390, 844), (1280, 900)):
            for lang in ("mr", "hi", "en"):
                context = browser.new_context(viewport={"width": width, "height": height})
                page = context.new_page()
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                page.add_init_script(f"localStorage.setItem('admin_lang', '{lang}')")
                page.goto(f"{BASE}/admin")
                page.wait_for_load_state("networkidle")
                if lang == "en":
                    page.screenshot(path=OUT / f"signin_{lang}_{width}.jpg", type="jpeg", quality=65)
                script = f"for (const [k, v] of Object.entries({json.dumps(signed)})) sessionStorage.setItem(k, v)"
                page.evaluate(script)
                for name in PAGES if lang == "en" else ("dashboard", "users"):
                    page.goto(f"{BASE}/admin#{name}")
                    page.reload()
                    page.wait_for_load_state("networkidle")
                    wide = page.evaluate("document.documentElement.scrollWidth")
                    if wide > width:
                        errors.append(f"{name} {lang} {width}: scrolls sideways ({wide}px)")
                    page.screenshot(path=OUT / f"{name}_{lang}_{width}.jpg", type="jpeg", quality=65, full_page=False)
                context.close()
        browser.close()
    if errors:
        raise SystemExit("\n".join(sorted(set(errors))))


if __name__ == "__main__":
    main()
