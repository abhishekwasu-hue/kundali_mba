# Realtime: chat, voice and video

## Parts

- Chat and session events: FastAPI WebSocket (`backend/realtime/`), Redis only with several API processes.
- Voice and video: LiveKit (SFU) and coturn (TURN), compose profile `calls`. The API signs a token per session and
  side, opens and deletes rooms, and takes LiveKit's signed webhooks at `/api/v1/calls/webhook`.
- Masked PSTN (Exotel or another): interface only (`providers.PstnProvider`); no provider is chosen.
- Recording is off and no recorder is built. The `recording` setting only adds the on-screen consent step.

## Billing and presence

A side counts as on the call only when LiveKit says so. Webhooks give the changes; every `call_poll_seconds` (5) the
API also lists the room, which is the sign of life the chat rules already use (`presence_seconds` 25). If LiveKit
cannot be asked, billing stops. Time is billed only while both sides are confirmed, so the error is at most one poll
interval at a change that arrives by neither webhook nor list.

Limits of this: when a phone loses its network without saying goodbye, LiveKit keeps the participant until its own
timeout (some seconds to about half a minute), and that time counts as on the call. Measure it on the VPS. Finished
rooms are deleted first and the open ones are asked from 8 threads, in a loop of their own and with no database lock
held, so a slow LiveKit delays call checks and not the billing clock. The worker asks only when the API's ticker is
off (`CONSULT_TICK_SECONDS=0`). A departure naming an older connection id of a side that has reconnected is ignored.

## Hardening

- `livekit` and `coturn` exit at start when their keys (`LIVEKIT_API_*`, `TURN_SECRET`, `TURN_PEER_IP`) are empty.
- nginx proxies only `/livekit/rtc...`; the admin API (`/twirp`) is not reachable from outside.
- coturn relays only to `TURN_PEER_IP` (this server's public address, where LiveKit listens), over UDP only.
- TURN credentials live 10-20 minutes with one user name per session side. coturn checks them when a connection to
  the relay is made, so a later reconnect needs a new `rtc-token` (leave and join). Not verified on a server.

## Setup on the VPS

1. Set the `CALL_PROVIDER`, `LIVEKIT_*` and `TURN_*` values of `.env.example` (`TURN_PEER_IP` included).
2. Open 3478/tcp and udp, 7881/tcp, 7882/udp, 49160-49400/udp (ufw, and the host's cloud firewall).
3. `docker compose --profile calls up -d`, then switch on `consult_voice` / `consult_video` in the admin panel.

TURN over TLS (port 443 or 5349) is not configured; a network that blocks everything but 443 cannot make calls.
The image tags and the configuration keys were written from knowledge and have not been run here.

## Bandwidth and CPU per call: ESTIMATES, not measured

Two people, one room, the SFU forwards each stream once. Server traffic counts both directions (in plus out).

| Call | Media bitrate each way (assumed) | Server traffic (estimate) | Per 30 minutes (estimate) | SFU CPU (estimate) |
|---|---|---|---|---|
| Voice (Opus) | 30-50 kbit/s | 0.12-0.2 Mbit/s | 30-45 MB | under 1% of a vCPU |
| Video (up to 720p, adaptive) | 0.5-1.7 Mbit/s | 2-7 Mbit/s | 0.5-1.5 GB | 2-5% of a vCPU |

A call relayed by coturn adds the same traffic again through coturn. The first limit is likely to be the monthly
traffic allowance, then network speed, then CPU. On these estimates 50 video calls at once need 100-350 Mbit/s.

## Measurement to do on the VPS (before switching video on)

1. Make 1, 5 and 10 simultaneous calls of each kind (`lk load-test`, then two real phones on mobile data).
2. Record `docker stats` for `livekit`, `coturn` and `api`, and `vnstat -l` on the public interface, for 10 minutes.
3. Write CPU and Mbit/s per call into the table above, replacing the estimates, with the VPS size.
4. Upgrade point: move media to its own server (or a managed LiveKit through the same adapter: change `LIVEKIT_*`)
   when peak CPU passes 60% or peak traffic 50% of the line, or chat ticks lag.
