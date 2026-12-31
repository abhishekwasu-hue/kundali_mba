"""Job loop: narrate queued kundlis and remove expired guest data. Runs as a thread inside the API, or alone."""

import importlib
import importlib.util
import logging
import threading
import time

from backend.app import alerts, db, notify, privacy, service
from backend.app.ai_review import service as ai_review
from backend.app.booking import service as bookings
from backend.app.config import get_settings
from backend.app.consult import appointments, billing, calls, earnings, retention
from backend.app.consult.privacy import delete_blocker
from backend.app.money import core, reconcile, reports
from backend.app.store import orders as store_orders
from backend.app.vastu import privacy as vastu_privacy
from backend.realtime.bus import publish_events
from backend.updates import contract as updates

log = logging.getLogger(__name__)
privacy.DELETE_BLOCKERS.append(delete_blocker)


def _step(session, job, default=None):
    """One part of a round: its failure is logged and undone, and the other parts still run."""
    try:
        return job(session)
    except Exception as error:
        session.rollback()
        billing.take_events(session)
        log.error("worker step %s failed: %s", getattr(job, "__name__", "?"), type(error).__name__)
        return default


def _bill(session) -> None:
    publish_events(billing.run_due(session))  # the API's own ticker does this too


def _rooms(session) -> None:
    # the API's ticker asks the provider; this process does it only when that ticker is switched off
    if get_settings().consult_tick_seconds <= 0:
        publish_events(calls.sync(session))


def _reminders(session) -> None:
    """Family tithi and prediction diary reminders (PROMPT 17 part 3)."""
    for module, name in (("backend.app.family.service", "run_reminders"),
                         ("backend.app.trust.service", "run_diary_reminders")):  # fmt: skip
        if importlib.util.find_spec(module):
            job = getattr(importlib.import_module(module), name)
            _step(session, lambda s, job=job: (job(s, billing.clock()), s.commit()))


def _purge(session) -> None:
    for job in (service.purge_expired, privacy.purge, lambda s: retention.purge(s, billing.clock()),
                lambda s: earnings.scheduled(s, billing.clock()), store_orders.clear_addresses,
                lambda s: vastu_privacy.purge(s, billing.clock()), bookings.purge, _reminders,
                reconcile.daily):  # fmt: skip
        _step(session, job)


def send_forever(stop: threading.Event, idle_seconds: float = 2.0) -> None:
    """The outbox in a loop of its own: a slow mail server holds up no billing and no report."""
    while not stop.is_set():
        try:
            with db.session() as session:
                if any(_step(session, step) for step in (notify.run_one, updates.run_send_one)):
                    continue
        except Exception as error:
            log.error("outbox loop error: %s", type(error).__name__)
        stop.wait(idle_seconds)


def run_forever(stop: threading.Event, idle_seconds: float = 2.0) -> None:
    last_purge = float("-inf")  # purge at start, however long the machine has been up
    while not stop.is_set():
        try:
            with db.session() as session:
                if time.monotonic() - last_purge > 3600:
                    last_purge = time.monotonic()  # first, so that a failing purge does not run in a loop
                    _step(session, _purge)
                for job in (_rooms, _bill, appointments.run_due, store_orders.expire, store_orders.sweep_live,
                            bookings.run_due):
                    _step(session, job)
                steps = (core.settle_one, service.run_one_job, privacy.run_one_export, reports.run_one, alerts.run_one,
                         updates.run_billing_one, updates.run_plan_one)
                if any(_step(session, step) for step in steps):
                    continue
        except Exception:
            log.exception("worker loop error")
        stop.wait(idle_seconds)


def review_forever(stop: threading.Event, idle_seconds: float = 5.0) -> None:
    """The check of premium reports waits minutes for its answer, so it has a loop of its own."""
    while not stop.is_set():
        try:
            with db.session() as session:
                if _step(session, ai_review.run_one):
                    continue
        except Exception as error:
            log.error("review loop error: %s", type(error).__name__)
        stop.wait(idle_seconds)


if __name__ == "__main__":
    stopping = threading.Event()
    threading.Thread(target=review_forever, args=(stopping,), name="review", daemon=True).start()
    threading.Thread(target=send_forever, args=(stopping,), name="outbox", daemon=True).start()
    run_forever(stopping)
