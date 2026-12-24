"""The real web app against the real API: screenshots of every Vastu screen, and the sample reports.

    cd app && flutter build web --release --no-web-resources-cdn --dart-define=API_BASE=http://127.0.0.1:8417/api/v1
    python tools/screenshots_vastu.py postgresql+pg8000://USER:PASSWORD@127.0.0.1:5432/vastu_e2e

The database is WIPED (same rules as tools/e2e_stack.py). All people and properties here are made up. Screenshots go
to docs/screenshots/vastu/, the report as PDF and Markdown in three languages to docs/review/vastu/."""

import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import timedelta
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from e2e_stack import API, PLACES, WEB, environment, wait  # noqa: E402
from review_generate import markdown_of  # noqa: E402

SHOTS = ROOT / "docs" / "screenshots" / "vastu"
REVIEW = ROOT / "docs" / "review" / "vastu"
SIZES = {1280: 900, 390: 844, 360: 740}
T = json.loads((ROOT / "app" / "lib" / "l10n" / "app_mr.arb").read_text(encoding="utf-8"))
BIRTH = {"birth_date": "1990-08-15", "birth_time": "10:30", "place_name": "Pune", "latitude": 18.5204,
         "longitude": 73.8567}  # fmt: skip
FLAGS = {"vastu": True, "vastu_report": True, "vastu_experts": True, "consult_chat": True, "muhurta": True}


def room(kind: str, x1: float, y1: float, x2: float, y2: float) -> dict:
    return {"type": kind, "polygon": [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]}


PLAN = {
    "units": "ft", "north_deg": 0, "outline": [[0, 0], [30, 0], [30, 40], [0, 40]],
    "rooms": [room("kitchen", 20, 30, 30, 40), room("puja", 22, 0, 30, 8), room("master_bedroom", 0, 28, 12, 40),
              room("toilet", 0, 0, 6, 8), room("living", 8, 8, 22, 24)],
    "entrance": {"point": [15, 0]}, "water": [{"point": [27, 3]}], "trees": [{"species": "peepal", "point": [33, 10]}],
    "slope_down": "NE",
}  # fmt: skip


def call(path: str, body=None, token: str = "", method: str = "") -> dict:
    headers = {"Content-Type": "application/json"} | ({"Authorization": f"Bearer {token}"} if token else {})
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(f"{API}/api/v1{path}", data=data, headers=headers, method=method or None)  # noqa: S310
    try:
        with urllib.request.urlopen(request, timeout=120) as reply:  # noqa: S310 - local address
            raw = reply.read()
            return raw if reply.headers["content-type"] == "application/pdf" else json.loads(raw or "{}")
    except urllib.error.HTTPError as error:
        raise SystemExit(f"{method or 'GET/POST'} {path}: {error.code} {error.read()[:300]}") from error


def seed() -> dict:
    """A client with a property, and an expert with whom it is shared."""
    from backend.app import db
    from backend.app.consult.models import Astrologer, ConsultSession
    from backend.app.deps import issue_token
    from backend.app.security import encrypt, keyed_hash, new_id

    with db.session() as s:
        people = {}
        for who in ("client", "expert"):
            address = f"vastu-{who}@example.com"
            user = db.User(id=new_id(), email_hash=keyed_hash("email:" + address), email_enc=encrypt(address),
                           age_confirmed_at=db.now())  # fmt: skip
            s.add(user)
            s.flush()
            people[who] = (user.id, issue_token(s, user))
        astrologer = Astrologer(id=new_id(), user_id=people["expert"][0], status="approved", languages=",mr,",
                                skills=",vastu,", display_name="नमुना तज्ज्ञ (चाचणी)")  # fmt: skip
        session = ConsultSession(id=new_id(), user_id=people["client"][0], astrologer_id=astrologer.id,
                                 state="requested", rate_paise=1000, hold_paise=10000)  # fmt: skip
        s.add_all([astrologer, session])
        s.commit()
        state = {"token": people["client"][1], "expert": people["expert"][1], "session": session.id}

    token = state["token"]
    call("/me/consents", {"purpose": "storage", "version": "1"}, token)
    owner = call("/profiles", {"name": "रोहन (नमुना)", "birth": BIRTH}, token)["id"]
    home = {"type": "house", "name": "आमचे घर (नमुना)", "place_name": "Pune", "latitude": 18.5204,
            "longitude": 73.8567, "owner_profile_id": owner, "year": 2015, "floor": 0, "entrance_facing": "N",
            "consent": True}  # fmt: skip
    pid = call("/vastu/properties", home, token)["id"]
    call(f"/vastu/properties/{pid}/plans/0", {"version": 0, "plan": PLAN}, token, "PUT")
    call(f"/vastu/properties/{pid}/compass", {"readings": [{"heading": h, "accuracy": 5} for h in (1, 2, 0)]}, token)
    call(f"/vastu/properties/{pid}/share", {"session_id": state["session"], "consent": True}, token)
    with db.session() as s:  # the expert takes the session before seeing anything
        s.get(ConsultSession, state["session"]).accepted_at = db.now()
        s.commit()
    call(f"/vastu/shares/{state['session']}/notes",
         {"text": "ईशान्य कोपरा मोकळा आणि स्वच्छ ठेवा."}, state["expert"])  # fmt: skip
    return state | {"property": pid}


def samples(state: dict) -> None:
    from backend.app import db
    from backend.app.vastu import report
    from backend.app.vastu.models import VastuProperty

    REVIEW.mkdir(parents=True, exist_ok=True)
    for lang in ("mr", "hi", "en"):
        pdf = call(f"/vastu/properties/{state['property']}/report/pdf?demo=1&lang={lang}", token=state["token"])
        (REVIEW / f"vastu_{lang}.pdf").write_bytes(pdf)
        with db.session() as s:
            row = s.get(VastuProperty, state["property"])
            me = s.get(db.User, row.user_id)
            html = report.render_html(report.report_data(s, me, row, lang, None), lang)
        (REVIEW / f"vastu_{lang}.md").write_text(markdown_of(html), encoding="utf-8")


class Window:
    def __init__(self, browser, width: int, theme: str, token: str):
        self.width, self.suffix = width, f"{theme}_{width}"
        self.context = browser.new_context(viewport={"width": width, "height": SIZES[width]})
        prefs = {"lang": "mr", "theme": theme, "token": token, "signedIn": True}
        self.context.add_init_script(
            f"for (const [k, v] of Object.entries({json.dumps(prefs)})) "
            "if (location.protocol.startsWith('http')) localStorage.setItem('flutter.' + k, JSON.stringify(v))"
        )
        self.page = self.context.new_page()
        self.errors: list[str] = []
        self.page.on("pageerror", lambda e: self.errors.append(f"page error: {e}"))
        self.page.on("response", lambda r: r.status >= 400 and self.errors.append(f"{r.status} {r.url}"))

    def open(self, route: str) -> None:
        self.page.goto("about:blank")
        self.page.goto(f"{WEB}/#{route}")
        placeholder = self.page.locator("flt-semantics-placeholder")
        placeholder.or_(self.page.locator("flt-semantics").first).first.wait_for(state="attached", timeout=30000)
        if placeholder.count():
            placeholder.dispatch_event("click")
        self.settle()

    def settle(self, ms: int = 2500) -> None:
        self.page.wait_for_load_state("networkidle")
        self.page.wait_for_timeout(ms)

    def press(self, role: str, label: str) -> None:
        target = self.page.get_by_role(role, name=label).first
        target.wait_for(timeout=15000)
        target.dispatch_event("click") if role == "tab" else target.click(force=True)
        self.settle()

    def shot(self, name: str, scroll: int = 4) -> None:
        previous = None
        for number in range(1, scroll + 1):
            image = self.page.screenshot(type="jpeg", quality=45)
            if image == previous:
                break
            (SHOTS / f"{name}_{self.suffix}{'' if number == 1 else f'_{number}'}.jpg").write_bytes(image)
            previous = image
            self.page.mouse.move(6, SIZES[self.width] / 2)  # the margin: the drawing keeps the wheel for zooming
            self.page.mouse.wheel(0, SIZES[self.width] - 140)
            self.page.wait_for_timeout(500)


def keep_window_open(state: dict) -> None:
    """A request nobody answers lapses, and the expert's view with it; the screenshots take longer than that."""
    from backend.app import db
    from backend.app.consult.models import ConsultSession

    with db.session() as s:
        session = s.get(ConsultSession, state["session"])
        session.state, session.started_at, session.ended_at = "ended", db.now(), db.now() + timedelta(hours=1)
        session.accepted_at = session.accepted_at or db.now()
        s.commit()


def screens(browser, state: dict) -> list[str]:
    SHOTS.mkdir(parents=True, exist_ok=True)
    pid, problems = state["property"], []
    routes = [("home", "/"), ("list", "/vastu"), ("new", "/vastu/new"), ("edit", f"/vastu/property/{pid}/edit"),
              ("guide", "/vastu/guide"), ("shared_client", f"/vastu/shared/{state['session']}")]  # fmt: skip
    tabs = [("plan", "vastuTabPlan"), ("compass", "vastuTabCompass"), ("mandala", "vastuTabMandala"),
            ("checks", "vastuTabChecks"), ("ayadi", "vastuTabAyadi"), ("muhurta", "muhurta"),
            ("report", "vastuReport")]  # fmt: skip
    for width in SIZES:
        for theme in ("light", "dark"):
            w = Window(browser, width, theme, state["token"])
            for name, route in routes:
                w.open(route)
                w.shot(name)
            for name, key in tabs:
                w.open(f"/vastu/property/{pid}")
                if name != "plan":
                    w.press("tab", T[key])
                if name == "ayadi":
                    for label, value in ((T["vastuLength"], "30"), (T["vastuBreadth"], "22")):
                        w.page.get_by_role("textbox", name=label).first.click()
                        w.page.wait_for_timeout(300)
                        w.page.keyboard.type(value, delay=30)
                    w.press("button", T["vastuCalculate"])
                if name == "muhurta":
                    with w.page.expect_response(lambda r: "/muhurta" in r.url, timeout=120000):
                        w.press("button", T["findTimes"])
                    w.settle()
                w.shot(name)
            problems += [f"{w.suffix}: {e}" for e in w.errors]
            w.context.close()
            expert = Window(browser, width, theme, state["expert"])
            expert.open(f"/vastu/shared/{state['session']}")
            expert.shot("shared_expert")
            problems += [f"{expert.suffix}: {e}" for e in expert.errors]
            expert.context.close()
    return problems


def main() -> None:
    url = sys.argv[1]
    if "e2e" not in url.rsplit("/", 1)[-1] or ("@127.0.0.1" not in url and "@localhost" not in url):
        raise SystemExit("refusing: the database is wiped, so it must be local and have 'e2e' in its name")
    web = ROOT / "app" / "build" / "web"
    if not (web / "index.html").is_file():
        raise SystemExit("build the web app first (see the top of this file)")
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        env = environment(url, tmp)
        features = yaml.safe_load((tmp / "features.yaml").read_text(encoding="utf-8")) | FLAGS
        (tmp / "features.yaml").write_text(yaml.safe_dump(features), encoding="utf-8")
        os.environ.update(env)  # before the app is imported: seed() and samples() use its own models
        engine = create_engine(url)
        with engine.begin() as c:
            c.execute(text("DROP SCHEMA public CASCADE"))
            c.execute(text("CREATE SCHEMA public"))
        subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=env, check=True)  # noqa: S603
        with engine.begin() as c:
            for pid, name, local, state_name, lat, lon in PLACES:
                c.execute(text("INSERT INTO places (id, name, name_mr, name_hi, district, state, country, latitude,"
                               " longitude, population) VALUES (:i, :n, :l, :l, :n, :s, 'IN', :a, :o, 1000000)"),
                          {"i": pid, "n": name, "l": local, "s": state_name, "a": lat, "o": lon})  # fmt: skip
        engine.dispose()
        log = (tmp / "api.log").open("w")
        api = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app",  # noqa: S603
                                "--port", API.rsplit(":", 1)[1], "--no-access-log"], cwd=ROOT, env=env, stdout=log,
                               stderr=log)  # fmt: skip
        site = subprocess.Popen([sys.executable, "-m", "http.server", WEB.rsplit(":", 1)[1], "--bind", "127.0.0.1"],  # noqa: S603
                                cwd=web, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # fmt: skip
        try:
            wait(f"{API}/api/health", api)
            wait(WEB, site)
            state = seed()
            samples(state)
            keep_window_open(state)
            options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
            with sync_playwright() as p:
                browser = p.chromium.launch(**options)
                problems = screens(browser, state)
                browser.close()
        except BaseException:
            print("--- API log (end) ---", *(tmp / "api.log").read_text(errors="replace").splitlines()[-40:], sep="\n")
            raise
        finally:
            for process in (api, site):
                process.terminate()
                process.wait(timeout=10)
    print("\n".join(sorted(set(problems))) or "no page errors and no refused requests")


if __name__ == "__main__":
    main()
