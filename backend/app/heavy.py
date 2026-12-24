"""Guards for the calculations that take seconds: a few at a time, and each public result made only once.

Nothing here makes a request wait for its turn: a waiting request holds a server thread, and enough of them stop
every other route."""

import threading
from collections import Counter, OrderedDict
from collections.abc import Callable, Hashable
from contextlib import contextmanager

from fastapi import HTTPException

from backend.app.config import get_settings
from backend.app.security import limiter

AT_ONCE = 2
WAIT_SECONDS = 60
CALCS_AT_ONCE = 4  # full report calculations, about a second of CPU each
RENDER_QUEUE = 4  # browser renders that may wait for one of the `pdf_workers`
RENDERS_PER_PERSON = 2

_gate = threading.BoundedSemaphore(AT_ONCE)
_calc_gate = threading.BoundedSemaphore(CALCS_AT_ONCE)
_renders: Counter = Counter()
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


def calculation():
    return _admit(_calc_gate)


@contextmanager
def render(person: str):
    """Admission to the browser: one person has at most a few renders going, and only a few wait for it in all."""
    with _renders_lock:
        if _renders[person] >= RENDERS_PER_PERSON:
            raise HTTPException(429, "rateLimited")
        if _renders.total() >= get_settings().pdf_workers + RENDER_QUEUE:
            raise HTTPException(503, "busy")
        _renders[person] += 1
    try:
        yield
    finally:
        with _renders_lock:
            _renders[person] -= 1
            if not _renders[person]:
                del _renders[person]


@contextmanager
def pdf_slot(user_id: str):
    """Every PDF download. A request turned away as busy is not counted against the hourly limit."""
    with render(user_id):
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
