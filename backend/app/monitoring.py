"""Health, metrics and error records, without personal data and without an outside service.

Counters live in this process and start at zero after a restart. Labels are the route's template (never the path,
which holds ids), the method and the status. Error records keep the exception's type and the code lines it passed
through, never its message: messages of database and validation errors can quote what a person typed.
"""

import contextlib
import hmac
import logging
import threading
import time
import traceback
from collections import Counter
from types import SimpleNamespace

from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import text

from backend.app import db
from backend.app.config import get_settings

router = APIRouter()
_lock = threading.Lock()
requests: Counter = Counter()  # (method, route, status)
seconds: Counter = Counter()  # (method, route)
errors: Counter = Counter()  # (exception type, file:line)


@contextlib.contextmanager
def timed(request: Request):
    """Count one request; the caller sets `.status`. A request that raises counts as 500."""
    seen, started = SimpleNamespace(status=500), time.monotonic()
    try:
        yield seen
    finally:
        route = getattr(request.scope.get("route"), "path", "unmatched")
        method = request.method if request.method in ("GET", "POST", "PUT", "PATCH", "DELETE") else "OTHER"
        with _lock:
            requests[method, route, seen.status] += 1
            seconds[method, route] += time.monotonic() - started


def describe(error: BaseException) -> str:
    """Type and code location of an error and of its causes, without any message."""
    parts, seen = [], set()
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        frames = traceback.extract_tb(error.__traceback__)[-8:]
        where = " <- ".join(f"{f.filename.rsplit('/', 3)[-1]}:{f.lineno} {f.name}" for f in reversed(frames))
        parts.append(f"{type(error).__name__} at {where or '?'}")
        error = error.__cause__ or error.__context__
    return "; caused by ".join(parts)


def record_error(error: BaseException) -> None:
    frames = traceback.extract_tb(error.__traceback__)
    where = f"{frames[-1].filename.rsplit('/', 1)[-1]}:{frames[-1].lineno}" if frames else "?"
    with _lock:
        errors[type(error).__name__, where] += 1


_scrubbing = False


def scrub_logs() -> None:
    """From now on every log record with an exception, of any logger, keeps only `describe` of it and is counted."""
    global _scrubbing
    if _scrubbing:
        return
    _scrubbing = True
    make = logging.getLogRecordFactory()

    def factory(*args, **kwargs):
        record = make(*args, **kwargs)
        if record.exc_info and record.exc_info[1] is not None:
            error = record.exc_info[1]
            record_error(error)
            record.msg, record.args = f"{record.getMessage()} [{describe(error)}]", ()
            record.exc_info = record.exc_text = None
        return record

    logging.setLogRecordFactory(factory)


def _database_up() -> bool:
    try:
        with db.session() as s:
            s.execute(text("SELECT 1"))
        return True
    except Exception:  # noqa: BLE001 - any failure means "not ready"; the message is not repeated
        return False


@router.get("/api/health/ready")
def ready():
    """For uptime checks: 200 only when the database answers."""
    up = _database_up()
    return JSONResponse({"ok": up}, 200 if up else 503)


def _labels(**values) -> str:
    return ",".join(f'{k}="{str(v).translate({34: None, 92: None, 10: None})}"' for k, v in values.items())


@router.get("/api/metrics")
def metrics(authorization: str = Header("")):
    """Prometheus text format. Off (404) without METRICS_TOKEN."""
    token = get_settings().metrics_token
    if not token:
        raise HTTPException(404, "not found")
    if not hmac.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        raise HTTPException(401, "not allowed")
    # first, and never under the lock: a dead pooled connection logs an error, and counting that record takes the lock
    lines = [f"kundli_database_up {int(_database_up())}"]
    with _lock:
        counted, spent, failed = dict(requests), dict(seconds), dict(errors)
    lines += [f"kundli_http_requests_total{{{_labels(method=m, route=r, status=s)}}} {n}"
              for (m, r, s), n in sorted(counted.items())]  # fmt: skip
    lines += [f"kundli_http_request_seconds_total{{{_labels(method=m, route=r)}}} {n:.3f}"
              for (m, r), n in sorted(spent.items())]  # fmt: skip
    lines += [f"kundli_errors_total{{{_labels(type=t, where=w)}}} {n}" for (t, w), n in sorted(failed.items())]
    return PlainTextResponse("\n".join(lines) + "\n")
