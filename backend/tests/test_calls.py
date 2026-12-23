# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""M5: voice and video sessions (the provider's word is the presence), webhooks and the providers. No network."""

import base64
import hashlib
import hmac
import io
import json
import urllib.error
import urllib.request
from datetime import UTC, timedelta

import pytest

from backend.app import config, db, worker
from backend.app.consult import billing, calls, providers
from backend.app.money.gateway import NotConfigured
from backend.realtime import ticker
from backend.tests.test_consult import (  # noqa: F401 - fixtures
    API,
    act,
    clock,
    detail,
    get_session,
    held,
    ok,
    onboard,
    presence,
    quiet_ticker,
    refused,
    request,
    types,
)
from backend.tests.test_money import admin, books_agree, client, recharge, sign_in, user  # noqa: F401 - fixtures

RATE = 1000
_ids = iter(range(1, 10_000))


def switch(*names, on=True):
    with db.session() as s:
        for name in names:
            row = s.get(db.FeatureFlag, name) or db.FeatureFlag(name=name)
            row.enabled = on
            s.add(row)
        s.commit()


@pytest.fixture
def fake(monkeypatch):
    monkeypatch.setenv("CALL_PROVIDER", "fake")
    config.get_settings.cache_clear()
    providers.FAKE.rooms.clear()
    providers.FAKE.closed.clear()
    providers.FAKE.down = False
    calls._polled.clear()
    yield providers.FAKE
    config.get_settings.cache_clear()


@pytest.fixture
def pair(fake, client, monkeypatch, admin, user, clock):
    switch("consult_voice", "consult_video")
    astro, astro_id = onboard(client, monkeypatch, admin)
    ok(client.put(f"{API}/astrologer/rates", json={"voice": RATE, "video": 2000}, headers=astro))
    recharge(client, user, 50000)
    return client, user, astro, astro_id, clock, fake


def token(client, person, session_id, expect=200, **body):
    return client.post(f"{API}/sessions/{session_id}/rtc-token", json=body, headers=person)


def call(client, user, astro, astro_id, kind="voice"):
    session_id = request(client, user, astro_id, type=kind)["id"]
    act(client, astro, session_id, "accept")
    ok(token(client, user, session_id))
    ok(token(client, astro, session_id))
    return session_id


def hook(client, fake, session_id, side, event="participant_joined", event_id=None, expect=200, **extra):
    body, auth = fake.signed({"event": event, "id": event_id or f"ev-{next(_ids)}", "room": {"name": session_id},
                              "participant": {"identity": side}, **extra})  # fmt: skip
    reply = client.post(f"{API}/calls/webhook", content=body,
                        headers={"Authorization": auth, "Content-Type": "application/webhook+json"})
    assert reply.status_code == expect, reply.text


def join(client, fake, session_id, *sides):
    for side in sides or ("user", "astrologer"):
        fake.rooms[session_id].add(side)
        hook(client, fake, session_id, side)


def beat(seconds, clock, step=5):
    """The ticker's two steps: ask the provider, then bill."""
    events = []
    while seconds > 0:
        part = min(step, seconds)
        clock.pass_(part)
        seconds -= part
        with db.session() as s:
            events += calls.sync(s)
        with db.session() as s:
            events += billing.run_due(s)
    return events


def test_a_call_is_billed_only_while_the_provider_shows_both(pair):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id)
    assert get_session(session_id).room_open
    # the app's socket and messages say nothing about a call
    presence(session_id, "user")
    presence(session_id, "astrologer")
    assert get_session(session_id).state == "accepted"
    join(client, fake, session_id, "user")
    assert get_session(session_id).state == "accepted"
    join(client, fake, session_id, "astrologer")
    assert get_session(session_id).state == "active"
    beat(90, clock)  # longer than presence_seconds: the room list keeps both alive
    assert get_session(session_id).state == "active"
    fake.rooms[session_id].discard("user")
    hook(client, fake, session_id, "user", "participant_left")
    assert get_session(session_id).state == "paused"
    beat(40, clock)
    join(client, fake, session_id, "user")
    beat(20, clock)
    act(client, user, session_id, "end")
    view = detail(client, user, session_id)
    assert (view["billed_seconds"], view["cost_paise"]) == (120, 2 * RATE)  # 90 s + 20 s; the drop is free
    assert held(session_id) == 0
    beat(1, clock)
    assert session_id in fake.closed and not get_session(session_id).room_open
    books_agree()


def test_a_side_the_provider_stops_confirming_is_not_billed(pair):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id, "video")
    join(client, fake, session_id)
    beat(30, clock)
    fake.down = True  # no answer from the provider: nobody is confirmed
    beat(60, clock)
    s = get_session(session_id)
    assert (s.state, s.active_ms) == ("paused", 30_000)
    fake.down = False
    beat(10, clock)
    assert get_session(session_id).state == "active"
    fake.rooms[session_id].clear()  # gone without a webhook
    beat(60, clock)
    assert get_session(session_id).state == "paused"
    beat(150, clock)
    s = get_session(session_id)
    assert s.state == "ended" and s.end_reason == "graceExpired"
    assert s.billed_seconds == 60 and s.cost_paise == 2000  # 30 s + under 30 s, one minute at the video rate
    beat(5, clock)
    assert session_id in fake.closed
    books_agree()


def test_balance_end_closes_the_room_and_a_failed_close_is_tried_again(pair):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id)
    join(client, fake, session_id)
    events = []
    while get_session(session_id).state == "active":
        events += beat(60, clock)
    assert get_session(session_id).end_reason == "balanceExhausted" and "ended" in types(events)
    fake.down = True
    beat(5, clock)
    assert get_session(session_id).room_open
    fake.down = False
    beat(5, clock)
    assert not get_session(session_id).room_open and session_id in fake.closed


def test_who_gets_a_token_and_when(pair, monkeypatch):
    client, user, astro, astro_id, clock, fake = pair
    session_id = request(client, user, astro_id, type="video")["id"]
    refused(token(client, user, session_id), 409, "sessionNotActive")
    act(client, astro, session_id, "accept")
    fake.down = True
    refused(token(client, user, session_id), 503, "callsUnavailable")
    fake.down = False
    monkeypatch.setenv("TURN_HOST", "turn.example")
    monkeypatch.setenv("TURN_SECRET", "s3cret")
    config.get_settings.cache_clear()
    reply = ok(token(client, astro, session_id))
    assert (reply["identity"], reply["video"], reply["recording"]) == ("astrologer", True, False)
    claims = providers.read_jwt(reply["token"], fake._secret)
    assert claims["sub"] == "astrologer" and claims["video"]["room"] == session_id
    assert claims["video"]["canPublishSources"] == ["microphone", "camera"]
    turn = reply["ice_servers"][0]
    assert turn["username"].endswith(f"{session_id}-astrologer")
    mac = hmac.new(b"s3cret", turn["username"].encode(), hashlib.sha1).digest()
    assert turn["credential"] == base64.b64encode(mac).decode()
    switch("consult_video", on=False)
    refused(token(client, user, session_id), 404, "featureOff")
    switch("consult_video")
    stranger = {"Authorization": "Bearer nothing"}
    assert token(client, stranger, session_id).status_code == 401
    act(client, user, session_id, "end")
    refused(token(client, user, session_id), 409, "sessionNotActive")
    switch("consult_chat")
    presence_chat = request(client, user, astro_id)["id"]
    refused(token(client, user, presence_chat), 409, "notACall")


def test_recording_needs_each_sides_consent(pair, admin):
    client, user, astro, astro_id, clock, fake = pair
    setting = {"key": "recording", "value": True}
    ok(client.put(f"{API}/admin/consult/settings", json=setting, headers=admin))
    session_id = request(client, user, astro_id, type="voice")["id"]
    act(client, astro, session_id, "accept")
    refused(token(client, user, session_id), 409, "recordingConsentNeeded")
    assert ok(token(client, user, session_id, recording_consent=True))["recording"]
    ok(token(client, user, session_id))  # agreed once
    refused(token(client, astro, session_id), 409, "recordingConsentNeeded")


def test_calls_are_sold_only_with_the_switch_and_a_provider(pair, monkeypatch):
    client, user, astro, astro_id, clock, fake = pair
    body = {"astrologer_id": astro_id, "platform": "web", "type": "voice"}
    switch("consult_voice", on=False)
    refused(client.post(f"{API}/sessions", json=body, headers=user), 404, "featureOff")
    switch("consult_voice")
    monkeypatch.setenv("CALL_PROVIDER", "")
    config.get_settings.cache_clear()
    refused(client.post(f"{API}/sessions", json=body, headers=user), 503, "callsUnavailable")
    body, auth = fake.signed({"id": "x", "event": "participant_joined"})
    reply = client.post(f"{API}/calls/webhook", content=body, headers={"Authorization": auth})
    refused(reply, 503, "callsUnavailable")
    with db.session() as s:
        assert calls.sync(s) == []


def test_rooms_without_a_provider_wait(pair, monkeypatch):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id)
    monkeypatch.setenv("CALL_PROVIDER", "")
    config.get_settings.cache_clear()
    with db.session() as s:
        assert calls.sync(s) == []
    assert get_session(session_id).room_open


def test_webhooks_are_checked_and_counted_once(pair):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id)
    body, auth = fake.signed({"event": "participant_joined", "id": "a"})
    for headers, content in (
        ({}, body),
        ({"Authorization": auth}, body + b" "),
        ({"Authorization": "x.y.z"}, body),
        ({"Authorization": providers.sign_jwt({"exp": 9e9, "iss": "other"}, fake._secret)}, body),
    ):
        assert client.post(f"{API}/calls/webhook", content=content, headers=headers).status_code == 401
    hook(client, fake, session_id, "user", event_id="once")
    hook(client, fake, session_id, "user", "participant_left", event_id="once")  # a repeat changes nothing
    assert get_session(session_id).user_present
    hook(client, fake, session_id, "observer")
    hook(client, fake, "no-such-room", "user")
    hook(client, fake, session_id, "user", "room_started")
    assert not get_session(session_id).astrologer_present


def test_the_departure_time_of_the_provider_is_used_when_plausible(pair):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id)
    join(client, fake, session_id)
    beat(70, clock)
    left = clock.at
    clock.pass_(10)
    stamp = int((left + timedelta(seconds=2)).replace(tzinfo=UTC).timestamp())
    fake.rooms[session_id].discard("user")
    hook(client, fake, session_id, "user", "participant_left", createdAt=str(stamp))
    assert get_session(session_id).active_ms == 72_000
    for said in ("nonsense", None, str(stamp + 10_000_000)):
        assert calls._event_time({"createdAt": said}, left, clock.at) == clock.at
    assert calls._event_time({}, None, clock.at) == clock.at


def test_the_ticker_and_the_worker_ask_the_provider(pair, monkeypatch):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id)
    fake.rooms[session_id].update(("user", "astrologer"))
    clock.pass_(5)
    ticker.once()
    assert get_session(session_id).state == "active"
    seen = get_session(session_id).user_seen_at
    ticker.once()  # asked too recently: not again
    assert get_session(session_id).user_seen_at == seen

    class Once:
        def __init__(self):
            self.done = False

        def is_set(self):
            return self.done

        def wait(self, _):
            self.done = True

    clock.pass_(6)
    worker.run_forever(Once())
    assert get_session(session_id).user_seen_at == clock.at


def test_the_calls_of_one_bad_room_do_not_stop_the_others(pair, monkeypatch, caplog):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id)
    monkeypatch.setattr(fake, "participants", lambda room: (_ for _ in ()).throw(ValueError("x")))
    beat(5, clock)
    assert "could not be checked" in caplog.text and session_id not in caplog.text


def test_livekit_requests_and_configuration(monkeypatch):
    seen = []

    class Reply(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def urlopen(request, timeout):
        seen.append((request.full_url, json.loads(request.data), request.headers["Authorization"]))
        if "Gone" in request.data.decode():
            raise urllib.error.HTTPError(request.full_url, 404, "gone", {}, None)
        if "Broken" in request.data.decode():
            raise urllib.error.HTTPError(request.full_url, 500, "broken", {}, None)
        people = [{"identity": "user", "state": "ACTIVE"}, {"identity": "astrologer", "state": "DISCONNECTED"}]
        return Reply(json.dumps({"participants": people}).encode())

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("CALL_PROVIDER", "livekit")
    config.get_settings.cache_clear()
    with pytest.raises(NotConfigured):
        providers.get_calls()
    assert not providers.calls_ready()
    for name, value in {"LIVEKIT_URL": "wss://lk.example", "LIVEKIT_API_URL": "http://livekit:7880/",
                        "LIVEKIT_API_KEY": "key", "LIVEKIT_API_SECRET": "secret-secret"}.items():  # fmt: skip
        monkeypatch.setenv(name, value)
    config.get_settings.cache_clear()
    provider = providers.get_calls()
    provider.create_room("r1")
    assert provider.participants("r1") == {"user": ""}
    provider.close_room("r1")
    provider.close_room("Gone")
    with pytest.raises(urllib.error.HTTPError):
        provider.close_room("Broken")
    url, payload, auth = seen[0]
    assert url == "http://livekit:7880/twirp/livekit.RoomService/CreateRoom" and payload["max_participants"] == 2
    assert providers.read_jwt(auth.removeprefix("Bearer "), "secret-secret")["video"] == {"roomCreate": True}
    assert providers.read_jwt(provider.token("r1", "user", False), "secret-secret")["video"]["canPublishSources"] == [
        "microphone"
    ]
    monkeypatch.setenv("CALL_PROVIDER", "fake")
    monkeypatch.setenv("APP_ENV", "production")
    config.get_settings.cache_clear()
    with pytest.raises(NotConfigured):  # the fake is for tests
        providers.get_calls()
    assert providers.ice_servers("x") == []
    with pytest.raises(NotConfigured):
        providers.get_pstn().start_masked_call("s", ("1", "2"))
    config.get_settings.cache_clear()


def test_jwt_rejects_other_algorithms_and_old_tokens():
    none = providers._b64(b'{"alg":"none"}') + "." + providers._b64(b'{"exp":9999999999}') + "."
    with pytest.raises(ValueError, match="algorithm"):
        providers.read_jwt(none, "k")
    with pytest.raises(ValueError, match="expired"):
        providers.read_jwt(providers.sign_jwt({"exp": 1}, "k"), "k")
    with pytest.raises(ValueError, match="signature"):
        providers.read_jwt(providers.sign_jwt({"exp": 9e9}, "other"), "k")


# -- review fixes ----------------------------------------------------------------------------------------------


def test_a_late_departure_of_a_replaced_connection_is_ignored(pair):
    client, user, astro, astro_id, clock, fake = pair
    session_id = call(client, user, astro, astro_id)
    for side in ("user", "astrologer"):
        hook(client, fake, session_id, side, participant={"identity": side, "sid": "PA_1"})
    hook(client, fake, session_id, "user", participant={"identity": "user", "sid": "PA_2"})  # reconnected
    hook(client, fake, session_id, "user", "participant_left", participant={"identity": "user", "sid": "PA_1"})
    assert get_session(session_id).state == "active" and get_session(session_id).user_present
    hook(client, fake, session_id, "user", "participant_left", participant={"identity": "user", "sid": "PA_2"})
    assert get_session(session_id).state == "paused"
    # the poll records the connection it saw
    fake.rooms[session_id].add("user")
    fake.sids[(session_id, "user")] = "PA_3"
    beat(5, clock)
    assert get_session(session_id).user_sid == "PA_3"


def test_rooms_are_deleted_first_and_the_provider_is_asked_without_a_lock(pair, monkeypatch, admin):
    client, user, astro, astro_id, clock, fake = pair
    over = call(client, user, astro, astro_id)
    act(client, user, over, "end")
    second = sign_in(client, monkeypatch, "second@example.com")
    recharge(client, second, 50000)
    other, other_id = onboard(client, monkeypatch, admin, address="astro2@example.com")
    ok(client.put(f"{API}/astrologer/rates", json={"voice": RATE}, headers=other))
    running = call(client, second, other, other_id)
    order = []
    real_close, real_list = fake.close_room, fake.participants
    monkeypatch.setattr(fake, "close_room", lambda room: order.append("delete") or real_close(room))
    monkeypatch.setattr(fake, "participants", lambda room: order.append("list") or real_list(room))
    beat(5, clock)
    assert order == ["delete", "list"] and running in fake.rooms

    def broken(*_):
        raise RuntimeError("secret")

    monkeypatch.setattr(billing, "presence", broken)
    fake.rooms[running].add("user")
    beat(5, clock)  # one call that cannot be recorded does not raise
    assert get_session(running).state == "accepted"


def test_a_room_made_for_a_session_that_just_ended_is_not_handed_out(pair, monkeypatch):
    client, user, astro, astro_id, clock, fake = pair
    session_id = request(client, user, astro_id, type="voice")["id"]
    act(client, astro, session_id, "accept")
    real = fake.create_room

    def ended_meanwhile(room):
        real(room)
        act(client, astro, room, "end")

    monkeypatch.setattr(fake, "create_room", ended_meanwhile)
    refused(token(client, user, session_id, expect=409), 409, "sessionNotActive")
    with db.session() as s:
        assert s.get(billing.ConsultSession, session_id).room_open
    beat(5, clock)
    assert session_id in fake.closed
