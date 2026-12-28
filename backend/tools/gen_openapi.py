"""Write docs/modules/openapi/A.json, B.json, C.json and E.json from the app: `python -m backend.tools.gen_openapi`."""

import json
from pathlib import Path

from fastapi import APIRouter, FastAPI
from fastapi.openapi.utils import get_openapi

from backend.app import accounts, assistant, engagement, free, free_profiles, share
from backend.app.consult import admin as consult_admin
from backend.app.consult import appointments as consult_appointments
from backend.app.consult import calls as consult_calls
from backend.app.consult import directory as consult_directory
from backend.app.consult import onboarding as consult_onboarding
from backend.app.consult import routes as consult_routes
from backend.app.money import routes as money_routes
from backend.app.store import routes as store_routes
from backend.app.upload import routes as upload_routes
from backend.app.vastu import orders as vastu_orders
from backend.app.vastu import report as vastu_report
from backend.app.vastu import routes as vastu_routes
from backend.app.vastu import shares as vastu_shares
from backend.updates import admin as updates_admin
from backend.updates import routes as updates_routes
from backend.updates import routes_delivery as updates_delivery

FOLDER = Path(__file__).resolve().parents[2] / "docs" / "modules" / "openapi"
PATH = FOLDER / "A.json"
PATH_B = FOLDER / "B.json"
PATH_C = FOLDER / "C.json"
PATH_E = FOLDER / "E.json"
PATH_F = FOLDER / "F.json"
PATH_G = FOLDER / "G.json"
PATH_V = FOLDER / "V.json"
PATH_UPLOAD = FOLDER / "upload.json"
PATH_UPDATES = FOLDER / "updates.json"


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


def document_e() -> str:
    """M4: chat consultations (the WebSocket is described in backend/realtime/ws.py)."""
    return _document("Consultations (M4, M5)", consult_onboarding.router, consult_directory.router,
                     consult_routes.router, consult_admin.router, consult_appointments.router,
                     consult_calls.router)  # fmt: skip


def document_f() -> str:
    """The M7 assistant and share cards."""
    return _document("Assistant and share cards (M7)", assistant.router, share.router)


def document_g() -> str:
    return _document("Store, puja booking and live sessions (M8)", store_routes.router)


def document_v() -> str:
    return _document("Vastu (V)", vastu_routes.router, vastu_shares.router, vastu_report.router,
                     vastu_orders.router)


def document_upload() -> str:
    return _document("Own kundli upload", upload_routes.router)


def document_updates() -> str:
    """Subscription updates (change order 16)."""
    return _document("Subscription updates", updates_routes.router, updates_delivery.router, updates_admin.router)


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    PATH.write_text(document(), encoding="utf-8")
    PATH_B.write_text(document_b(), encoding="utf-8")
    PATH_C.write_text(document_c(), encoding="utf-8")
    PATH_E.write_text(document_e(), encoding="utf-8")
    PATH_F.write_text(document_f(), encoding="utf-8")
    PATH_G.write_text(document_g(), encoding="utf-8")
    PATH_V.write_text(document_v(), encoding="utf-8")
    PATH_UPLOAD.write_text(document_upload(), encoding="utf-8")
    PATH_UPDATES.write_text(document_updates(), encoding="utf-8")
