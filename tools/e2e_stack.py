"""Start a throw-away local stack (database, API, web build) with every flow's flag on, and run the web e2e tests.

    cd app && flutter build web --release --no-web-resources-cdn --dart-define=API_BASE=http://127.0.0.1:8417/api/v1
    python tools/e2e_stack.py postgresql+pg8000://USER:PASSWORD@127.0.0.1:5432/kundli_e2e

The database is WIPED; its name must contain "e2e" and it must be on this machine. Flags, prices, the fake payment
gateway and the test accounts exist only in this stack: nothing in config/ is changed.
"""

import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import yaml
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]
API_PORT, WEB_PORT = int(os.environ.get("E2E_API_PORT", "8417")), int(os.environ.get("E2E_WEB_PORT", "8418"))
API, WEB = f"http://127.0.0.1:{API_PORT}", f"http://127.0.0.1:{WEB_PORT}"
PLACES = ((1, "Nashik", "नाशिक", "Maharashtra", 19.9975, 73.7898), (2, "Pune", "पुणे", "Maharashtra", 18.5204, 73.8567))


def environment(url: str, tmp: Path) -> dict[str, str]:
    features = yaml.safe_load((ROOT / "config" / "features.yaml").read_text(encoding="utf-8"))
    features.update(paid_reports=True, consult_chat=True)
    consult = yaml.safe_load((ROOT / "config" / "consult.yaml").read_text(encoding="utf-8"))
    consult["payout"]["min_paise"] = 1  # one short test session is enough for a payout
    (tmp / "features.yaml").write_text(yaml.safe_dump(features), encoding="utf-8")
    (tmp / "consult.yaml").write_text(yaml.safe_dump(consult, allow_unicode=True), encoding="utf-8")
    return os.environ | {
        "APP_ENV": "development", "DATABASE_URL": url, "PYTHONPATH": str(ROOT), "SMTP_HOST": "",
        "FEATURES_FILE": str(tmp / "features.yaml"), "CONSULT_FILE": str(tmp / "consult.yaml"),
        "CORS_ORIGINS": WEB, "PAYMENT_GATEWAY": "fake", "ADMIN_EMAILS": "owner@example.com", "STAFF_TOTP": "0",
        "SELLER_GSTIN": "27AAAAA0000A1Z5", "SAC_CODE": "999799", "EXPORT_DIR": str(tmp / "exports"),
        "OTP_LIMIT_PER_HOUR": "100", "GENERATE_LIMIT_PER_HOUR": "100", "NARRATOR_MODE": "rules",
        "ANTHROPIC_API_KEY": "", "E2E_API_LOG": str(tmp / "api.log"),
    }  # fmt: skip


def wait(url: str, process: subprocess.Popen, seconds: int = 60) -> None:
    for _ in range(seconds * 5):
        if process.poll() is not None:
            raise SystemExit(f"{url}: the server stopped")
        try:
            urllib.request.urlopen(url, timeout=2)  # noqa: S310 - local address
            return
        except OSError:
            time.sleep(0.2)
    raise SystemExit(f"{url}: no answer")


def main() -> None:
    url = sys.argv[1]
    target = make_url(url)
    if "e2e" not in (target.database or "") or target.host not in ("127.0.0.1", "localhost"):
        raise SystemExit("refusing: the database is wiped, so it must be local and have 'e2e' in its name")
    web = ROOT / "app" / "build" / "web"
    if not (web / "index.html").is_file():
        raise SystemExit("build the web app first (see the top of this file)")

    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        env = environment(url, tmp)
        engine = create_engine(url)
        with engine.begin() as c:
            c.execute(text("DROP SCHEMA public CASCADE"))
            c.execute(text("CREATE SCHEMA public"))
        subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=env, check=True)  # noqa: S603
        with engine.begin() as c:
            for pid, name, local, state, lat, lon in PLACES:
                c.execute(text("INSERT INTO places (id, name, name_mr, name_hi, district, state, country, latitude,"
                               " longitude, population) VALUES (:i, :n, :l, :l, :n, :s, 'IN', :a, :o, 1000000)"),
                          {"i": pid, "n": name, "l": local, "s": state, "a": lat, "o": lon})  # fmt: skip
                c.execute(text("INSERT INTO place_names (name_norm, place_id) VALUES (:n, :i)"),
                          {"n": name.casefold(), "i": pid})  # fmt: skip
        engine.dispose()

        log = (tmp / "api.log").open("w")
        api = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", str(API_PORT),  # noqa: S603
                                "--no-access-log"], cwd=ROOT, env=env, stdout=log, stderr=log)  # fmt: skip
        site = subprocess.Popen([sys.executable, "-m", "http.server", str(WEB_PORT), "--bind", "127.0.0.1"],  # noqa: S603
                                cwd=web, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # fmt: skip
        try:
            wait(f"{API}/api/health", api)
            wait(WEB, site)
            for script, args in (("e2e.py", [WEB]), ("e2e_journey.py", [API, WEB])):
                subprocess.run([sys.executable, str(ROOT / "tools" / script), *args], cwd=ROOT, env=env, check=True)  # noqa: S603
        except BaseException:
            print("--- API log (end) ---", *(tmp / "api.log").read_text(errors="replace").splitlines()[-40:], sep="\n")
            raise
        finally:
            for process in (api, site):
                process.terminate()
                process.wait(timeout=10)


if __name__ == "__main__":
    main()
