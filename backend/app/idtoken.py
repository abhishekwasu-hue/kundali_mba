"""Google and Apple id_token verification (RS256 against the provider's published keys)."""

import base64
import hashlib
import hmac
import json
import time
import urllib.request

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from backend.app.config import get_settings

PROVIDERS = {
    "google": ({"accounts.google.com", "https://accounts.google.com"}, "https://www.googleapis.com/oauth2/v3/certs"),
    "apple": ({"https://appleid.apple.com"}, "https://appleid.apple.com/auth/keys"),
}
KEY_CACHE_SECONDS = 3600
_cache: dict[str, tuple[float, list]] = {}


class BadToken(Exception):
    pass


class Unavailable(Exception):
    """Not configured, or the provider's keys could not be read."""


def _b64(part: str) -> bytes:
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def _keys(provider: str, refresh: bool = False) -> list:
    configured = getattr(get_settings(), f"{provider}_jwks")
    try:
        if configured:
            return json.loads(configured)["keys"]
        at, keys = _cache.get(provider, (0.0, []))
        age = time.monotonic() - at
        if not keys or age > KEY_CACHE_SECONDS or (refresh and age > 60):
            with urllib.request.urlopen(PROVIDERS[provider][1], timeout=10) as reply:  # noqa: S310 - fixed https URL
                keys = json.load(reply)["keys"]
            _cache[provider] = (time.monotonic(), keys)
        return keys
    except (OSError, ValueError, KeyError) as error:
        raise Unavailable from error


def verify(provider: str, token: str, nonce: str) -> dict:
    """The claims of a genuine token for one of our client ids, carrying `nonce` (or its SHA-256, as Apple apps do)."""
    audiences = {a.strip() for a in getattr(get_settings(), f"{provider}_client_ids").split(",") if a.strip()}
    if not audiences:
        raise Unavailable
    try:
        claims = _signed(provider, token)
        aud = claims["aud"] if isinstance(claims["aud"], list) else [claims["aud"]]
        expected = (nonce, hashlib.sha256(nonce.encode()).hexdigest())
        if (
            claims["iss"] not in PROVIDERS[provider][0]
            or not audiences.intersection(aud)
            or float(claims["exp"]) <= time.time()
            or not any(hmac.compare_digest(str(claims.get("nonce", "")).encode(), e.encode()) for e in expected)
            or not claims["sub"]
        ):
            raise BadToken
        return claims
    except (InvalidSignature, ValueError, KeyError, TypeError, AttributeError) as error:
        raise BadToken from error


def _signed(provider: str, token: str) -> dict:
    """The claims of a token signed by one of the provider's published keys; nothing else is checked here."""
    head, body, signature = token.split(".")
    header, claims = json.loads(_b64(head)), json.loads(_b64(body))
    if header["alg"] != "RS256":
        raise BadToken
    kid = header["kid"]
    key = next((k for k in _keys(provider) if k.get("kid") == kid), None)
    key = key or next((k for k in _keys(provider, refresh=True) if k.get("kid") == kid), None)
    if key is None:
        raise BadToken
    public = rsa.RSAPublicNumbers(
        int.from_bytes(_b64(key["e"]), "big"), int.from_bytes(_b64(key["n"]), "big")
    ).public_key()
    public.verify(_b64(signature), f"{head}.{body}".encode(), padding.PKCS1v15(), hashes.SHA256())
    return claims


def verify_service(token: str, audience: str, email: str) -> dict:
    """A Google-signed token of one service account for one audience (an authenticated Pub/Sub push)."""
    try:
        claims = _signed("google", token)
        if (
            claims["iss"] not in PROVIDERS["google"][0]
            or claims["aud"] != audience
            or float(claims["exp"]) <= time.time()
            or claims["email"] != email
            or claims["email_verified"] is not True
        ):
            raise BadToken
        return claims
    except (InvalidSignature, ValueError, KeyError, TypeError, AttributeError) as error:
        raise BadToken from error
