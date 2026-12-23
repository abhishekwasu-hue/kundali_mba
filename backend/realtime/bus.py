"""Channels of session events. One API process uses the in-process bus; set REDIS_URL when there are more, so that
what one process publishes reaches sockets held by another. Publishing is safe from any thread."""

import json
import logging
import threading
from collections.abc import Callable
from typing import Protocol

from backend.app.config import get_settings

log = logging.getLogger(__name__)
PREFIX = "consult:"
Listener = Callable[[dict], None]


class Bus(Protocol):
    def subscribe(self, channel: str, listener: Listener) -> Callable[[], None]: ...
    def publish(self, channel: str, message: dict) -> None: ...
    def close(self) -> None: ...


class InProcessBus:
    def __init__(self) -> None:
        self._listeners: dict[str, list[Listener]] = {}
        self._lock = threading.Lock()

    def subscribe(self, channel: str, listener: Listener) -> Callable[[], None]:
        with self._lock:
            self._listeners.setdefault(channel, []).append(listener)

        def leave() -> None:
            with self._lock:
                held = self._listeners.get(channel, [])
                if listener in held:
                    held.remove(listener)
                if not held:
                    self._listeners.pop(channel, None)

        return leave

    def deliver(self, channel: str, message: dict) -> None:
        with self._lock:
            listeners = list(self._listeners.get(channel, []))
        for listener in listeners:
            try:
                listener(message)
            except Exception as error:  # a closing socket must not stop the others
                log.warning("a listener failed: %s", type(error).__name__)

    publish = deliver

    def close(self) -> None:
        with self._lock:
            self._listeners.clear()


class RedisBus(InProcessBus):
    """The same, with Redis between processes. `client` is a redis.Redis (or anything shaped like it)."""

    def __init__(self, client) -> None:
        super().__init__()
        self._client = client
        self._pubsub = client.pubsub(ignore_subscribe_messages=True)
        self._pubsub.psubscribe(**{PREFIX + "*": self._receive})
        self._thread = self._pubsub.run_in_thread(sleep_time=0.05, daemon=True)

    def _receive(self, raw: dict) -> None:
        channel = raw["channel"].decode() if isinstance(raw["channel"], bytes) else raw["channel"]
        self.deliver(channel.removeprefix(PREFIX), json.loads(raw["data"]))

    def publish(self, channel: str, message: dict) -> None:
        self._client.publish(PREFIX + channel, json.dumps(message))

    def close(self) -> None:
        self._thread.stop()
        self._pubsub.close()
        super().close()


_bus: InProcessBus | None = None


def get_bus() -> InProcessBus:
    global _bus
    if _bus is None:
        url = get_settings().redis_url
        if url:
            import redis  # optional: only installations with more than one API process need it

            _bus = RedisBus(redis.Redis.from_url(url))
        else:
            _bus = InProcessBus()
    return _bus


def publish_events(events: list[tuple[str, dict]]) -> None:
    for session_id, message in events:
        get_bus().publish(session_id, message)
