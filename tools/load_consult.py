"""Load test: 200 concurrent paid chat sessions against a real API process, then the books are checked.

    PYTHONPATH=$PWD python tools/load_consult.py --database postgresql+pg8000://.../scratch [--sessions 200]

THE DATABASE IS DROPPED AND RECREATED. Give it one of its own, with "load" in its name. Starts uvicorn itself (fake
gateway), signs in seeded people with tokens, and drives HTTP and WebSocket like the app does. Exit code 1 when a
request fails or a total is off."""

import argparse
import asyncio
import json
import os
import socket
import statistics
import subprocess
import sys
import time

RATE = 1200  # paise per minute
CREDIT = 20_000


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", required=True)
    parser.add_argument("--sessions", type=int, default=200)
    parser.add_argument("--seconds", type=int, default=45, help="how long the sessions stay open")
    parser.add_argument("--messages", type=int, default=5, help="messages each user sends")
    return parser.parse_args()


def environment(database: str) -> dict:
    return {"DATABASE_URL": database, "SECRET_KEY": "load-test", "DATA_ENCRYPTION_KEY": "load-test",
            "PAYMENT_GATEWAY": "fake", "RUN_WORKER_IN_API": "false", "CONSULT_TICK_SECONDS": "1",
            "WRITE_LIMIT_PER_HOUR": "1000000"}  # fmt: skip


def seed(count: int) -> list[tuple[str, str, str]]:
    """(user token, astrologer token, astrologer id) per pair, with the user's wallet recharged through the ledger."""
    from backend.app import db
    from backend.app.consult import models as c
    from backend.app.deps import issue_token
    from backend.app.money import ledger
    from backend.app.money.models import MoneySetting
    from backend.app.security import keyed_hash, new_id

    engine = db.init_engine().kw["bind"]
    db.Base.metadata.drop_all(engine)
    db.Base.metadata.create_all(engine)
    people = []
    with db.session() as s:
        s.add(db.FeatureFlag(name="consult_chat", enabled=True))
        s.add(MoneySetting(key="consult:billing_unit", value='"second"', updated_by="load"))
        for number in range(count):
            user, helper = (db.User(id=new_id(), email_hash=keyed_hash(f"{kind}{number}"), age_confirmed_at=db.now())
                            for kind in ("u", "a"))  # fmt: skip
            s.add_all([user, helper])
            astrologer = c.Astrologer(id=new_id(), user_id=helper.id, status="approved", kyc_status="verified",
                                      display_name=f"A{number}", languages=",mr,", skills=",vedic,", online=True,
                                      linked_account_id="acc_load")  # fmt: skip
            s.add_all([astrologer, c.AstrologerRate(astrologer_id=astrologer.id, type="chat", paise_per_minute=RATE)])
            s.flush()
            ledger.lock_wallet(s, user.id)
            ledger.add_lot(s, user.id, CREDIT, "gateway_app")
            ledger.move_user(s, user.id, CREDIT, "gateway", "recharge", funding_path="gateway_app")
            people.append((issue_token(s, user), issue_token(s, helper), astrologer.id))
        s.commit()
    return people


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class Stats:
    def __init__(self):
        self.latency: dict[str, list[float]] = {}
        self.failures: list[str] = []
        self.frames: dict[str, int] = {}


async def timed(stats: Stats, name: str, call, status: int):
    started = time.perf_counter()
    reply = await call
    stats.latency.setdefault(name, []).append(time.perf_counter() - started)
    if reply.status_code != status:
        stats.failures.append(f"{name}: {reply.status_code} {reply.text[:80]}")
        raise RuntimeError(name)
    return reply.json()


async def one_pair(number, person, args, http, base_ws, stats: Stats, ready: asyncio.Barrier):
    import websockets

    user_token, astro_token, astrologer_id = person
    user = {"Authorization": f"Bearer {user_token}"}
    astro = {"Authorization": f"Bearer {astro_token}"}
    made = await timed(stats, "request", http.post(
        "/api/v1/sessions", json={"astrologer_id": astrologer_id, "platform": "web"},
        headers=user | {"Idempotency-Key": f"load-{number}"}), 201)  # fmt: skip
    session_id = made["id"]
    url = f"{base_ws}/api/v1/realtime/sessions/{session_id}"
    active, acks = asyncio.Event(), asyncio.Queue()

    async def reader(ws):
        async for text in ws:
            frame = json.loads(text)
            stats.frames[frame["type"]] = stats.frames.get(frame["type"], 0) + 1
            if frame["type"] == "state" and frame["state"] == "active":
                active.set()
            elif frame["type"] == "ack":
                acks.put_nowait(frame)
            elif frame["type"] == "error":
                stats.failures.append("socket: " + str(frame["code"]))

    async with websockets.connect(url, open_timeout=60) as mine, websockets.connect(url, open_timeout=60) as theirs:
        readers = []
        for ws, token in ((mine, user_token), (theirs, astro_token)):
            await ws.send(json.dumps({"type": "auth", "token": token}))
            readers.append(asyncio.create_task(reader(ws)))
        await timed(stats, "accept", http.post(f"/api/v1/sessions/{session_id}/accept", headers=astro), 200)
        await asyncio.wait_for(active.wait(), 60)
        await ready.wait()  # every session is open at the same time from here
        for index in range(args.messages):
            started = time.perf_counter()
            await mine.send(json.dumps({"type": "message", "client_id": f"m{index}", "text": "प्रश्न"}))
            await asyncio.wait_for(acks.get(), 60)
            stats.latency.setdefault("message", []).append(time.perf_counter() - started)
            for ws in (mine, theirs):
                await ws.send('{"type":"ping"}')
            await asyncio.sleep(args.seconds / max(args.messages, 1))
        # both sides end at once: it must be billed once
        ends = await asyncio.gather(*(timed(stats, "end", http.post(f"/api/v1/sessions/{session_id}/end", headers=who),
                                            200) for who in (user, astro)))  # fmt: skip
        if ends[0]["cost_paise"] != ends[1]["cost_paise"]:
            stats.failures.append("end: two different costs")
        for task in readers:
            task.cancel()


def check_totals(count: int) -> dict:
    from sqlalchemy import func, select

    from backend.app import db
    from backend.app.consult import billing
    from backend.app.consult import models as c
    from backend.app.money import reconcile
    from backend.app.money.models import LedgerEntry, Wallet

    with db.session() as s:
        total = func.coalesce(func.sum(LedgerEntry.amount_paise), 0)

        def account(kind):
            return s.scalar(select(total).where(LedgerEntry.account_id == kind))

        sessions = s.scalars(select(c.ConsultSession)).all()
        cost = sum(x.cost_paise for x in sessions)
        wrong = [x.id for x in sessions if x.cost_paise != billing.cost_of(x.rate_paise, "second", x.active_ms)[1]]
        out = {
            "sessions_ended": sum(x.state == "ended" for x in sessions),
            "billed_seconds": [min((x.billed_seconds for x in sessions), default=0),
                               max((x.billed_seconds for x in sessions), default=0)],
            "cost_paise": cost,
            "earnings_gross": s.scalar(select(func.sum(c.Earning.gross_paise))),
            "payable_plus_revenue": account("astro_payable") + account("revenue"),
            "session_hold": account("session_hold"),
            "ledger_sum": s.scalar(select(total)),
            "wallets_spent": count * CREDIT - s.scalar(select(func.sum(Wallet.cached_balance_paise))),
            "wrong_costs": len(wrong),
            # a session left open would be a mismatch too; the fake gateway has no orders to look up
            "reconciliation": [code for code, _ in reconcile._problems(s, db.now())],
        }  # fmt: skip
    out["ok"] = (out["sessions_ended"] == count and not wrong and not out["reconciliation"] and out["ledger_sum"] == 0
                 and out["session_hold"] == 0
                 and cost == out["earnings_gross"] == out["payable_plus_revenue"] == out["wallets_spent"])  # fmt: skip
    return out


async def drive(args, people, port: int, stats: Stats):
    import httpx2

    limits = httpx2.Limits(max_connections=500, max_keepalive_connections=500)
    async with httpx2.AsyncClient(base_url=f"http://127.0.0.1:{port}", timeout=120, limits=limits) as http:
        for _ in range(100):
            try:
                if (await http.get("/api/health")).status_code == 200:
                    break
            except httpx2.TransportError:
                await asyncio.sleep(0.2)
        ready = asyncio.Barrier(len(people))
        tasks = [asyncio.create_task(one_pair(n, p, args, http, f"ws://127.0.0.1:{port}", stats, ready))
                 for n, p in enumerate(people)]  # fmt: skip
        done, pending = await asyncio.wait(tasks, timeout=600, return_when=asyncio.FIRST_EXCEPTION)
        for task in pending:
            task.cancel()
        for task in done:
            if task.exception():
                stats.failures.append(f"task: {type(task.exception()).__name__} {task.exception()}")
        if pending:
            stats.failures.append(f"{len(pending)} sessions did not finish")


def main() -> int:
    args = arguments()
    if "load" not in args.database.rsplit("/", 1)[-1]:
        sys.exit('the database name must contain "load": it is wiped')
    os.environ.update(environment(args.database))
    people = seed(args.sessions)
    port = free_port()
    command = [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", str(port), "--log-level", "warning"]
    server = subprocess.Popen(command, env=os.environ.copy())  # noqa: S603 - our own interpreter and app
    stats, started = Stats(), time.monotonic()
    try:
        asyncio.run(drive(args, people, port, stats))
    finally:
        server.terminate()
        try:
            server.wait(timeout=30)
        except subprocess.TimeoutExpired:
            stats.failures.append("the server did not stop")
            server.kill()
    report = {"sessions": args.sessions, "wall_seconds": round(time.monotonic() - started, 1),
              "frames": stats.frames, "latency_ms": {
                  name: {"n": len(v), "median": round(statistics.median(v) * 1000),
                         "p95": round(sorted(v)[int(len(v) * 0.95) - 1] * 1000), "max": round(max(v) * 1000)}
                  for name, v in stats.latency.items()},
              "failures": len(stats.failures), "first_failures": stats.failures[:5],
              "totals": check_totals(args.sessions)}  # fmt: skip
    print(json.dumps(report, indent=1))
    return 0 if report["totals"]["ok"] and not stats.failures else 1


if __name__ == "__main__":
    sys.exit(main())
