"""Write docs/modules/openapi/A.json, B.json and C.json from the app: `python -m backend.tools.gen_openapi`."""

import json
from pathlib import Path

from fastapi import APIRouter, FastAPI
from fastapi.openapi.utils import get_openapi

from backend.app import accounts, engagement, free, free_profiles
from backend.app.money import routes as money_routes

FOLDER = Path(__file__).resolve().parents[2] / "docs" / "modules" / "openapi"
PATH = FOLDER / "A.json"
PATH_B = FOLDER / "B.json"
PATH_C = FOLDER / "C.json"


def _document(title: str, *routers: APIRouter) -> str:
    app = FastAPI()
    for router in routers:
        app.include_router(router)
    spec = get_openapi(title=title, version="1", routes=app.routes)
    return json.dumps(spec, indent=1, sort_keys=True) + "\n"


def document() -> str:
    """The M1 routes: accounts (A) and the devices, inbox and settings part of engagement (H)."""
    return _document("Accounts and profiles (M1)", accounts.router, engagement.router)


def document_b() -> str:
    return _document("Free astrology (M2)", free.router, free_profiles.router)


def document_c() -> str:
    """M3: money core, paid reports (C) and subscriptions (D)."""
    return _document("Money, paid reports and subscriptions (M3)", money_routes.router)


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    PATH.write_text(document(), encoding="utf-8")
    PATH_B.write_text(document_b(), encoding="utf-8")
    PATH_C.write_text(document_c(), encoding="utf-8")
