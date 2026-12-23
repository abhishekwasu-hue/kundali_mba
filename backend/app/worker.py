"""Job loop: narrate queued kundlis and remove expired guest data. Runs as a thread inside the API, or alone."""

import logging
import threading
import time

from backend.app import db, privacy, service

log = logging.getLogger(__name__)


def run_forever(stop: threading.Event, idle_seconds: float = 2.0) -> None:
    last_purge = 0.0
    while not stop.is_set():
        try:
            with db.session() as session:
                if time.monotonic() - last_purge > 3600:
                    service.purge_expired(session)
                    privacy.purge(session)
                    last_purge = time.monotonic()
                if service.run_one_job(session) or privacy.run_one_export(session):
                    continue
        except Exception:
            log.exception("worker loop error")
        stop.wait(idle_seconds)


if __name__ == "__main__":
    run_forever(threading.Event())
