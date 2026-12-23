"""Job loop: narrate queued kundlis and remove expired guest data. Runs as a thread inside the API, or alone."""

import logging
import threading
import time

from backend.app import alerts, db, privacy, service
from backend.app.money import core, reconcile, reports

log = logging.getLogger(__name__)


def run_forever(stop: threading.Event, idle_seconds: float = 2.0) -> None:
    last_purge = float("-inf")  # purge at start, however long the machine has been up
    while not stop.is_set():
        try:
            with db.session() as session:
                if time.monotonic() - last_purge > 3600:
                    last_purge = time.monotonic()  # first, so that a failing purge does not run in a loop
                    service.purge_expired(session)
                    privacy.purge(session)
                    reconcile.daily(session)
                    core.settle(session)
                steps = (service.run_one_job, privacy.run_one_export, reports.run_one, alerts.run_one)
                if any(step(session) for step in steps):
                    continue
        except Exception:
            log.exception("worker loop error")
        stop.wait(idle_seconds)


if __name__ == "__main__":
    run_forever(threading.Event())
