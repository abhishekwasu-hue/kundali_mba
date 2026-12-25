# E. Astrologer consultations

Milestone: M4 (chat), M5 (calls, appointments), M8 (live). Flags: flags `consult_chat, consult_voice, consult_video, appointments, live_sessions` (all off until payments are live).

## API

- `POST /astrologer/application ; /test ; /agreement ; GET status`
- `GET /astrologers?language=&skill=&max_rate=&min_rating=&online=&sort= ; GET /astrologers/{id} ; PUT|DELETE /favourites/{id}`
- `GET /me/wallet ; POST /me/wallet/recharges {quote_id}` (module C; the amount is in the quote)
- `POST /sessions {astrologer_id, type, profile_id?, share_consent, preview_consent?} ; POST /sessions/{id}/accept|decline|end`
- `GET /sessions/{id}/preview ; DELETE /sessions/{id}/preview-consent`
- `WS /realtime/sessions/{id}  (message, typing, delivered, read, tick {billed_seconds, cost_paise}, low_balance, ended)`
- `GET /sessions, /sessions/{id}/messages ; POST /sessions/{id}/summary|review|report|dispute ; POST /blocks`
- `GET /astrologer/earnings, /astrologer/statements ; POST /astrologer/availability`
- `GET /appointments/slots ; POST /appointments (hold), /reschedule, /cancel`
- `POST /sessions/{id}/rtc-token  (LiveKit)`

## Tables

astrologers, astrologer_applications, astrologer_rates, availability_slots, favourites, sessions, session_events, messages, transcripts, wallets, wallet_ledger, earnings, payouts, reviews, reports_flags, blocks, disputes

## Screens

discovery, astrologer profile, wallet, request/waiting, session (timer, cost, balance), history, review, dispute; astrologer mode: onboarding, availability, incoming, workspace (chart, findings, notes), earnings

## Notes

Session states and money (all transitions idempotent on `session_id` + state; one active session per user and per
astrologer):

| from -> to | when | ledger |
|---|---|---|
| requested -> accepted -> active | astrologer accepts within the timeout; rate is snapshotted | hold = rate x minimum minutes |
| requested -> expired or declined | timeout or refusal | none |
| active -> active | top-up, or time passes the hold | hold extended from the balance |
| active -> paused -> active | disconnect; no billing while paused; grace window from settings | none |
| active or paused -> ended | either side, zero balance, grace expired, or crash recovery (ends at last heartbeat) | settle billed time, release the rest |
| ended -> disputed -> resolved | within the dispute window | refund and earnings reversal entries |

Billing unit (started minute or second) is a setting, stored on the session.

Also: `PUT /astrologer/rates` (within admin limits), `PUT /astrologer/status`, `PUT /astrologer/profile`,
`POST /astrologer/payout-account` (gateway KYC) or `PUT /astrologer/bank` (bank transfer), `POST /reviews/{id}/reply`, `PUT /sessions/{id}/notes` (private).
Going online and payouts need status `approved` and completed KYC. Sharing a profile is a `session_consents` row per
session.

Extra tables: appointments (unique astrologer + slot), session_consents, session_summaries, astrologer_notes,
astrologer_strikes.

## Preview before accept

- A second, unticked consent per request (`preview_consent` = version of the notice the app showed, now `2`; another
  value is `422 previewNoticeOutdated`). Stored in `session_preview_consents` (version, time, withdrawal time;
  migration 0008). Exported with the person's data. Deleting the account ends it (like the chart consent of a session): the
  row stays without the profile for `consent_retention_days`, then the worker removes it, as for account consents.
- `GET /sessions/{id}/preview` is for the requested astrologer only, while the request is `requested` and not timed
  out: `{shared, questions[], summary}`. `summary` needs a shared profile with its chart consent standing and holds
  only `lagna_sign` (null without a birth time), `moon_sign, nakshatra, pada, dasha, near_border, time_unknown`.
  Never name, phone or birth date, time or place. Without consent: `shared` false and nothing else.
- Access ends on accept (the workspace takes over), decline, cancel, expiry, block or suspension (the last two also
  withdraw the consent) and on `DELETE /sessions/{id}/preview-consent`. Sessions carry `preview_shared`.
- Each question is `{category, text}`. Names and places of every profile of the client, contact details, handles, dates
  (also with month names), times and years are masked; a question that still looks as if it carries birth details has
  `text: null` and only the category is shown. Masking is best effort and the notice says so. Each read is audited.
- Booked appointments have no request to accept (the astrologer starts them), so there is no preview for them.

## As built (M4, chat)

Code: `backend/app/consult/`, `backend/realtime/`; settings `config/consult.yaml`; routes `openapi/E.json`; load test
`tools/load_consult.py`.

- States also: a user ending a `requested` session makes it `expired` (`end_reason` `cancelled`).
  `accepted` holds the money; billing starts when both sides are connected, and an `accepted` session nobody joins
  within the grace window ends at zero cost. Time is billed only while both sides are connected.
- The rate and the billing unit are fixed at the request. The hold grows in steps while the balance allows.
- A consultation may be paid by every credit lot. Held money sits in `session_hold`; settlement splits it between
  `astro_payable` and `revenue`. Commission is taken on the full cost, gift credit included.
- WebSocket: the first frame authenticates and names `last_seq`; messages are sent only while `active`.
  `POST /sessions/{id}/messages` is the fallback. One API process needs nothing more; more need `REDIS_URL` and the
  `redis` package (presence counts sockets per process).
- Payouts: created after the dispute window, sent by `release` (or automatically, `payout.auto_release`), reversed by
  `reverse`. Only the gateway's test mode has been targeted; the Route request shapes are not checked against live
  documentation.
- Onboarding, profile, earnings, history, end, dispute and report routes ignore the `consult_chat` flag.
- Not built: images in chat, photo upload (a `https` link is stored), free first consultation and offer badges.

## Payouts by bank transfer (no Razorpay Route)

Off unless `BANK_PAYOUTS_ENABLED=true`; `RAZORPAY_PAYOUTS_LIVE` plays no part. Migration 0015. The company is the
seller and the astrologer its service provider (B153).

- `PUT /astrologer/bank`: an account with IFSC, or a UPI id (not both), and PAN (optional; empty keeps the one on
  record). Plain ASCII, no Aadhaar, stored encrypted. New or changed details set `kyc_status` to `pending`: the
  astrologer goes offline, takes no new consultation and nothing is exported until verified.
- Finance (`money.payout`, audited): `GET /admin/bank-accounts[/{id}]`, `POST /admin/bank-accounts/{id}/verify` with
  the `version` that was looked at (`bankChanged` otherwise). Only the astrologer can change the details, and nobody
  verifies, exports or books their own.
- A payout run gives such astrologers payouts with `method=bank`. `POST /admin/payouts/bank-export` moves the
  verified ones to `processing` (no longer cancellable) and returns an XLSX with text cells, so that account numbers
  survive Excel and LibreOffice and no text runs as a formula. Each payout keeps the account it was exported for
  (encrypted); the same `Idempotency-Key`, or `POST /admin/payouts/bank-export/again` (all transfers under way, for
  a lost file), lists that account. No empty file is made. A payout that a refund or dispute touched stays pending
  (`changed`: cancel it and run payouts again); one that is all tax is booked as tax, not listed.
- `POST /admin/payouts/{id}/paid {reference}` books the UTR (compared without spaces, punctuation or case; never used
  twice), `astro_payable -> bank + tax_withheld`; also for one marked refused by mistake (an unsent payout made since
  for the same earnings is cancelled, a sent one raises `payoutPaidTwice`). `/correct {reference, reason}` gives a
  paid one the right UTR, or with no reference takes it back to `processing` (wrong row). `/failed {reason}`: refused
  by the bank, earnings owed again. `/reverse {return_reference}`: a paid transfer that came back. `release`,
  automatic release, reversal and gateway webhooks never touch the gateway for a bank payout. Refused actions are not
  audited as done. `GET /admin/payouts?status=&offset=` (100 a page).
- TDS: `payout.tds_bps`, `tds_threshold_paise`, `tds_no_pan_bps` (all 0; B154). The statement lists payouts with TDS
  and UTR. Account deletion clears bank details and sets `kyc_status` to `none`; money owed again to a deleted
  account (a returned transfer) can only be held (`payoutOwedToDeletedAccount`). PAN: B155.

## As built (M5, calls and appointments)

Code: `consult/calls.py`, `consult/providers.py`, `consult/appointments.py`; migration 0006; `docs/REALTIME.md`.

- Endpoints: `POST /sessions {type: chat|voice|video}`, `POST /sessions/{id}/rtc-token {recording_consent?}`,
  `POST /calls/webhook` (LiveKit, signed), `PUT /astrologer/rates {chat?, voice?, video?}`,
  `GET /appointments/slots?astrologer_id&type`, `POST /appointments` (Idempotency-Key),
  `GET /appointments?as=user|astrologer`, `GET /appointments/{id}`,
  `POST /appointments/{id}/reschedule|cancel|join|start|dispute {reason}`,
  `POST /sessions/{id}/extend {minutes: 5-60}` (client), `POST /sessions/{id}/extend/accept|decline`
  (astrologer).
- Calls use the chat state machine and money unchanged. Presence comes only from the provider (webhooks, and the
  room's participant list every `call_poll_seconds`); the app's socket and messages do not count. Finished sessions
  have their room deleted. Rooms are created only by the API.
- A booking reserves money in `session_hold` under the appointment id (`hold` = rate x `min_minutes`, `prepay` =
  rate x slot). Two partial unique indexes (astrologer, start) and (user, start) stop double booking.
- The astrologer starts an appointment only after the client pressed "I am here"; the reserved money moves into the
  session's hold in one transaction.
- Rules are the `appointments` setting; fees default to 0. Late fee, no-show fee, free-cancel hours and no-show
  minutes are copied to the appointment at booking.
- No-show: the client pays only if the astrologer was there and the client not. A start that failed is noted: a
  provider outage or a busy astrologer never costs the client; a client busy in another session at the no-show time
  did not come. An astrologer who cancels after the start time is a no-show.
- A started session with nothing billed is settled by who is there when it ends (at the latest the no-show time, to
  which it is kept open), not by one sighting. A client who waited 2 minutes without the astrologer was there.
  A client who ends it pays the late fee if due, or the no-show fee if the start time passed with the astrologer
  there and the client never.
- No fee when the client was there and the astrologer not, or a provider outage was recorded, block paths included.
  Otherwise a block at or after the start costs at least the late fee. Suspension and the platform refund in full.
- A fee can be disputed (same window and admin endpoints as sessions); an open dispute holds that earning back.
- A prepaid appointment stops at the slot end and the reserved amount. To go further the client asks (`extend`) and
  the astrologer accepts (`extend/accept|decline`); it is refused or shortened at either side's next booking, and the
  appointment's end moves with it.
- Not built: masked PSTN (stub that refuses), call recording (only the consent step exists), images in calls.

After the independent review:
- Every frame and message is a sign of life; send `ping` at least every 15 s. `end`, disconnect and the clock bill to
  one instant: now, the last heartbeat if the server was away, or a silent side's last sign. A session
  survives `max_silent_pauses` silences; the next ends it (`graceExpired`).
- A finished session's socket closes (1000), a revoked token's (4401); too many sockets are refused (4429).
- `POST /admin/astrologers/{id}/settlement {action: pay|hold, reason}` (finance) settles a leaving astrologer.
- A real gateway sends no payout until `RAZORPAY_PAYOUTS_LIVE=true`, after test-mode verification of transfers, the
  transfer lookup by `notes.payout`, idempotency headers and reversal.
- A block or suspension withdraws chart consent. Photo links only from `PHOTO_HOSTS`.
- Second re-check: a close after a silence counts as that silence (`presence_seconds` 25). When one side ends and the
  other was quiet over `end_silence_seconds`, billing stops at its last sign. Final settlement `pay` waits for the
  dispute window (`disputeWindowOpen`). A processing payout is not retried for `payout_retry_seconds`. Open flag text
  is cleared at twice `retention_days`.
