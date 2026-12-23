"""RFC 6238 time codes (SHA-1, 30 s, 6 digits), as authenticator apps make them."""

import base64
import hashlib
import hmac
import secrets
import struct
import time

STEP = 30


def new_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode()


def code_at(secret: str, step: int) -> str:
    digest = hmac.new(base64.b32decode(secret), struct.pack(">Q", step), hashlib.sha1).digest()
    at = digest[-1] & 0x0F
    return f"{(int.from_bytes(digest[at : at + 4], 'big') & 0x7FFFFFFF) % 10**6:06d}"


def match(secret: str, code: str, after: int, at: float | None = None) -> int | None:
    """The time step the code belongs to (one step either side), if it is later than the last one used."""
    current = int((at or time.time()) // STEP)
    for step in (current - 1, current, current + 1):
        if step > after and hmac.compare_digest(code_at(secret, step).encode(), code.encode()):
            return step
    return None


def uri(secret: str, account: str, issuer: str) -> str:
    from urllib.parse import quote

    return f"otpauth://totp/{quote(issuer)}:{quote(account)}?secret={secret}&issuer={quote(issuer)}"
