"""Call providers behind one interface (docs/REALTIME.md): LiveKit, a fake for tests and development, and a stub
for masked PSTN calls. No SDK: a LiveKit token is an HS256 JWT and the room service is JSON over HTTP."""

import base64
import hashlib
import hmac
import json
import time
import urllib.request
from typing import Protocol

from backend.app.config import get_settings
from backend.app.money.gateway import NotConfigured

SERVICE = "/twirp/livekit.RoomService/"
TIMEOUT_SECONDS = 3


class CallProvider(Protocol):
    url: str

    def token(self, room: str, identity: str, video: bool) -> str: ...
    def create_room(self, room: str, max_participants: int = 2) -> None: ...
    def listen_token(self, room: str, identity: str) -> str: ...
    def close_room(self, room: str) -> None: ...
    def participants(self, room: str) -> dict[str, str]: ...
    def event(self, body: bytes, authorization: str) -> dict: ...


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign_jwt(claims: dict, secret: str) -> str:
    head = _b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()) + "." + _b64(json.dumps(claims).encode())
    return head + "." + _b64(hmac.new(secret.encode(), head.encode(), hashlib.sha256).digest())


def read_jwt(token: str, secret: str) -> dict:
    """The claims of an HS256 token signed with `secret` and not expired; ValueError otherwise."""
    head, body, signature = token.split(".")
    if json.loads(_unb64(head)).get("alg") != "HS256":
        raise ValueError("algorithm")
    wanted = hmac.new(secret.encode(), f"{head}.{body}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(wanted, _unb64(signature)):
        raise ValueError("signature")
    claims = json.loads(_unb64(body))
    if claims["exp"] < time.time():
        raise ValueError("expired")
    return claims


class LiveKit:
    def __init__(self, url: str, api_url: str, key: str, secret: str, ttl: int = 300) -> None:
        self.url, self._api, self._key, self._secret, self._ttl = url, api_url.rstrip("/"), key, secret, ttl

    def _sign(self, claims: dict, seconds: int) -> str:
        at = int(time.time())
        return sign_jwt({"iss": self._key, "nbf": at - 10, "exp": at + seconds, **claims}, self._secret)

    def token(self, room: str, identity: str, video: bool) -> str:
        """Join one room as one side. The room must exist already (rooms are not created by joining)."""
        grant = {"roomJoin": True, "room": room, "canPublish": True, "canSubscribe": True, "canPublishData": False,
                 "canPublishSources": ["microphone", "camera"] if video else ["microphone"]}  # fmt: skip
        return self._sign({"sub": identity, "video": grant}, self._ttl)

    def listen_token(self, room: str, identity: str) -> str:
        """A viewer of a live session: hears and sees, publishes nothing."""
        grant = {"roomJoin": True, "room": room, "canPublish": False, "canSubscribe": True, "canPublishData": False}
        return self._sign({"sub": identity, "video": grant}, self._ttl)

    def _call(self, method: str, payload: dict, grant: dict) -> dict:
        token = self._sign({"video": grant}, 60)
        request = urllib.request.Request(  # noqa: S310
            self._api + SERVICE + method, json.dumps(payload).encode(),
            {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}, method="POST",
        )  # fmt: skip
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as reply:  # noqa: S310
            return json.load(reply)

    def create_room(self, room: str, max_participants: int = 2) -> None:
        payload = {"name": room, "max_participants": max_participants, "empty_timeout": 600}
        self._call("CreateRoom", payload, {"roomCreate": True})

    def close_room(self, room: str) -> None:
        try:
            self._call("DeleteRoom", {"room": room}, {"roomCreate": True})
        except urllib.error.HTTPError as error:
            if error.code != 404:  # already gone
                raise

    def participants(self, room: str) -> dict[str, str]:
        """Who is in: identity -> the id of that connection."""
        found = self._call("ListParticipants", {"room": room}, {"roomAdmin": True, "room": room})
        # Only someone who is in: JOINING is the default value and may be left out of the JSON, and a participant
        # that has left can linger as DISCONNECTED. Counting too little is safe, counting too much is a charge.
        return {p["identity"]: str(p.get("sid", "")) for p in found.get("participants", [])
                if p.get("state") in ("JOINED", "ACTIVE", 1, 2)}  # fmt: skip

    def event(self, body: bytes, authorization: str) -> dict:
        """A webhook: the Authorization header is a token of our key that carries the hash of the body."""
        claims = read_jwt(authorization.removeprefix("Bearer "), self._secret)
        digest = base64.b64encode(hashlib.sha256(body).digest()).decode()
        if claims.get("iss") != self._key or not hmac.compare_digest(str(claims.get("sha256", "")), digest):
            raise ValueError("body")
        return json.loads(body)


class FakeCalls(LiveKit):
    """Rooms in memory; the same tokens and webhook signatures as LiveKit. Never in production."""

    def __init__(self) -> None:
        super().__init__("wss://calls.invalid", "http://calls.invalid", "fake-key", "fake-secret-for-tests-only-32ch")
        self.rooms: dict[str, set[str]] = {}
        self.sids: dict[tuple[str, str], str] = {}
        self.closed: list[str] = []
        self.down = False

    def _up(self) -> None:
        if self.down:
            raise OSError("provider down")

    def create_room(self, room: str, max_participants: int = 2) -> None:
        self._up()
        self.rooms.setdefault(room, set())

    def close_room(self, room: str) -> None:
        self._up()
        self.rooms.pop(room, None)
        self.closed.append(room)

    def participants(self, room: str) -> dict[str, str]:
        self._up()
        return {i: self.sids.get((room, i), "") for i in self.rooms.get(room, set())}

    def signed(self, payload: dict) -> tuple[bytes, str]:
        body = json.dumps(payload).encode()
        digest = base64.b64encode(hashlib.sha256(body).digest()).decode()
        return body, self._sign({"sha256": digest}, 60)


FAKE = FakeCalls()


def get_calls() -> CallProvider:
    settings = get_settings()
    if settings.call_provider == "fake" and not settings.production:
        return FAKE
    keys = (settings.livekit_url, settings.livekit_api_url, settings.livekit_api_key, settings.livekit_api_secret)
    if settings.call_provider == "livekit" and all(keys):
        return LiveKit(*keys)
    raise NotConfigured("callsUnavailable")


def calls_ready() -> bool:
    try:
        get_calls()
    except NotConfigured:
        return False
    return True


def ice_servers(identity: str, at: float | None = None) -> list[dict]:
    """Short-lived TURN credentials for coturn's `use-auth-secret` (the user name is "expiry:identity"). The expiry
    is rounded to a step, so one side of one session keeps one user name and coturn's per-user quota holds; it lies
    between one and two lifetimes ahead."""
    settings = get_settings()
    if not (settings.turn_host and settings.turn_secret):
        return []
    ttl = settings.turn_ttl_seconds
    user = f"{(int(at or time.time()) // ttl + 2) * ttl}:{identity}"
    password = base64.b64encode(hmac.new(settings.turn_secret.encode(), user.encode(), hashlib.sha1).digest())
    host = settings.turn_host
    return [{"urls": [f"turn:{host}:3478?transport=udp", f"turn:{host}:3478?transport=tcp"],
             "username": user, "credential": password.decode()}]  # fmt: skip


class PstnProvider(Protocol):
    def start_masked_call(self, session_id: str, side_numbers: tuple[str, str]) -> str: ...


class NoPstn:
    """Masked PSTN calling (Exotel or another) is not chosen yet (docs/OPEN_QUESTIONS.md): every call is refused."""

    def start_masked_call(self, session_id: str, side_numbers: tuple[str, str]) -> str:
        raise NotConfigured("callsUnavailable")


def get_pstn() -> PstnProvider:
    return NoPstn()
