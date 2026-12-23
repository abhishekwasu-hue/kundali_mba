"""Guards for the calculations that take seconds: a few at a time, and each public result made only once."""

import threading
from collections import OrderedDict
from collections.abc import Callable, Hashable
from contextlib import contextmanager

from fastapi import HTTPException

AT_ONCE = 2
WAIT_SECONDS = 60

_gate = threading.BoundedSemaphore(AT_ONCE)


@contextmanager
def slot():
    if not _gate.acquire(blocking=False):
        raise HTTPException(503, "busy")
    try:
        yield
    finally:
        _gate.release()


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
