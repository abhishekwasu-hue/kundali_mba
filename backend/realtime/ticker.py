"""The server clock of running sessions: every second, bill, pause, end and send the running totals."""

import asyncio
import logging

from backend.app import db
from backend.app.consult import billing, calls
from backend.realtime.bus import publish_events

log = logging.getLogger(__name__)


def once() -> None:
    rooms()  # first: a side the provider confirms is not silent
    bill()


def bill() -> None:
    with db.session() as session:
        publish_events(billing.run_due(session))


def rooms() -> None:
    with db.session() as session:
        publish_events(calls.sync(session))


async def _every(seconds: float, job, name: str) -> None:
    while True:
        try:
            await asyncio.to_thread(job)
        except Exception as error:
            log.error("%s failed: %s", name, type(error).__name__)
        await asyncio.sleep(seconds)


async def run(seconds: float) -> None:
    """Two loops of their own, so that a media server that answers slowly never delays the billing clock."""
    await asyncio.gather(_every(seconds, bill, "the billing clock"), _every(seconds, rooms, "the call check"))
