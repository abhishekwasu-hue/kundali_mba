"""Money and consultation flows against a running local stack. Run it through tools/e2e_stack.py, which sets the
environment (fake gateway, flags, database, API log).

In the browser: sign-in by email code, the free screens, the report library, the wallet, and a chat session between
two people (accept, message, end). Set up and checked over HTTP: admin price, payment webhooks, astrologer approval,
review, dispute, refund and payout.
"""

import itertools
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
from datetime import timedelta
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from sqlalchemy import update

from backend.app import db
from backend.app.consult.models import Earning
from backend.app.money import gateway

ROOT = Path(__file__).resolve().parents[1]
API, WEB = (a.rstrip("/") for a in sys.argv[1:3])
T = json.loads((ROOT / "app" / "lib" / "l10n" / "app_en.arb").read_text(encoding="utf-8"))
NAMES = json.loads((ROOT / "backend" / "i18n" / "en.json").read_text(encoding="utf-8"))
BIRTH = {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "Pune", "latitude": 18.5204,
         "longitude": 73.8567}  # fmt: skip
counter = itertools.count()


def call(path: str, body=None, token="", method="", headers=None, raw=False):
    data = body if isinstance(body, bytes) else None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(  # noqa: S310 - local stack
        API + "/api/v1" + path, data=data, method=method or ("GET" if body is None else "POST"),
        headers={"content-type": "application/json", "authorization": f"Bearer {token}",
                 "Idempotency-Key": f"e2e-{time.time_ns()}-{next(counter)}", **(headers or {})},
    )  # fmt: skip
    try:
        with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310
            content = response.read()
    except urllib.error.HTTPError as e:
        raise AssertionError(f"{path}: {e.code} {e.read()[:300]!r}") from None
    return content if raw else json.loads(content) if content else {}


def codes() -> list[str]:
    log = Path(os.environ["E2E_API_LOG"]).read_text(errors="replace")
    return re.findall(r"development sign-in code: (\d+)", log)


def new_code(before: int) -> str:
    for _ in range(50):
        found = codes()
        if len(found) > before:
            return found[-1]
        time.sleep(0.2)
    raise AssertionError("no sign-in code in the API log")


def sign_in(address: str) -> str:
    before = len(codes())
    call("/auth/otp/request", {"email": address})
    token = call("/auth/otp/verify", {"email": address, "code": new_code(before)})["token"]
    call("/me", {"age_confirmed": True}, token, method="PATCH")
    return token


def pay(intent: dict) -> None:
    payment = {"id": f"pay_{time.time_ns()}", "order_id": intent["gateway"]["order_id"],
               "amount": intent["amount_paise"], "currency": "INR"}  # fmt: skip
    body = json.dumps({"event": "payment.captured", "payload": {"payment": {"entity": payment}}}).encode()
    headers = {"x-razorpay-signature": gateway.get_gateway().sign(body), "x-razorpay-event-id": payment["id"]}
    call("/webhooks/razorpay", body, headers=headers)


def until(read, wanted, what: str, seconds: int = 90):
    for _ in range(seconds * 2):
        value = read()
        if wanted(value):
            return value
        time.sleep(0.5)
    raise AssertionError(f"timed out: {what}: {value}")


class Window:
    """One person's browser at phone width."""

    def __init__(self, browser, token: str = ""):
        self.context = browser.new_context(viewport={"width": 390, "height": 1400})
        stored = {"lang": "en"} | ({"token": token, "signedIn": True} if token else {})
        self.context.add_init_script(
            f"for (const [k, v] of Object.entries({json.dumps(stored)})) "
            "if (!localStorage.getItem('flutter.' + k)) localStorage.setItem('flutter.' + k, JSON.stringify(v))"
        )
        self.page = self.context.new_page()
        self.errors: list[str] = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.on("response", lambda r: r.status >= 500 and self.errors.append(f"{r.status} {r.url}"))

    def open(self, route: str) -> None:
        self.page.goto(f"{WEB}/#{route}")
        placeholder = self.page.locator("flt-semantics-placeholder")
        placeholder.or_(self.page.locator("flt-semantics").first).first.wait_for(state="attached", timeout=30000)
        if placeholder.count():
            placeholder.dispatch_event("click")

    def see(self, text: str) -> None:
        # Flutter puts a label either in the element's text or in its aria-label
        found = self.page.get_by_text(text).or_(self.page.get_by_label(text))
        try:
            expect(found.first).to_be_attached(timeout=20000)
        except AssertionError:
            self.page.screenshot(path=os.environ.get("SHOT", str(Path(tempfile.gettempdir()) / "e2e-failure.png")))
            print("not shown:", text, "on", self.page.url)
            raise

    def press(self, label: str | re.Pattern, role: str = "button", last: bool = False) -> None:
        # click the screen position, as a finger would: Flutter's accessibility layer overlaps elements
        found = self.page.get_by_role(role, name=label, exact=isinstance(label, str) and role != "textbox")
        target = found.last if last else found.first
        target.wait_for(timeout=20000)
        box = target.bounding_box()
        self.page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)

    def type_into(self, label: str, value: str) -> None:
        # focus, not a click: the field's semantics node can cover its neighbours
        self.page.get_by_role("textbox", name=label).first.focus()
        self.page.wait_for_timeout(300)
        self.page.keyboard.type(value, delay=20)
        self.page.wait_for_timeout(300)

    def close(self) -> None:
        assert not self.errors, self.errors[:3]
        self.context.close()


def ui_sign_in(browser) -> None:
    w = Window(browser)
    w.open("/signin")
    before = len(codes())
    w.type_into(T["email"], "screen@example.com")
    w.press(T["acceptNotice"], "checkbox")
    w.press(T["sendCode"])
    w.type_into(T["code"], new_code(before))
    w.press(T["verify"])
    w.see("screen@example.com")
    w.close()
    print("OK: sign-in by email code on screen")


def ui_free_screens(browser) -> None:
    routes = ("/panchang", "/panchang/month", "/festivals", "/horoscope", "/matching", "/muhurta", "/learn")
    w = Window(browser)
    for route in routes:
        w.open(route)
        w.page.wait_for_load_state("networkidle")
        w.page.wait_for_timeout(1500)
        expect(w.page.get_by_text(NAMES["somethingWrong"])).to_have_count(0)
        assert not w.errors, (route, w.errors[:3])
    w.close()
    print("OK: free screens open:", " ".join(routes))


def report(browser, admin: str, user: str) -> None:
    call("/admin/billing/prices", {"kind": "report", "id": "career", "price_paise": 19900}, admin, method="PUT")
    call("/me/consents", {"purpose": "storage", "version": "1"}, user)
    profile = call("/profiles", {"name": "Anita Rao", "birth": BIRTH}, user)["id"]
    body = {"report_id": "career", "profile_ids": [profile], "platform": "web", "lang": "en"}
    order = call("/reports/orders", body, user)
    pay(order["payment"])
    order_id = order["order"]["id"]
    until(lambda: call(f"/reports/orders/{order_id}", token=user), lambda o: o.get("status") == "ready", "report")
    assert call(f"/reports/orders/{order_id}/pdf", token=user, raw=True)[:4] == b"%PDF"
    w = Window(browser, user)
    w.open("/reports/library")
    w.see(NAMES["reportCareer"])
    w.close()
    print("OK: buy a report (fake gateway) -> ready -> PDF -> library")


def detailed_report(browser, admin: str, user: str) -> None:
    call("/admin/billing/prices", {"kind": "report", "id": "detailed", "price_paise": 29900}, admin, method="PUT")
    profile = call("/profiles", {"name": "Asha Test", "birth": BIRTH}, user)["id"]
    body = {"report_id": "detailed", "profile_ids": [profile], "platform": "web", "lang": "en",
            "chart_style": "south", "kp": True, "lalkitab": False}  # fmt: skip
    order = call("/reports/orders", body, user)
    pay(order["payment"])
    order_id = order["order"]["id"]
    until(lambda: call(f"/reports/orders/{order_id}", token=user), lambda o: o.get("status") == "ready", "detailed")
    document = call(f"/reports/orders/{order_id}/document", token=user)
    assert document["chart_style"] == "south" and document["sections"], "no document"
    assert call(f"/reports/orders/{order_id}/pdf", token=user, raw=True)[:4] == b"%PDF"
    w = Window(browser, user)
    w.open(f"/reports/document/{order_id}")
    w.see(NAMES["dpWhatTells"])
    w.close()
    print("OK: detailed report -> document on screen -> PDF")


def consultation(browser, admin: str, user: str) -> None:
    astro = sign_in("astro@example.com")
    application = {"display_name": "Test Astrologer", "experience_years": 5, "systems": ["parashari"],
                   "languages": ["en"], "skills": ["vedic"],
                   "sample_work": "A plain reading of a chart. " * 3}  # fmt: skip
    astro_id = call("/astrologer/application", application, astro)["id"]
    charts = call("/astrologer/test", token=astro)["charts"]
    answers = [{"chart_id": c["id"], "text": "This period asks for patience, it seems."} for c in charts]
    call("/astrologer/test", {"answers": answers}, astro)
    path = f"/admin/astrologers/{astro_id}"
    call(f"{path}/test-review", {"scores": dict.fromkeys(("accuracy", "reasoning", "clarity", "ethics"), 5)}, admin)
    call(f"{path}/interview", {"at": "2027-01-05T10:00:00Z"}, admin)
    call("/astrologer/agreement", {"version": "1", "accept": True}, astro)
    call(f"{path}/decision", {"action": "approve", "reason": "e2e"}, admin)
    call("/astrologer/payout-account", {"email": "astro@example.com", "phone": "9800000000"}, astro)
    call("/astrologer/rates", {"chat": 2000}, astro, method="PUT")
    call("/astrologer/status", {"online": True}, astro, method="PUT")

    body = {"product": "wallet_recharge", "amount_paise": 50000, "platform": "web"}
    quote = call("/quotes", body, user)["id"]
    pay(call("/me/wallet/recharges", {"quote_id": quote}, user))
    until(lambda: call("/me/wallet", token=user), lambda v: v["balance_paise"] == 50000, "recharge")
    wallet = Window(browser, user)
    wallet.open("/wallet")
    wallet.see("500")
    wallet.close()
    print("OK: recharge the wallet")

    session = call("/sessions", {"astrologer_id": astro_id, "platform": "web"}, user)["id"]
    state = lambda: call(f"/sessions/{session}", token=user)["state"]  # noqa: E731
    client, seller = Window(browser, user), Window(browser, astro)
    client.open(f"/consult/session/{session}")
    seller.open(f"/consult/session/{session}")
    seller.press(T["acceptRequest"])
    until(state, lambda s: s == "active", "session active")
    client.type_into(T["messageHint"], "Hello from the user")
    client.page.keyboard.press("Enter")
    seller.see("Hello from the user")
    client.page.wait_for_timeout(2000)  # something to bill
    client.press(T["endSession"])
    client.page.wait_for_timeout(800)
    client.press(T["endSession"], last=True)  # the confirmation
    until(state, lambda s: s == "ended", "session end")
    client.close()
    seller.close()
    print("OK: chat session on two screens: request -> accept -> message -> end")

    call(f"/sessions/{session}/review", {"stars": 4, "text": "clear"}, user)
    spent = 50000 - call("/me/wallet", token=user)["balance_paise"]
    assert spent > 0, "nothing was billed"
    dispute = call(f"/sessions/{session}/dispute", {"reason": "e2e dispute"}, user)["id"]
    call(f"/admin/disputes/{dispute}/resolve", {"refund_paise": spent // 2, "note": "checked"}, admin)
    assert call("/me/wallet", token=user)["balance_paise"] == 50000 - spent + spent // 2
    print("OK: review -> dispute -> refund to the wallet")

    with db.session() as s:  # the dispute window (days) is skipped, only in this scratch database
        s.execute(update(Earning).values(available_at=db.now() - timedelta(minutes=1)))
        s.commit()
    made = call("/admin/payouts/run", {}, admin)["payout_ids"]
    assert len(made) == 1, made
    call(f"/admin/payouts/{made[0]}/release", {}, admin)
    assert call("/astrologer/earnings", token=astro)
    print("OK: earnings -> payout run -> release (fake gateway)")


def main() -> None:
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        ui_sign_in(browser)
        ui_free_screens(browser)
        admin, user = sign_in("owner@example.com"), sign_in("user@example.com")
        report(browser, admin, user)
        detailed_report(browser, admin, user)
        consultation(browser, admin, user)
        browser.close()


if __name__ == "__main__":
    main()
