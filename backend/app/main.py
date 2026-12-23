"""FastAPI application."""

import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend import i18n
from backend.app import accounts, engagement, free, free_profiles, worker
from backend.app.config import get_settings
from backend.app.money import routes as money_routes
from backend.app.routes import router
from backend.app.security import _derive

MAX_BODY = 32_000


def create_app() -> FastAPI:
    settings = get_settings()
    if settings.production:  # fail at start, not at the first request
        _derive("data", settings.data_encryption_key)
        _derive("hash", settings.secret_key)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        stop = threading.Event()
        thread = None
        if settings.run_worker_in_api:
            thread = threading.Thread(target=worker.run_forever, args=(stop,), daemon=True)
            thread.start()
        yield
        stop.set()
        if thread:
            thread.join(timeout=5)

    app = FastAPI(
        title=i18n.t("appName", "en"),
        lifespan=lifespan,
        docs_url=None if settings.production else "/api/docs",
        redoc_url=None,
        openapi_url=None if settings.production else "/api/openapi.json",
    )

    @app.middleware("http")
    async def limits_and_headers(request: Request, call_next):
        length = request.headers.get("content-length", "0")
        if not length.isdigit() or int(length) > MAX_BODY:
            return JSONResponse({"detail": "request too large"}, 413)
        response = await call_next(request)
        response.headers.update({
            "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer",
            "Cache-Control": "no-store", "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
        })  # fmt: skip
        return response

    origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    if origins:
        app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"],
                           expose_headers=["Content-Disposition"])  # fmt: skip
    app.include_router(router)
    app.include_router(accounts.router)
    app.include_router(engagement.router)
    app.include_router(free.router)
    app.include_router(free_profiles.router)
    app.include_router(money_routes.router)

    @app.get("/api/health")
    def health():
        return {"ok": True}

    return app


app = create_app()
