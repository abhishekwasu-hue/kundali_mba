"""Produce the outputs of the independent review from dummy (fictional) people on a throw-away local stack.

    REVIEW_SRC=<checkout with app/build/web built for port 8517> \
    python tools/review_generate.py postgresql+pg8000://postgres:postgres@127.0.0.1:5432/rev_gen [stage ...]

The database is WIPED and must be local and called rev_gen. No API keys, fake payment gateway; flags only in the stack.
Outputs go to docs/review/independent/ next to this file; _log.json there lists what failed.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.request
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

OUT = Path(__file__).resolve().parents[1] / "docs" / "review" / "independent"
SRC = Path(os.environ.get("REVIEW_SRC", Path(__file__).resolve().parents[1])).resolve()
API, WEB = "http://127.0.0.1:8517", "http://127.0.0.1:8518"
TODAY = date.today()
T = json.loads((SRC / "app" / "lib" / "l10n" / "app_en.arb").read_text(encoding="utf-8"))
LOG: list[dict] = []


def place(name, mr, state, country, lat, lon):
    return {"name": name, "mr": mr, "state": state, "country": country, "latitude": lat, "longitude": lon}


PLACES = {
    "Pune": place("Pune", "पुणे", "Maharashtra", "IN", 18.5204, 73.8567),
    "Nagpur": place("Nagpur", "नागपूर", "Maharashtra", "IN", 21.1458, 79.0882),
    "Nashik": place("Nashik", "नाशिक", "Maharashtra", "IN", 19.9975, 73.7898),
    "London": place("London", "लंडन", "England", "GB", 51.5074, -0.1278),
}


def person(key, name, gender, day, clock, town, lang, activity, job, hours, goal, questions, accuracy="exact"):
    return {
        "key": key, "lang": lang, "topics": [c for c, _ in questions],
        "profile": {
            "name": name, "gender": gender,
            "birth": {"birth_date": day, "birth_time": clock, "time_accuracy": accuracy, "place_name": town,
                      "latitude": PLACES[town]["latitude"], "longitude": PLACES[town]["longitude"]},
            "karma": {"activity": activity, "job_title": job, "hours_per_day": hours, "goals_text": goal},
            "questions": [{"category": c, "text": q} for c, q in questions],
        },
    }  # fmt: skip


ROHAN_Q = [("career", "माझ्या करिअरमध्ये पुढील दोन वर्षांत काय बदल होईल?"),
           ("business", "मी स्वतःचा व्यवसाय कधी सुरू करावा?"), ("money", "पैशांची बचत कशी वाढवू?")]  # fmt: skip
PEOPLE = [
    person("rohan", "Rohan Deshpande", "male", "1990-08-15", "10:30", "Pune", "mr", "job_private",
           "Software engineer", 9, "स्वतःचा व्यवसाय सुरू करणे", ROHAN_Q),
    person("meera", "Meera Kulkarni", "female", "1995-01-26", "05:45", "Nagpur", "hi", "job_private", "Teacher", 7,
           "उच्च शिक्षा", [("education", "मेरी पढ़ाई के लिए अगला साल कैसा रहेगा?"),
                           ("marriage", "शादी के लिए अच्छा समय कब है?")]),
    person("arjun", "Arjun Patil", "male", "1978-11-02", "22:15", "Nashik", "en", "business", "Businessman", 10,
           "Expand to a second city", [("business", "Is the coming year good for expanding my business?"),
                                       ("health_lifestyle", "How should I manage stress and health routine?"),
                                       ("other", "Which months are best for big decisions?")]),
    person("sara", "Sara Khan", "female", "2001-03-11", "23:58", "London", "en", "student", "Student", 6, "Studies",
           [("education", "What should I focus on in my studies?")]),
    person("rohan_unknown_time", "Rohan Deshpande", "male", "1990-08-15", "12:00", "Pune", "mr", "job_private",
           "Software engineer", 9, "स्वतःचा व्यवसाय सुरू करणे", ROHAN_Q, accuracy="unknown"),
]  # fmt: skip


def note(where: str, message: str) -> None:
    print("NOTE", where, message[:600], flush=True)
    LOG.append({"where": where, "message": message[:1500]})


def step(where: str, function, *args):
    try:
        return function(*args)
    except Exception as error:  # noqa: BLE001 - every error is part of the result
        note(where, f"{type(error).__name__}: {error}")
        traceback.print_exc()
        return None


def raw(path: str, body=None, token="", method="", headers=None) -> tuple[int, bytes]:
    data = body if isinstance(body, bytes) else None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(  # noqa: S310 - local stack
        API + "/api/v1" + path, data=data, method=method or ("GET" if body is None else "POST"),
        headers={"content-type": "application/json", "authorization": f"Bearer {token}",
                 "Idempotency-Key": f"rev-{time.time_ns()}", **(headers or {})},
    )  # fmt: skip
    try:
        with urllib.request.urlopen(request, timeout=180) as response:  # noqa: S310
            return response.status, response.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def call(path: str, body=None, token="", method="", headers=None):
    status, content = raw(path, body, token, method, headers)
    if status >= 400:
        raise AssertionError(f"{method or ('GET' if body is None else 'POST')} {path}: {status} {content[:400]!r}")
    return json.loads(content) if content else {}


def save(folder: str, name: str, content) -> None:
    target = OUT / folder / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        target.write_bytes(content)
    else:
        target.write_text(content, encoding="utf-8")


def save_json(folder: str, name: str, content) -> None:
    save(folder, name, json.dumps(content, ensure_ascii=False, indent=1))


class Markdown(HTMLParser):
    """The text of the PDF's own HTML, so that the Markdown holds what the PDF prints."""

    def __init__(self):
        super().__init__()
        self.out, self.skip, self.cells, self.row = [], 0, None, []

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "head"):
            self.skip += 1
        elif tag == "svg":
            self.skip += 1
            self.out.append("\n[chart drawing]\n")
        elif self.skip:
            return
        elif tag in ("h1", "h2", "h3", "h4"):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cells = []
        elif tag in ("p", "div", "br", "table", "section", "ul", "ol"):
            if self.cells is not None:  # a second line of a table cell stays in its row
                self.cells.append(" / ")
            else:
                self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("style", "script", "head", "svg"):
            self.skip -= 1
        elif not self.skip and tag in ("td", "th") and self.cells is not None:
            self.row.append(" ".join("".join(self.cells).split()))
            self.cells = None
        elif not self.skip and tag == "tr":
            self.out.append("\n| " + " | ".join(self.row) + " |")

    def handle_data(self, data):
        if not self.skip:
            (self.out if self.cells is None else self.cells).append(data)


def markdown_of(html: str) -> str:
    parser = Markdown()
    parser.feed(html)
    lines = [" ".join(x.split()) for x in "".join(parser.out).split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"


def doc_md(document, level: int = 2) -> str:
    """A narrator document ({title, sections: [{heading, items}]}); anything else is shown as it is."""
    if isinstance(document, dict) and "sections" in document:
        out = [f"{'#' * level} {document.get('title', '')}"]
        for s in document["sections"]:
            out.append(f"\n{'#' * (level + 1)} {s.get('heading', '')}")
            out += [f"- {i}" for i in s.get("items", [])]
        rest = {k: v for k, v in document.items() if k not in ("title", "sections")}
        if rest:
            out.append(f"\n```json\n{json.dumps(rest, ensure_ascii=False)}\n```")
        return "\n".join(out) + "\n"
    return f"```json\n{json.dumps(document, ensure_ascii=False, indent=1)}\n```\n"


# -- stack ---------------------------------------------------------------------------------------------------


def environment(url: str, tmp: Path) -> dict[str, str]:
    features = yaml.safe_load((SRC / "config" / "features.yaml").read_text(encoding="utf-8"))
    features.update(assistant=True, consult_chat=True)
    (tmp / "features.yaml").write_text(yaml.safe_dump(features), encoding="utf-8")
    return os.environ | {
        "APP_ENV": "development", "DATABASE_URL": url, "PYTHONPATH": str(SRC), "SMTP_HOST": "",
        "FEATURES_FILE": str(tmp / "features.yaml"), "CORS_ORIGINS": WEB, "PAYMENT_GATEWAY": "fake",
        "ADMIN_EMAILS": "owner@example.com", "STAFF_TOTP": "0", "EXPORT_DIR": str(tmp / "exports"),
        "OTP_LIMIT_PER_HOUR": "100", "GENERATE_LIMIT_PER_HOUR": "100", "NARRATOR_MODE": "rules",
        "ANTHROPIC_API_KEY": "", "E2E_API_LOG": str(tmp / "api.log"),
    }  # fmt: skip


def start(url: str, tmp: Path):
    env = environment(url, tmp)
    os.environ.update(env)
    sys.path.insert(0, str(SRC))
    engine = create_engine(url)
    with engine.begin() as c:
        c.execute(text("DROP SCHEMA public CASCADE"))
        c.execute(text("CREATE SCHEMA public"))
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=SRC, env=env, check=True)  # noqa: S603
    with engine.begin() as c:
        for pid, p in enumerate(PLACES.values(), 1):
            c.execute(text("INSERT INTO places (id, name, name_mr, name_hi, district, state, country, latitude,"
                           " longitude, population) VALUES (:i, :n, :l, :l, :n, :s, :c, :a, :o, 1000000)"),
                      {"i": pid, "n": p["name"], "l": p["mr"], "s": p["state"], "c": p["country"], "a": p["latitude"],
                       "o": p["longitude"]})  # fmt: skip
            c.execute(text("INSERT INTO place_names (name_norm, place_id) VALUES (:n, :i)"),
                      {"n": p["name"].casefold(), "i": pid})  # fmt: skip
    engine.dispose()
    log = (tmp / "api.log").open("w")
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", "8517",  # noqa: S603
                            "--no-access-log"], cwd=SRC, env=env, stdout=log, stderr=log)  # fmt: skip
    site = subprocess.Popen([sys.executable, "-m", "http.server", "8518", "--bind", "127.0.0.1"],  # noqa: S603
                            cwd=SRC / "app" / "build" / "web", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for address in (f"{API}/api/health", WEB):
        for _ in range(300):
            try:
                urllib.request.urlopen(address, timeout=2)  # noqa: S310
                break
            except OSError:
                time.sleep(0.2)
        else:
            raise SystemExit(f"no answer: {address}")
    return api, site


def codes() -> list[str]:
    return re.findall(r"development sign-in code: (\d+)", Path(os.environ["E2E_API_LOG"]).read_text(errors="replace"))


def sign_in(address: str) -> str:
    before = len(codes())
    call("/auth/otp/request", {"email": address})
    for _ in range(50):
        if len(codes()) > before:
            break
        time.sleep(0.2)
    token = call("/auth/otp/verify", {"email": address, "code": codes()[-1]})["token"]
    call("/me", {"age_confirmed": True}, token, method="PATCH")
    call("/me/consents", {"purpose": "storage", "version": "1"}, token)
    return token


# -- browser -------------------------------------------------------------------------------------------------


class Window:
    def __init__(self, browser, width: int, token: str = "", lang: str = "en", prefs=None, height: int = 0):
        self.width = width
        self.context = browser.new_context(viewport={"width": width, "height": height or (844 if width < 600 else 900)})
        stored = {"lang": lang, "theme": "light"} | ({"token": token, "signedIn": True} if token else {}) | (prefs or {})  # noqa: E501
        self.context.add_init_script(
            f"for (const [k, v] of Object.entries({json.dumps(stored)})) "
            "if (!localStorage.getItem('flutter.' + k)) localStorage.setItem('flutter.' + k, JSON.stringify(v))"
        )
        self.page = self.context.new_page()
        self.errors: list[str] = []
        self.page.on("pageerror", lambda e: self.errors.append(f"page error: {e}"))
        self.page.on("response", lambda r: r.status >= 400 and self.errors.append(f"{r.status} {r.url}"))

    def open(self, route: str, wait: int = 3500) -> None:
        self.page.goto(f"{WEB}/#{route}")
        placeholder = self.page.locator("flt-semantics-placeholder")
        placeholder.or_(self.page.locator("flt-semantics").first).first.wait_for(state="attached", timeout=30000)
        if placeholder.count():
            placeholder.dispatch_event("click")
        self.page.wait_for_load_state("networkidle")
        self.page.wait_for_timeout(wait)

    def press(self, label: str, role: str = "button", last: bool = False) -> None:
        found = self.page.get_by_role(role, name=label, exact=role != "textbox")
        target = found.last if last else found.first
        target.wait_for(timeout=15000)
        box = target.bounding_box()
        self.page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        self.page.wait_for_timeout(1200)

    def type_into(self, label: str, value: str) -> None:
        self.page.get_by_role("textbox", name=label).first.focus()
        self.page.wait_for_timeout(300)
        self.page.keyboard.type(value, delay=20)
        self.page.wait_for_timeout(500)

    def shot(self, folder: str, name: str, scroll: int = 1) -> int:
        """Up to `scroll` screenfuls, scrolling with the wheel until the picture stops changing."""
        target = OUT / folder / "screenshots"
        target.mkdir(parents=True, exist_ok=True)
        height = self.page.viewport_size["height"]
        previous, taken = None, 0
        for number in range(1, scroll + 1):
            image = self.page.screenshot(type="jpeg", quality=45)
            if image == previous:
                break
            suffix = f"_{number:02d}" if scroll > 1 else ""
            (target / f"{name}_{self.width}{suffix}.jpg").write_bytes(image)
            previous, taken = image, number
            if number < scroll:
                self.page.mouse.move(self.width / 2, height / 2)
                self.page.mouse.wheel(0, height - 80)
                self.page.wait_for_timeout(700)
        if number == scroll and scroll > 1 and taken == scroll:
            note(f"{folder}/{name}_{self.width}", f"screenshots cut off after {scroll} screenfuls")
        return taken

    def close(self, where: str) -> None:
        if self.errors:
            note(f"browser {where} {self.width}", " | ".join(sorted(set(self.errors))[:6]))
        self.context.close()


def screens(browser, folder, name, route, token, lang, scroll=1, prefs=None, height=0):
    for width in (1280, 390):
        def one(width=width):
            w = Window(browser, width, token, lang, prefs, height)
            w.open(route)
            w.shot(folder, name, scroll)
            w.close(f"{folder}/{name}")

        step(f"screenshot {folder}/{name}_{width}", one)


# -- reports -------------------------------------------------------------------------------------------------


def report(browser, p: dict, state: dict) -> None:
    key, lang = p["key"], p["lang"]
    token = sign_in(f"{key.replace('_', '')}@example.com")
    profile = call("/profiles", p["profile"] | {"relation": "self"}, token)["id"]
    state[key] = {"token": token, "profile": profile}
    body = p["profile"] | {"lang": lang, "consent_age": True, "consent_storage": True}
    kundli = call("/kundli", body, token)["id"]
    for _ in range(180):
        doc = call(f"/kundli/{kundli}", token=token)
        if doc["status"] in ("ready", "failed"):
            break
        time.sleep(1)
    if doc["status"] != "ready":
        note(key, f"kundli status {doc['status']}")
    state[key]["kundli"] = kundli
    save_json(key, "kundli_initial.json", doc)

    # a question the app cannot classify offers two topics: take the first, as a user would tap it
    for section in list(doc.get("sections") or []):
        if section.get("choices"):
            number = int(section["id"].split("_")[1])
            choice = section["choices"][0]
            note(key, f"report question {number}: app asked the user to choose a topic {section['choices']};"
                      f" generator chose '{choice}' (initial answer is in kundli_initial.json)")
            step(f"{key} choose topic", call, f"/kundli/{kundli}/questions/{number}/topic", {"topic": choice}, token)
    time.sleep(2)
    doc = call(f"/kundli/{kundli}", token=token)
    save_json(key, "kundli.json", doc)

    from backend.app.pdf import render_html

    save(key, "report.md", markdown_of(render_html(doc, lang, "light")))
    status, pdf = raw(f"/kundli/{kundli}/pdf", token=token)
    if status == 200:
        save(key, "report.pdf", pdf)
    else:
        note(key, f"report PDF: {status} {pdf[:300]!r}")
    screens(browser, key, "report", f"/kundli/{kundli}", token, lang, scroll=40, height=1100)


def answers(browser, p: dict, state: dict) -> None:
    key, lang = p["key"], p["lang"]
    token, profile, kundli = (state[key][k] for k in ("token", "profile", "kundli"))
    doc = json.loads((OUT / key / "kundli.json").read_text(encoding="utf-8"))
    out = [f"# Questions and answers: {p['profile']['name']}", "",
           "No model key: every answer below is the product's rule-based narrator.", "", "## In the kundli report"]
    sections = {s["id"]: s for s in doc.get("sections") or []}
    for number, q in enumerate(p["profile"]["questions"], 1):
        s = sections.get(f"question_{number}")
        out += ["", f"### Q{number}. {q['text']}"]
        if s is None:
            out.append("**No section for this question in the report.**")
            note(key, f"report has no section question_{number}")
            continue
        out += [f"Section title: {s['title']} | topic: {s.get('topic', '')} | choices: {s.get('choices')}"]
        out += [x["text"] for x in s["paragraphs"]]
    out += ["", "## In 'Ask about my kundli' (assistant)"]
    for number, q in enumerate(p["profile"]["questions"], 1):
        status, content = raw(f"/profiles/{profile}/ask", {"text": q["text"], "lang": lang}, token)
        reply = json.loads(content)
        out += ["", f"### Q{number}. {q['text']}", f"HTTP {status}; topic: {reply.get('topic')};"
                f" source: {reply.get('source')}; remaining: {reply.get('remaining')}"]
        if status != 200:
            out.append(f"Error: {content.decode(errors='replace')[:300]}")
            note(key, f"ask Q{number}: {status} {content[:300]!r}")
        elif reply.get("answer") is None:
            out.append(f"**No answer: the app asks to choose a topic: {reply.get('choices')}**")
            choice = (reply.get("choices") or [None])[0]
            note(key, f"ask Q{number} not classified; offered {reply.get('choices')}; generator chose {choice}")
            if choice:
                status, content = raw(f"/profiles/{profile}/ask",
                                      {"text": q["text"], "lang": lang, "topic": choice}, token)
                again = json.loads(content)
                out += [f"After choosing '{choice}' (HTTP {status}):", *(again.get("answer") or [content.decode()])]
        else:
            out += reply["answer"]
    save(key, "answers.md", "\n".join(out) + "\n")
    screens(browser, key, "ask", f"/profiles/{profile}/ask", token, lang, scroll=6, height=1100)


def horoscope(browser, p: dict, state: dict) -> None:
    key, lang = p["key"], p["lang"]
    token, profile = state[key]["token"], state[key]["profile"]
    out = [f"# Horoscope: {p['profile']['name']} ({TODAY})"]
    for period in ("day", "month"):
        reply = call(f"/horoscope?profile={profile}&period={period}&lang={lang}", token=token)
        save_json(key, f"horoscope_{period}.json", reply)
        out += ["", f"## {period}: {reply['date']} to {reply['end']}, moon sign index {reply['moon_sign']}", "",
                doc_md(reply["text"], 3)]
    save(key, "horoscope.md", "\n".join(out))
    for width in (1280, 390):
        def one(width=width):
            w = Window(browser, width, token, lang, {"horoscopeFor": profile}, 1100)
            w.open("/horoscope")
            w.shot(key, "horoscope_day", 6)
            label = json.loads((SRC / "app" / "lib" / "l10n" / f"app_{lang}.arb").read_text())["periodMonth"]
            w.open("/horoscope", 1500)
            for role in ("button", "radio", "checkbox"):
                if w.page.get_by_role(role, name=label, exact=True).count():
                    w.press(label, role)
                    break
            else:
                note(f"{key} horoscope", f"month tab not found at {width}")
            w.page.wait_for_timeout(1500)
            w.shot(key, "horoscope_month", 6)
            w.close(f"{key}/horoscope")

        step(f"{key} horoscope screen {width}", one)


def transits(browser, p: dict, state: dict) -> None:
    key, lang = p["key"], p["lang"]
    token, profile = state[key]["token"], state[key]["profile"]
    doc = json.loads((OUT / key / "kundli.json").read_text(encoding="utf-8"))
    part1 = doc["part1"]
    sections = [s for s in doc.get("sections") or []]
    out = [f"# Transits: {p['profile']['name']} (as of {part1['header']['generated']})", "",
           "Section ids in the report: " + ", ".join(s["id"] for s in sections), "", "## Engine data", ""]
    for name in ("transits", "focus", "saturn_status"):
        out += [f"### {name}", "```json", json.dumps(part1.get(name), ensure_ascii=False, indent=1), "```", ""]
    out.append("## Report text about transits")
    for s in sections:
        if re.search(r"planets_now|plan_12m|coming_years", s["id"]):
            out += ["", f"### {s['title']}"] + [x["text"] for x in s["paragraphs"]]
    reply = call(f"/profiles/{profile}/alerts?lang={lang}", token=token)
    save_json(key, "alerts.json", reply)
    out += ["", "## Upcoming alerts screen", doc_md(reply["text"], 3)]
    varsha = call(f"/profiles/{profile}/varshaphal?lang={lang}", token=token)
    save_json(key, "varshaphal.json", varsha)
    out += ["", "## Varshaphal", doc_md(varsha["text"], 3)]
    save(key, "transits.md", "\n".join(out) + "\n")
    screens(browser, key, "alerts", f"/profiles/{profile}/alerts", token, lang, scroll=4, height=1100)


def matching(browser, state: dict) -> None:
    token = state["rohan"]["token"]
    meera = PEOPLE[1]["profile"]
    body = {"a": {"profile_id": state["rohan"]["profile"]},
            "b": {"name": meera["name"], "birth": meera["birth"], "permission_confirmed": True}}  # fmt: skip
    first = None
    for lang in ("mr", "hi", "en"):
        if first is None:
            reply = first = call(f"/matching?lang={lang}", body, token)
        else:
            reply = call(f"/matching/{first['id']}?lang={lang}", token=token)
        save_json("matching", f"matching_{lang}.json", reply)
        numbers = {k: reply[k] for k in ("ashtakoota", "manglik", "time_unknown")}
        save("matching", f"matching_{lang}.md", doc_md(reply["text"], 1) + "\n## Engine data\n```json\n"
             + json.dumps(numbers, ensure_ascii=False, indent=1) + "\n```\n")
        status, pdf = raw(f"/matching/{first['id']}/pdf?lang={lang}", token=token)
        if status == 200:
            save("matching", f"matching_{lang}.pdf", pdf)
        else:
            note("matching", f"PDF {lang}: {status} {pdf[:300]!r}")
    for lang in ("mr", "hi"):
        screens(browser, "matching", f"matching_{lang}", f"/matching/{first['id']}", token, lang, scroll=8, height=1100)


def muhurta(browser, state: dict) -> None:
    token = state["rohan"]["token"]
    where = {"latitude": 18.5204, "longitude": 73.8567, "place_name": "Pune"}
    for variant, profiles in (("general", []), ("with_rohan", [state["rohan"]["profile"]])):
        body = {"kind": "griha_pravesh", "from": str(TODAY), "to": str(TODAY + timedelta(days=59)), "place": where,
                "profile_ids": profiles}  # fmt: skip
        for lang in ("mr", "en"):
            reply = call(f"/muhurta?lang={lang}", body, token)
            save_json("muhurta", f"griha_pravesh_{variant}_{lang}.json", reply)
            save("muhurta", f"griha_pravesh_{variant}_{lang}.md", doc_md(reply["text"], 1))
    ui = json.loads((SRC / "app" / "lib" / "l10n" / "app_mr.arb").read_text())
    for width in (1280, 390):
        def one(width=width):
            w = Window(browser, width, token, "mr", {"panchangPlace": json.dumps(PLACES["Pune"])}, 1100)
            w.open("/muhurta")
            w.shot("muhurta", "muhurta_form", 3)
            # choose house entry and search, as a user would
            def choose(label):
                for role in ("button", "checkbox", "radio"):
                    if w.page.get_by_role(role, name=label, exact=True).count():
                        return w.press(label, role)
                raise AssertionError(f"control not found: {label}")

            choose("गृहप्रवेश")
            choose(ui["findTimes"])
            w.page.wait_for_timeout(4000)
            w.shot("muhurta", "muhurta_result", 8)
            w.close("muhurta")

        step(f"muhurta screen {width}", one)


def panchang(browser, state: dict) -> None:
    for town, zone in (("Pune", "Asia/Kolkata"), ("London", "Europe/London")):
        p = PLACES[town]
        for lang in ("mr", "en"):
            query = f"lat={p['latitude']}&lon={p['longitude']}&tz={zone}&lang={lang}"
            reply = call(f"/panchang?{query}&day={TODAY}")
            card = call(f"/panchang/today?lat={p['latitude']}&lon={p['longitude']}&lang={lang}")
            save_json("panchang", f"{town.lower()}_{lang}.json", {"full": reply, "today_card": card})
            names = reply["labels"].get("labels", {})
            rows = [f"- {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in reply["panchang"].items()]
            shown = [f"- {k}: {v}" for k, v in card.items()]
            save("panchang", f"{town.lower()}_{lang}.md", "\n".join(
                [f"# Panchang {town} {TODAY}", "", "## Today card", *shown, "", "## Full (indexes)", *rows, "",
                 "## Labels", "```json", json.dumps(names, ensure_ascii=False), "```"]) + "\n")
            screens(browser, "panchang", f"{town.lower()}_{lang}", "/panchang", "", lang, scroll=4,
                    prefs={"panchangPlace": json.dumps(p | {"timezone": zone})}, height=1100)


def edges(browser, state: dict) -> None:
    token = state["rohan"]["token"]
    out = ["# Edge cases", "", "## API", "", "| case | status | reply |", "|---|---|---|"]
    base = PEOPLE[0]["profile"]
    cases = {
        "impossible date 31-02-2000": {"birth_date": "2000-02-31"},
        "latitude 999 (invalid place)": {"latitude": 999},
        "no coordinates": {"latitude": None, "longitude": None},
        "place beyond 66.5 degrees": {"latitude": 78.2, "longitude": 15.6},
        "made-up place name with valid coordinates": {"place_name": "Zzzxqwv"},
        "empty place name": {"place_name": ""},
        "future date": {"birth_date": "2030-01-01"},
        "year 1700": {"birth_date": "1700-01-01"},
    }
    for name, change in cases.items():
        body = base | {"birth": base["birth"] | change, "lang": "mr", "consent_age": True, "consent_storage": True}
        status, content = raw("/kundli", body, token)
        out.append(f"| {name} | {status} | {content.decode(errors='replace')[:250]} |")
    status, content = raw("/places/search?q=Zzzxqwv&lang=mr", {}, token)
    out.append(f"| place search 'Zzzxqwv' | {status} | {content.decode(errors='replace')[:250]} |")
    save("edge_cases", "edge_cases.md", "\n".join(out) + "\n")

    for name, extra in (("date_31_02_2000", {"day": "31", "month": "2", "year": "2000", "place": PLACES["Pune"]}),
                        ("invalid_place", {"day": "15", "month": "8", "year": "1990", "place": None})):  # fmt: skip
        draft = {"name": "Rohan Deshpande", "gender": "male", "hour": "10", "minute": "30", "pm": False,
                 "time_accuracy": "exact", "time_standard": None, "lang": "en",
                 "karma": {"activity": "job_private", "job_title": "", "hours_per_day": 8, "days_per_week": 6,
                           "responsibilities": "", "other_activities": [], "goals": [], "goals_text": "",
                           "wake_time": "", "exercise": "none", "meditation": "none"},
                 "questions": [], "report_date": None, "consent_age": False, "consent_storage": False,
                 "consent_improve": False} | extra  # fmt: skip
        for width in (1280, 390):
            def one(width=width, name=name, draft=draft):
                w = Window(browser, width, "", "en", {"draft": json.dumps(draft), "use24h": True}, 1100)
                w.open("/new")
                if name == "invalid_place":
                    field = w.page.get_by_role("textbox", name=re.compile(T["birthPlace"][:14]))
                    if field.count():
                        field.first.focus()
                        w.page.wait_for_timeout(300)
                        w.page.keyboard.type("Zzzxqwv", delay=40)
                        w.page.wait_for_timeout(2000)
                        w.shot("edge_cases", f"{name}_typed")
                    else:
                        note(f"edge {name}", f"place box not found by label at {width}")
                if not w.page.get_by_role("button", name=T["next"], exact=True).count():
                    w.page.mouse.move(width / 2, 500)
                    w.page.mouse.wheel(0, 2000)
                    w.page.wait_for_timeout(700)
                w.press(T["next"])
                w.shot("edge_cases", f"{name}_after_next", 3)
                w.close(f"edge {name}")

            step(f"edge {name} {width}", one)


# -- astrologer flow -----------------------------------------------------------------------------------------


def both(browser, token, route, name, lang="en", height=1100, scroll=3):
    screens(browser, "astrologer_flow", name, route, token, lang, scroll=scroll, height=height)


def astrologer_flow(browser, state: dict) -> None:
    md = ["# Astrologer flow: Pt. Demo Joshi with Rohan", "",
          "Money: no live gateway; `consult_chat` on in this stack only, fake payment gateway. API steps and results:", ""]  # noqa: E501

    def log(label, value):
        md.append(f"- **{label}**: `{json.dumps(value, ensure_ascii=False)[:700]}`")
        save("astrologer_flow", "flow.md", "\n".join(md) + "\n")

    admin, astro = sign_in("owner@example.com"), sign_in("joshi@example.com")
    client, profile = state["rohan"]["token"], state["rohan"]["profile"]
    both(browser, astro, "/astrologer", "01_apply_form")
    application = {"display_name": "Pt. Demo Joshi", "experience_years": 12, "systems": ["parashari"],
                   "languages": ["mr", "hi", "en"], "skills": ["vedic"],
                   "sample_work": "Test sample text for the review only, not a real reading. " * 2}  # fmt: skip
    applied = call("/astrologer/application", application, astro)
    astro_id = applied["id"]
    log("apply", applied["status"])
    both(browser, astro, "/astrologer", "02_applied_test_pending")
    charts = call("/astrologer/test", token=astro)["charts"]
    answers_ = [{"chart_id": c["id"], "text": "Test answer for the review only, not a real reading."} for c in charts]
    log("test submitted", call("/astrologer/test", {"answers": answers_}, astro).get("status"))
    path = f"/admin/astrologers/{astro_id}"
    scores = dict.fromkeys(("accuracy", "reasoning", "clarity", "ethics"), 5)
    log("admin test review", call(f"{path}/test-review", {"scores": scores}, admin))
    log("interview", call(f"{path}/interview", {"at": "2027-01-05T10:00:00Z"}, admin))
    log("agreement", call("/astrologer/agreement", {"version": "1", "accept": True}, astro).get("status"))
    log("approve", call(f"{path}/decision", {"action": "approve", "reason": "review test"}, admin))
    log("payout account", raw("/astrologer/payout-account",
                              {"email": "joshi@example.com", "phone": "9800000000"}, astro)[0])
    log("rate", raw("/astrologer/rates", {"chat": 2000}, astro, method="PUT")[0])
    log("online", raw("/astrologer/status", {"online": True}, astro, method="PUT")[0])
    both(browser, astro, "/astrologer", "03_approved_online")
    both(browser, client, "/consult", "04_client_astrologer_list", "mr")
    both(browser, client, f"/consult/astrologer/{astro_id}", "05_client_astrologer_page", "mr")
    both(browser, client, f"/consult/request/{astro_id}", "06_client_request_form", "mr")

    ask = {"astrologer_id": astro_id, "platform": "web", "profile_id": profile, "share_consent": True}
    status, content = raw("/sessions", ask, client)
    log("chat request with an empty wallet (money off)", [status, content.decode(errors="replace")[:200]])
    quote = call("/quotes", {"product": "wallet_recharge", "amount_paise": 50000, "platform": "web"}, client)["id"]
    intent = call("/me/wallet/recharges", {"quote_id": quote}, client)
    from backend.app.money import gateway

    payment = {"id": f"pay_{time.time_ns()}", "order_id": intent["gateway"]["order_id"],
               "amount": intent["amount_paise"], "currency": "INR"}  # fmt: skip
    hook = json.dumps({"event": "payment.captured", "payload": {"payment": {"entity": payment}}}).encode()
    call("/webhooks/razorpay", hook, headers={"x-razorpay-signature": gateway.get_gateway().sign(hook),
                                              "x-razorpay-event-id": payment["id"]})
    for _ in range(60):
        balance = call("/me/wallet", token=client)["balance_paise"]
        if balance == 50000:
            break
        time.sleep(0.5)
    log("test-mode recharge through the fake gateway, balance", balance)

    session = call("/sessions", ask, client)["id"]
    log("request", call(f"/sessions/{session}", token=client)["state"])
    seller = Window(browser, 390, astro, "en", height=1100)
    buyer = Window(browser, 390, client, "mr", height=1100)
    seller.open(f"/consult/session/{session}", 2000)
    buyer.open(f"/consult/session/{session}", 2000)
    seller.shot("astrologer_flow", "07_astrologer_incoming_request")
    buyer.shot("astrologer_flow", "08_client_waiting")

    def accept():
        seller.press(T["acceptRequest"])

    step("accept on screen", accept)
    if call(f"/sessions/{session}", token=client)["state"] != "active":
        note("astrologer flow", "accept on screen did not work; accepted by API")
        call(f"/sessions/{session}/accept", {}, astro)

    def chat():
        ui = json.loads((SRC / "app" / "lib" / "l10n" / "app_mr.arb").read_text(encoding="utf-8"))
        buyer.page.wait_for_timeout(1500)
        buyer.type_into(ui["messageHint"], "चाचणी संदेश: करिअरबद्दल विचारायचे आहे.")
        buyer.page.keyboard.press("Enter")
        seller.page.wait_for_timeout(2000)
        seller.type_into(T["messageHint"], "Test reply for the review only.")
        seller.page.keyboard.press("Enter")
        buyer.page.wait_for_timeout(2500)

    step("chat messages", chat)
    seller.shot("astrologer_flow", "09_astrologer_in_session", 3)
    buyer.shot("astrologer_flow", "10_client_in_session", 3)
    for width in (1280,):
        screens_in = Window(browser, width, astro, "en", height=900)
        screens_in.open(f"/consult/session/{session}")
        screens_in.shot("astrologer_flow", "09_astrologer_in_session", 3)
        screens_in.close("workspace 1280")
    step("messages", lambda: log("messages", call(f"/sessions/{session}/messages", token=client)))
    log("end", call(f"/sessions/{session}/end", {}, client).get("state"))
    seller.close("seller")
    buyer.close("buyer")

    def summary():
        templates = call("/astrologer/summary-templates", token=astro)
        log("summary templates", templates)
        status, content = raw(f"/sessions/{session}/summary",
                              {"text": "Test session summary for the review only. No real advice."}, astro)
        log("summary", [status, content.decode(errors="replace")[:300]])

    step("summary", summary)
    both(browser, client, f"/consult/session/{session}", "11_client_ended_with_summary", "mr")
    both(browser, astro, f"/consult/session/{session}", "12_astrologer_ended")

    def review_dispute():
        log("review", call(f"/sessions/{session}/review", {"stars": 4, "text": "चाचणी अभिप्राय"}, client))
        dispute = call(f"/sessions/{session}/dispute", {"reason": "Test dispute for the review."}, client)
        log("dispute", dispute)
        both(browser, client, f"/consult/session/{session}", "13_client_review_dispute_open", "mr")
        log("admin disputes", call("/admin/disputes", token=admin))
        log("admin resolve", call(f"/admin/disputes/{dispute['id']}/resolve",
                                  {"refund_paise": 0, "note": "review test"}, admin))
        log("session at end", call(f"/sessions/{session}", token=client))
        log("wallet at end", call("/me/wallet", token=client)["balance_paise"])

    step("review and dispute", review_dispute)
    both(browser, client, f"/consult/session/{session}", "14_client_dispute_resolved", "mr")
    both(browser, client, "/consult/history", "15_client_history", "mr")
    both(browser, astro, "/astrologer/earnings", "16_astrologer_earnings")


def main() -> None:
    url = sys.argv[1]
    target = make_url(url)
    if target.database != "rev_gen" or target.host not in ("127.0.0.1", "localhost"):
        raise SystemExit("refusing: the database is wiped, so it must be the local rev_gen")
    wanted = set(sys.argv[2:])
    with tempfile.TemporaryDirectory() as folder:
        api, site = start(url, Path(folder))
        try:
            state: dict = {}
            options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
            with sync_playwright() as pw:
                browser = pw.chromium.launch(**options)
                if wanted == {"muhurta"}:
                    token = sign_in("rohan@example.com")
                    made = call("/profiles", PEOPLE[0]["profile"] | {"relation": "self"}, token)
                    state["rohan"] = {"token": token, "profile": made["id"]}
                for p in PEOPLE if wanted != {"muhurta"} else []:
                    step(f"{p['key']} report", report, browser, p, state)
                    for part in (answers, horoscope, transits):
                        if not wanted or part.__name__ in wanted:
                            step(f"{p['key']} {part.__name__}", part, browser, p, state)
                for part in (matching, muhurta, panchang, edges, astrologer_flow):
                    if not wanted or part.__name__ in wanted:
                        step(part.__name__, part, browser, state)
                browser.close()
        finally:
            api_log = (Path(folder) / "api.log").read_text(errors="replace")
            bad = [x for x in api_log.splitlines() if re.search(r"ERROR|Traceback|Exception|WARNING", x)]
            if bad:
                note("api log", " / ".join(bad[:15]))
            Path(os.environ.get("REVIEW_API_LOG", Path(folder) / "copy.log")).write_text(api_log)
            for process in (api, site):
                process.terminate()
                process.wait(timeout=10)
            save_json(".", f"_log{'_' + '_'.join(sorted(wanted)) if wanted else ''}.json", LOG)


if __name__ == "__main__":
    main()
