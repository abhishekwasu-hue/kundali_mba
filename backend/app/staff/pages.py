"""The admin web app at /admin: static files; every piece of data comes from the role-checked API."""

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend import i18n
from backend.app.flags import feature

WEB = Path(__file__).resolve().parent / "web"
HEADERS = {"Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; "
                                      "form-action 'self'"}  # fmt: skip
router = APIRouter(dependencies=[feature("admin")], include_in_schema=False)


@router.get("/admin")
def index():
    return FileResponse(WEB / "index.html", headers=HEADERS)


@router.get("/admin/assets/{name}")
def asset(name: str):
    files = {"admin.js": "text/javascript", "admin.css": "text/css"}
    if name not in files:
        raise HTTPException(404, "not found")
    return FileResponse(WEB / name, media_type=files[name], headers=HEADERS)


@router.get("/admin/strings")
def strings(lang: str = "en"):
    table = i18n.strings().get(lang, i18n.strings()["en"])
    return {key: value for key, value in table.items() if key.startswith("adm")}
