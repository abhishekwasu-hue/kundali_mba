# E. Astrologer consultations

Milestone: M4 (chat), M5 (calls, appointments), M8 (live). Flags: flags `consult_chat, consult_voice, consult_video, appointments, live_sessions` (all off until payments are live).

## API

- `POST /astrologer/application ; /test ; /agreement ; GET status`
- `GET /astrologers?language=&skill=&max_rate=&min_rating=&online=&sort= ; GET /astrologers/{id} ; PUT|DELETE /favourites/{id}`
- `GET /wallet ; POST /wallet/recharges {pack_id}`
- `POST /sessions {astrologer_id, type, profile_id?, share_consent} ; POST /sessions/{id}/accept|decline|end`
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
`POST /astrologer/payout-account` (gateway KYC), `POST /reviews/{id}/reply`, `PUT /sessions/{id}/notes` (private).
Going online and payouts need status `approved` and completed KYC. Sharing a profile is a `session_consents` row per
session.

Extra tables: appointments (unique astrologer + slot), session_consents, session_summaries, astrologer_notes,
astrologer_strikes.
