"""Encryption at rest, sign-in tokens, one-time codes and rate limits."""

import base64
import hashlib
import hmac
import json
import secrets
import time
from collections import deque
from functools import cache
from threading import Lock

from cryptography.fernet import Fernet

from backend.app.config import get_settings

TOKEN_DAYS = 90


@cache
def _derive(purpose: str, configured: str) -> bytes:
    settings = get_settings()
    if not configured:
        if settings.production:
            raise RuntimeError("SECRET_KEY and DATA_ENCRYPTION_KEY must be set in production")
        configured = "development-only-" + purpose
    return hashlib.sha256(f"{purpose}:{configured}".encode()).digest()


def _fernet() -> Fernet:
    return Fernet(base64.urlsafe_b64encode(_derive("data", get_settings().data_encryption_key)))


def encrypt(value) -> str:
    return _fernet().encrypt(json.dumps(value, ensure_ascii=False).encode()).decode()


def decrypt(token: str):
    return json.loads(_fernet().decrypt(token.encode()))


def encrypt_bytes(data: bytes) -> bytes:
    return _fernet().encrypt(data)


def decrypt_bytes(data: bytes) -> bytes:
    return _fernet().decrypt(data)


def keyed_hash(value: str) -> str:
    return hmac.new(_derive("hash", get_settings().secret_key), value.encode(), hashlib.sha256).hexdigest()


def new_id() -> str:
    return secrets.token_hex(16)


def new_otp() -> str:
    return f"{secrets.randbelow(10**6):06d}"


def make_token(user_id: str, version: int = 0, seconds: int = TOKEN_DAYS * 86400) -> str:
    issued = int(time.time())
    body = f"{user_id}.{issued + seconds}.{issued}.{version}"
    return f"{body}.{keyed_hash('token:' + body)}"


def read_token(token: str) -> tuple[str, int, int] | None:
    """(user id, issued at, token version) of a genuine, unexpired token. The version is checked by the caller."""
    try:
        user_id, expires, issued, version, signature = token.split(".")
        expected = keyed_hash(f"token:{user_id}.{expires}.{issued}.{version}")
        good = hmac.compare_digest(signature.encode(), expected.encode())
        return (user_id, int(issued), int(version)) if good and int(expires) > time.time() else None
    except (ValueError, TypeError):
        return None


def make_download_key(item_id: str, seconds: int = 600) -> str:
    expires = int(time.time()) + seconds
    return f"{expires}.{keyed_hash(f'download:{item_id}:{expires}')}"


def check_download_key(key: str, item_id: str) -> bool:
    expires, _, signature = key.partition(".")
    if not expires.isdigit() or int(expires) < time.time():
        return False
    return hmac.compare_digest(signature.encode(), keyed_hash(f"download:{item_id}:{expires}").encode())


class RateLimiter:
    """Sliding window in memory. One API process runs on the VPS, so no shared store is needed."""

    SWEEP_EVERY = 1000

    def __init__(self) -> None:
        self._hits: dict[str, tuple[deque, float]] = {}
        self._calls = 0
        self._lock = Lock()

    def allow(self, key: str, limit: int, window: float = 3600, cost: int = 1) -> bool:
        current = time.monotonic()
        with self._lock:
            self._calls += 1
            if self._calls % self.SWEEP_EVERY == 0:  # forget keys with nothing left in their window
                for old in [k for k, (h, w) in self._hits.items() if h[-1] <= current - w]:
                    del self._hits[old]
            hits = self._hits[key][0] if key in self._hits else deque()
            while hits and hits[0] <= current - window:
                hits.popleft()
            allowed = len(hits) + cost <= limit
            if allowed:
                hits.extend([current] * cost)
            if hits:
                self._hits[key] = (hits, window)
            else:
                self._hits.pop(key, None)
            return allowed

    def clear(self) -> None:
        self._hits.clear()


limiter = RateLimiter()
