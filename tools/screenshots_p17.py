"""PROMPT 17 review pack: the public "join as a service partner" page on a phone and on a desktop, in mr, hi and en.

    python tools/screenshots_p17.py [http://127.0.0.1:8000]    # docs/review/screenshots_p17/*.png

With no address it starts its own API on an empty scratch SQLite database with `public_site` and `partner_signup` on.
The page holds no personal data.
"""

import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "review" / "screenshots_p17"
SIZES = {"phone": {"width": 390, "height": 844}, "desktop": {"width": 1280, "height": 900}}
PORT = 8765


def _serve(folder: Path) -> tuple[subprocess.Popen, str]:
    features = yaml.safe_load((ROOT / "config" / "features.yaml").read_text(encoding="utf-8"))
    features |= {"public_site": True, "partner_signup": True}
    (folder / "features.yaml").write_text(yaml.safe_dump(features), encoding="utf-8")
    env = os.environ | {"DATABASE_URL": f"sqlite:///{folder / 'p17.db'}",
                        "FEATURES_FILE": str(folder / "features.yaml"),
                        "PYTHONPATH": str(ROOT)}  # fmt: skip
    make = "from backend.app import db; db.Base.metadata.create_all(db.init_engine().kw['bind'])"
    subprocess.run([sys.executable, "-c", make], cwd=ROOT, env=env, check=True)  # noqa: S603
    server = subprocess.Popen(  # noqa: S603
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", str(PORT)], cwd=ROOT, env=env
    )
    base = f"http://127.0.0.1:{PORT}"
    for _ in range(120):
        try:
            urllib.request.urlopen(f"{base}/en/join", timeout=2)  # noqa: S310
            return server, base
        except OSError:
            time.sleep(0.5)
    server.kill()
    raise SystemExit("the API did not answer /en/join")


def shoot(base: str) -> None:
    from playwright.sync_api import sync_playwright

    OUT.mkdir(parents=True, exist_ok=True)
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(**options)
        for name, size in SIZES.items():
            page = browser.new_page(viewport=size)
            for lang in ("mr", "hi", "en"):
                reply = page.goto(f"{base}/{lang}/join", wait_until="networkidle")
                if reply is None or reply.status != 200:
                    raise SystemExit(f"/{lang}/join: {reply and reply.status}")
                page.screenshot(path=OUT / f"join_{lang}_{name}.png", full_page=True)
            page.close()
        browser.close()


def main() -> None:
    if len(sys.argv) > 1:
        shoot(sys.argv[1].rstrip("/"))
        return
    with tempfile.TemporaryDirectory() as folder:
        server, base = _serve(Path(folder))
        try:
            shoot(base)
        finally:
            server.terminate()
            server.wait(timeout=20)


if __name__ == "__main__":
    main()
