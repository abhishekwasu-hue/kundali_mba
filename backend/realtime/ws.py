"""WS /api/v1/realtime/sessions/{id}. The first frame is {"type":"auth","token":..., "last_seq": n} (a token in the
address would end up in access logs); messages after `last_seq` are sent again, so a reconnect misses nothing.

Client -> server: message {client_id, text}, typing, delivered {seq}, read {seq}, ping.
Server -> client: state, message, ack {client_id, seq}, typing, delivered, read, tick {billed_seconds, cost_paise},
low_balance, ended, error {code}.

Any frame counts as a sign of life; send `ping` at least every 15 seconds. The server closes a finished session's
socket (1000), a revoked token (4401) and more than a few sockets of one side (4429)."""

import asyncio
import json
import logging
from collections import Counter

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect

from backend.app import db
from backend.app.config import get_settings
from backend.app.consult import billing, chat
from backend.app.consult.common import participant
from backend.app.consult.models import OPEN_STATES, ConsultSession
from backend.app.deps import token_user
from backend.app.security import limiter
from backend.realtime.bus import get_bus, publish_events

log = logging.getLogger(__name__)
router = APIRouter()
AUTH_SECONDS = 10
MAX_AUTH_FRAME = 1_000
MAX_FRAME = 16_000
RECHECK_SECONDS = 30
QUEUE = 500
_connections: Counter = Counter()  # (session, side) -> open sockets in this process
_open: Counter = Counter()  # "all" -> sockets being served, signed in or not


def _work(fn):
    """One database transaction in a worker thread; what it wants published goes out after the commit."""
    with db.session() as session:
        result = fn(session)
        session.commit()
        publish_events(billing.take_events(session))
    return result


async def _db(fn):
    return await asyncio.to_thread(_work, fn)


def _presence(session_id: str, side: str, present: bool):
    def fn(session):
        row = billing.locked(session, session_id)
        billing.presence(session, row, side, present, billing.clock())
        return row.state, row.billed_seconds, row.cost_paise

    return fn


def _sign_in(session_id: str, token: str):
    def fn(session):
        found = token_user(session, f"Bearer {token}")
        if found is None:
            raise HTTPException(401, "not signed in")
        return participant(session, session_id, found[0])[1]

    return fn


def _check(session_id: str, token: str):
    """(the token still signs in, the session is still open)."""

    def fn(session):
        row = session.get(ConsultSession, session_id, populate_existing=True)
        return token_user(session, f"Bearer {token}") is not None, row.state in OPEN_STATES

    return fn


async def _handle(session_id: str, side: str, data: dict, send) -> None:
    kind = data.get("type")
    at = billing.clock()
    if kind == "message":
        client_id, text = str(data.get("client_id", "")), str(data.get("text", ""))
        message = await _db(lambda s: chat.send(s, session_id, side, client_id, text, at))
        get_bus().publish(session_id, message)
        marks = {key: True for key in ("held", "care") if message.get(key)}
        await send({"type": "ack", "client_id": client_id, "seq": message["seq"]} | marks)
    elif kind == "typing":
        get_bus().publish(session_id, {"type": "typing", "from": side})
    elif kind in ("delivered", "read"):
        seq = data.get("seq")
        if not isinstance(seq, int):
            raise HTTPException(422, "badMessage")
        get_bus().publish(session_id, await _db(lambda s: chat.receipt(s, session_id, side, kind, seq, at)))
    elif kind == "ping":
        await send({"type": "pong"})
    else:
        raise HTTPException(422, "badMessage")


def _wanted(message: dict, side: str) -> bool:
    """A sender is told by `ack`, not by its own echo."""
    if message["type"] == "message":
        return message["sender"] != side and not message.get("held")
    return message.get("from") != side


@router.websocket("/api/v1/realtime/sessions/{session_id}")
async def chat_socket(socket: WebSocket, session_id: str):
    await socket.accept()
    if _open["all"] >= get_settings().ws_max_sockets:
        await socket.close(4429)
        return
    _open["all"] += 1
    try:
        await _serve(socket, session_id)
    finally:
        _open["all"] -= 1


async def _serve(socket: WebSocket, session_id: str) -> None:
    try:
        text = await asyncio.wait_for(socket.receive_text(), AUTH_SECONDS)
        if len(text) > MAX_AUTH_FRAME:
            raise ValueError
        first = json.loads(text)
        token, last_seq = str(first["token"]), int(first.get("last_seq", 0))
        side = await _db(_sign_in(session_id, token))
    except HTTPException as error:
        await socket.close(4000 + error.status_code)
        return
    except (TimeoutError, ValueError, KeyError, TypeError, AttributeError):
        await socket.close(4400)
        return
    except WebSocketDisconnect:
        return
    if _connections[(session_id, side)] >= get_settings().ws_per_side:
        await socket.close(4429)
        return
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue = asyncio.Queue(QUEUE)
    lock = asyncio.Lock()

    async def send(message: dict) -> None:
        async with lock:
            await socket.send_text(json.dumps(message, ensure_ascii=False))

    def offer(message: dict) -> None:
        if _wanted(message, side) and not queue.full():  # a client that cannot keep up resumes on reconnect
            queue.put_nowait(message)

    leave = get_bus().subscribe(session_id, lambda message: loop.call_soon_threadsafe(offer, message))
    key = (session_id, side)
    _connections[key] += 1

    async def forward() -> None:
        while True:
            message = await queue.get()
            await send(message)
            over = message["type"] == "ended" or message.get("state") in ("declined", "expired")
            if over:
                await socket.close(1000)

    async def watch() -> None:
        """A token revoked or a session finished elsewhere closes the socket."""
        while True:
            await asyncio.sleep(RECHECK_SECONDS)
            signed_in, running = await _db(_check(session_id, token))
            if not signed_in or not running:
                await socket.close(1000 if signed_in else 4401)

    tasks = []
    try:
        state, seconds, paise = await _db(_presence(session_id, side, True))
        await send({"type": "state", "state": state, "billed_seconds": seconds, "cost_paise": paise})
        for message in await _db(lambda s: chat.history(s, session_id, last_seq, 1000, side)):
            await send(message)
        if state not in OPEN_STATES:
            await socket.close(1000)
            return
        tasks = [asyncio.create_task(forward()), asyncio.create_task(watch())]
        while True:
            text = await socket.receive_text()
            if len(text) > MAX_FRAME or not limiter.allow(f"ws:{session_id}:{side}", 20_000):
                await socket.close(4429)
                break
            data = None
            try:
                await _db(_presence(session_id, side, True))  # every frame is a sign of life
                data = json.loads(text)
                if not isinstance(data, dict):
                    raise ValueError
                await _handle(session_id, side, data, send)
            except HTTPException as error:
                known = isinstance(data, dict) and "client_id" in data
                which = {"client_id": str(data["client_id"])[:40]} if known else {}
                await send({"type": "error", "code": error.detail} | which)
            except ValueError:
                await send({"type": "error", "code": "badMessage"})
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        for task in tasks:
            task.cancel()
        leave()
        _connections[key] -= 1
        if not _connections[key]:
            del _connections[key]
            try:
                await _db(_presence(session_id, side, False))
            except Exception as error:  # the ticker notices the silence anyway
                log.warning("a disconnect was not recorded: %s", type(error).__name__)
