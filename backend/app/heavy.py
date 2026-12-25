"""Guards for the calculations that take seconds: a few at a time, and each public result made only once.

A waiting request holds a server thread, and enough of them stop every other route: only the short report
calculations are waited for, by a bounded number of requests; everything else is turned away at once."""

import threading
from collections import Counter, OrderedDict
from collections.abc import Callable, Hashable
from contextlib import contextmanager

from fastapi import HTTPException
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.security import limiter

AT_ONCE = 2
WAIT_SECONDS = 60
CALCS_AT_ONCE = 4  # full report calculations, about a second of CPU each
CALC_WAITERS = 12  # requests that may wait for one of them, well under the server's 40 threads
CALC_WAIT_SECONDS = 30  # less than the app's own timeout of a request
RENDER_QUEUE = 4  # browser renders that may wait for one of the `pdf_workers`
RENDERS_PER_PERSON = 2
RENDERS_PER_ADDRESS = 3  # guests are free to make, so one network address cannot fill the queue with them

_gate = threading.BoundedSemaphore(AT_ONCE)
_calc_gate = threading.BoundedSemaphore(CALCS_AT_ONCE)
# uploaded files are opened apart from the calculations: a slow or hostile file does not make those busy
_file_gate = threading.BoundedSemaphore(AT_ONCE)
_calc_waiting = 0
_calc_lock = threading.Lock()
_renders: Counter = Counter()
_addresses: Counter = Counter()  # the same renders, by network address
_renders_lock = threading.Lock()


@contextmanager
def _admit(gate: threading.BoundedSemaphore):
    if not gate.acquire(blocking=False):
        raise HTTPException(503, "busy")
    try:
        yield
    finally:
        gate.release()


def slot():
    return _admit(_gate)


def file_slot():
    return _admit(_file_gate)


@contextmanager
def calculation(db: Session | None = None):
    """Admission to a report calculation, after a short wait when all are taken. `db` gives its connection back
    before the wait, so that waiting requests do not hold the pool."""
    global _calc_waiting
    if not _calc_gate.acquire(blocking=False):
        with _calc_lock:
            if _calc_waiting >= CALC_WAITERS:
                raise HTTPException(503, "busy")
            _calc_waiting += 1
        try:
            if db is not None:
                db.commit()
            if not _calc_gate.acquire(timeout=CALC_WAIT_SECONDS):
                raise HTTPException(503, "busy")
        finally:
            with _calc_lock:
                _calc_waiting -= 1
    try:
        yield
    finally:
        _calc_gate.release()


@contextmanager
def render(person: str, address: str = ""):
    """Admission to the browser: one person and one network address have at most a few renders going, and only a
    few wait for it in all."""
    with _renders_lock:
        if _renders[person] >= RENDERS_PER_PERSON or (address and _addresses[address] >= RENDERS_PER_ADDRESS):
            raise HTTPException(429, "rateLimited")
        if _renders.total() >= get_settings().pdf_workers + RENDER_QUEUE:
            raise HTTPException(503, "busy")
        _renders[person] += 1
        if address:
            _addresses[address] += 1
    try:
        yield
    finally:
        with _renders_lock:
            for counts, key in ((_renders, person), (_addresses, address)):
                if key:
                    counts[key] -= 1
                    if not counts[key]:
                        del counts[key]


@contextmanager
def pdf_slot(user_id: str, address: str):
    """Every PDF download. A request turned away as busy is not counted against the hourly limit."""
    with render(user_id, address):
        if not limiter.allow(f"pdf:{user_id}", get_settings().pdf_limit_per_hour):
            raise HTTPException(429, "rateLimited")
        yield


class Shared:
    """A small cache. Identical requests that arrive together wait for the one that is already calculating."""

    def __init__(self, size: int) -> None:
        self._size = size
        self._done: OrderedDict = OrderedDict()
        self._running: dict[Hashable, threading.Event] = {}
        self._lock = threading.Lock()

    def get(self, key: Hashable, charge: Callable[[], None], compute: Callable):
        """`charge` is called only when the result has to be calculated."""
        while True:
            with self._lock:
                if key in self._done:
                    self._done.move_to_end(key)
                    return self._done[key]
                event = self._running.get(key)
                if event is None:
                    event = self._running[key] = threading.Event()
                    break
            if not event.wait(WAIT_SECONDS):
                raise HTTPException(503, "busy")
        try:
            with slot():
                charge()
                value = compute()
            with self._lock:
                self._done[key] = value
                while len(self._done) > self._size:
                    self._done.popitem(last=False)
            return value
        finally:
            with self._lock:
                del self._running[key]
            event.set()

    def clear(self) -> None:
        with self._lock:
            self._done.clear()
