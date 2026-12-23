"""The server clock of running sessions: every second, bill, pause, end and send the running totals."""

import asyncio
import logging

from backend.app import db
from backend.app.consult import billing, calls
from backend.realtime.bus import publish_events

log = logging.getLogger(__name__)


def once() -> None:
    with db.session() as session:
        publish_events(calls.sync(session))  # first: a side the provider confirms is not silent
        publish_events(billing.run_due(session))


async def run(seconds: float) -> None:
    while True:
        try:
            await asyncio.to_thread(once)
        except Exception as error:
            log.error("the billing clock failed: %s", type(error).__name__)
        await asyncio.sleep(seconds)
