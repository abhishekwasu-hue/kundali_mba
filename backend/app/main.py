"""FastAPI application."""

import asyncio
import json
import re
import threading
from contextlib import asynccontextmanager
from html import escape

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend import i18n
from backend.app import accounts, assistant, cms, engagement, free, free_profiles, monitoring, share, site, worker
from backend.app.ai_review import routes as ai_review_routes
from backend.app.booking import routes as booking_routes
from backend.app.config import get_settings
from backend.app.consult import admin as consult_admin
from backend.app.consult import appointments as consult_appointments
from backend.app.consult import calls as consult_calls
from backend.app.consult import directory as consult_directory
from backend.app.consult import onboarding as consult_onboarding
from backend.app.consult import routes as consult_routes
from backend.app.family import routes as family_routes
from backend.app.flags import file_flag
from backend.app.money import routes as money_routes
from backend.app.partners import admin as partners_admin
from backend.app.partners import marketplace as partners_marketplace
from backend.app.partners import registration as partners_registration
from backend.app.routes import router
from backend.app.security import _derive, read_token
from backend.app.staff import admin as staff_admin
from backend.app.staff import pages as staff_pages
from backend.app.staff import promo as staff_promo
from backend.app.staff import support as staff_support
from backend.app.store import partners as store_partners
from backend.app.store import routes as store_routes
from backend.app.store import shipping as store_shipping
from backend.app.trust import routes as trust_routes
from backend.app.upload import routes as upload_routes
from backend.app.vastu import orders as vastu_orders
from backend.app.vastu import report as vastu_report
from backend.app.vastu import routes as vastu_routes
from backend.app.vastu import shares as vastu_shares
from backend.realtime import ticker, ws
from backend.updates import admin as updates_admin
from backend.updates import routes as updates_routes
from backend.updates import routes_delivery as updates_delivery

MAX_BODY = 32_000
# signed provider notices (bounces, delivery reports, inbound messages) come in batches larger than our own bodies
PROVIDER_PATHS = ("/api/v1/webhooks/ses", "/api/v1/webhooks/whatsapp")
MAX_PROVIDER_BODY = 512_000
END_PATH = re.compile(r"/api/v1/sessions/[^/]+/end")
# the two routes that take a file (a floor-plan image, a kundli), from a sender with a genuine token
UPLOAD_PATH = re.compile(
    r"/api/v1/vastu/properties/[^/]+/plans/-?\d{1,3}/image|/api/v1/uploads"
    r"|/api/v1/partners/me/temple-authorisations|/api/v1/bookings/[^/]+/proof"
)
UPLOAD_TIMEOUTS = 6  # times the usual time to send it


async def _read_body(request: Request, limit: int) -> bytes | None:
    """The whole body, or None when it is longer than allowed; kept on the request for the route."""
    chunks, size = [], 0
    async for chunk in request.stream():
        size += len(chunk)
        if size > limit:
            return None
        chunks.append(chunk)
    request._body = b"".join(chunks)  # what `request.body()` would have cached
    return request._body


def _holds_nul(value) -> bool:
    if isinstance(value, str):
        return "\x00" in value
    if isinstance(value, dict):
        return any(_holds_nul(k) or _holds_nul(v) for k, v in value.items())
    return isinstance(value, list) and any(_holds_nul(v) for v in value)


def _has_nul(request: Request, body: bytes) -> bool:
    """A NUL character in the address or in a JSON text. PostgreSQL stores none, so it is refused here rather than
    failing at the first write. Webhooks and uploads are files or signed bytes, not text of ours."""
    path = request.scope["path"]
    if "\x00" in path or any("\x00" in k or "\x00" in v for k, v in request.query_params.multi_items()):
        return True
    if b"\\u0000" not in body or path.startswith("/api/v1/webhooks/") or UPLOAD_PATH.fullmatch(path):
        return False
    try:
        return _holds_nul(json.loads(body))
    except (ValueError, RecursionError):  # not JSON: the route refuses it
        return False


REFUSALS = {401: "linkExpired", 429: "rateLimited", 503: "busy"}


def refusal_page(request: Request, error: StarletteHTTPException) -> HTMLResponse:
    wanted = [request.query_params.get("lang", "")]
    wanted += [part.strip()[:2].lower() for part in request.headers.get("accept-language", "").split(",")]
    lang = next((w for w in wanted if w in ("mr", "hi", "en")), "en")
    text = escape(i18n.t(REFUSALS.get(error.status_code, "somethingWrong"), lang))
    title = escape(i18n.t("appName", lang))
    return HTMLResponse(f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
                        '<meta name="viewport" content="width=device-width, initial-scale=1">'
                        f"<title>{title}</title></head><body><h1>{title}</h1><p>{text}</p></body></html>",
                        error.status_code, headers=error.headers)  # fmt: skip


def create_app() -> FastAPI:
    settings = get_settings()
    if settings.production:  # fail at start, not at the first request
        monitoring.scrub_logs()
        _derive("data", settings.data_encryption_key)
        _derive("hash", settings.secret_key)
        if file_flag("assistant") and not settings.assistant_helpline.strip():
            raise RuntimeError("ASSISTANT_HELPLINE is needed while assistant is on")
        if file_flag("public_site") and not settings.public_base_url:
            raise RuntimeError("PUBLIC_BASE_URL is needed while public_site is on")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        stop = threading.Event()
        threads = []
        if settings.run_worker_in_api:  # the outbox has its own loop
            threads = [threading.Thread(target=job, args=(stop,), daemon=True)
                       for job in (worker.run_forever, worker.send_forever, worker.review_forever)]  # fmt: skip
            for thread in threads:
                thread.start()
        clock = None
        if settings.consult_tick_seconds > 0:
            clock = asyncio.create_task(ticker.run(settings.consult_tick_seconds))
        yield
        if clock:
            clock.cancel()
        stop.set()
        for thread in threads:
            thread.join(timeout=5)

    app = FastAPI(
        title=i18n.t("appName", "en"),
        lifespan=lifespan,
        docs_url=None if settings.production else "/api/docs",
        redoc_url=None,
        openapi_url=None if settings.production else "/api/openapi.json",
    )

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, error: RequestValidationError):
        try:
            return await request_validation_exception_handler(request, error)
        except ValueError:  # the refused input is echoed, and a lone surrogate or NaN cannot be written out
            return JSONResponse({"detail": "badContent"}, 422)

    @app.exception_handler(StarletteHTTPException)
    async def refused(request: Request, error: StarletteHTTPException):
        """A PDF link is opened by the browser itself: a refusal is a short page in the reader's language."""
        path = request.url.path
        if request.method == "GET" and path.endswith("/pdf") and "text/html" in request.headers.get("accept", ""):
            return refusal_page(request, error)
        if (
            request.method == "GET"
            and error.status_code == 404
            and (page := site.not_found(path, request.headers.get("accept", "")))
        ):
            return page
        return await http_exception_handler(request, error)

    # A request keeps its database connection while it waits for a thread. With more requests in progress than
    # connections, the threads wait for connections whose holders wait for threads, so requests are queued here.
    in_progress = asyncio.Semaphore(2 * settings.db_pool_size)
    # ending a session stops a charge, so it has a lane of its own; it is bounded too, for the same reason
    ending = asyncio.Semaphore(max(1, settings.db_pool_size // 2))

    @app.middleware("http")
    async def limits_and_headers(request: Request, call_next):
        path, limit, wait = request.url.path, MAX_BODY, settings.body_timeout_seconds
        token = request.headers.get("authorization", "").removeprefix("Bearer ").strip()
        if request.method == "POST" and UPLOAD_PATH.fullmatch(path) and read_token(token) is not None:
            limit, wait = vastu_routes.MAX_IMAGE, wait * UPLOAD_TIMEOUTS  # the kundli upload allows the same
        if request.method == "POST" and path in PROVIDER_PATHS:
            limit = MAX_PROVIDER_BODY
        length = request.headers.get("content-length", "0")
        if not length.isdigit() or int(length) > limit:
            return JSONResponse({"detail": "request too large"}, 413)
        # the body is taken before a place in the queue, so a slow sender holds none
        try:
            body = await asyncio.wait_for(_read_body(request, limit), wait)
        except TimeoutError:
            return JSONResponse({"detail": "request timeout"}, 408)
        if body is None:
            return JSONResponse({"detail": "request too large"}, 413)
        if _has_nul(request, body):
            return JSONResponse({"detail": "badContent"}, 422)
        with monitoring.timed(request) as seen:
            if path == "/api/health":  # no database: never queued
                response = await call_next(request)
            else:
                async with ending if END_PATH.fullmatch(path) else in_progress:
                    response = await call_next(request)
            seen.status = response.status_code
        response.headers.update({
            "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer",
            "Cache-Control": "no-store", "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
        })  # fmt: skip
        if response.headers.get("content-type", "").startswith("application/json"):
            # the pages that run anything (admin, public site, API docs) are HTML and set their own policy
            response.headers.setdefault("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
        return response

    origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    if origins:
        app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"],
                           expose_headers=["Content-Disposition"])  # fmt: skip
    app.include_router(router)
    app.include_router(monitoring.router)
    app.include_router(accounts.router)
    app.include_router(engagement.router)
    app.include_router(free.router)
    app.include_router(free_profiles.router)
    app.include_router(store_shipping.router)  # before /webhooks/{provider}
    app.include_router(updates_delivery.router)  # likewise
    app.include_router(money_routes.router)
    app.include_router(updates_routes.router)
    app.include_router(updates_admin.router)
    app.include_router(assistant.router)
    app.include_router(share.router)
    app.include_router(site.router)
    app.include_router(store_routes.router)
    app.include_router(store_partners.router)
    app.include_router(cms.router)
    app.include_router(upload_routes.router)
    for module in (vastu_routes, vastu_shares, vastu_report, vastu_orders):
        app.include_router(module.router)
    app.include_router(staff_promo.router)
    app.include_router(ai_review_routes.router)
    for p17 in (partners_registration.router, partners_marketplace.router, partners_admin.router,
                partners_admin.rites_router, booking_routes.router, booking_routes.intro_router, booking_routes.admin,
                family_routes.router, trust_routes.router, trust_routes.admin):
        app.include_router(p17)
    for module in (consult_onboarding, consult_directory, consult_routes, consult_admin, consult_appointments,
                   consult_calls, ws):
        app.include_router(module.router)
    for staff_router in (staff_support.router, staff_support.admin, staff_admin.router, staff_pages.router):
        app.include_router(staff_router)

    @app.get("/api/health")
    def health():
        return {"ok": True}

    return app


app = create_app()
