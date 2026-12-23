"""Write docs/modules/openapi/A.json from the app: `python -m backend.tools.gen_openapi`."""

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from backend.app import accounts, engagement

PATH = Path(__file__).resolve().parents[2] / "docs" / "modules" / "openapi" / "A.json"


def document() -> str:
    """The M1 routes: accounts (A) and the devices, inbox and settings part of engagement (H)."""
    app = FastAPI()
    app.include_router(accounts.router)
    app.include_router(engagement.router)
    spec = get_openapi(title="Accounts and profiles (M1)", version="1", routes=app.routes)
    return json.dumps(spec, indent=1, sort_keys=True) + "\n"


if __name__ == "__main__":
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(document(), encoding="utf-8")
