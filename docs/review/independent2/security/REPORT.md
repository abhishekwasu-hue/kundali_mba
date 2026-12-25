# Independent review 2 - (d) security

Reviewed `main` at 97dd69e, 2026-12-25. Local backend only (uvicorn, own PostgreSQL database, fake payment gateway and
call provider, rules narrator, no API keys). Dummy people only. Nothing was fixed. No critical defect found.

## Checked

- Routes: 300 operations in the OpenAPI schema (modules on except kp, numerology, tarot).
  - Anonymous: every operation called; only public routes answer 2xx.
  - Admin: 106 `/admin` operations as user, guest, astrologer, support, finance and moderator; each staff role reaches
    only routes of its permissions. With the second step on, 103 of 106 refuse an admin token without it; the other
    three are `/admin/me`, TOTP enrol and TOTP verify (expected).
  - Cross-account: 94 id-bearing routes as another user, guest and astrologer, then 72 targeted calls with valid bodies
    (Vastu, kundli, profiles, matching, muhurta, orders, invoices, wallet, tickets, sessions, astrologer workspace) as
    another account and anonymous. No foreign data read or changed (`evidence/cross2_out.txt`, `cross3_out.txt`).
  - Astrologer chart view ends when the client withdraws consent.
- Input fuzzing: 4018 requests with wrong types, huge values and odd ids; no 500 or traceback (many were stopped by
  validation, ownership or rate limits, so handler depth is limited).
- Sign-in, OTP, tokens, TOTP, Google/Apple verification, rate limiter, webhooks, PDF renderer, XLSX export, public
  site: code read; no defect found beyond those below.
- Export (zip with JSON, PDF, plan image; 404 for another account) and account deletion: wallet balance blocks
  deletion; after refund and purge, every table was decrypted and searched: the deleted person's name, email, birth
  date and coordinates are gone; only the random id in `audit_log` remains (documented) (`evidence/delete_out.txt`).
- Secrets: pattern scan of tree and all history (411 commits) for keys, tokens, private keys and secret-like file
  names: none (only `.env.example`). No server domain names in tree or history.
- Dependencies: `pip-audit` (PyPI and OSV) on `backend/constraints.txt`: no known vulnerabilities.
- deploy/ scripts and configs read; `deploy/nginx/locations.inc` also run in a local nginx 1.24.
- Android manifest: one exported activity (launcher), backup and device transfer excluded, no cleartext permission in
  release, permissions match calls. No defect.

## Defects

"Reproduced" = seen running; "code" = pointed to by file and line.

| ID | Severity | Where | Steps | Expected vs actual | Evidence |
|---|---|---|---|---|---|
| SECURITY2-1 | major | `deploy/nginx/proxy.conf.template:25`, `shared.conf.template:17` (`client_max_body_size 64k`; `locations.inc` has no override) | Upload a 300 KB PNG floor plan through the production nginx locations | Vastu plan upload is allowed up to 5 MB (app says so, `vastuBadFile`; `app/lib/screens/vastu/plan_tab.dart:16`). Direct to the API: 201. Through nginx: 413 HTML page. Any plan image over 64 KB fails in both deploy modes; `vastu` is on by default. Reproduced | `evidence/upload_out.txt` |
| SECURITY2-2 | major | `backend/narrator/llm.py:152-160` (`payload`), `:98` (`redact`), `backend/app/service.py:63-69` | Build the LLM payload for a kundli whose question and work fields hold full name, birth date/time/place, email, phone | Promise: "Holds no full name, contact detail, birth place or birth time"; only first name. Actual: full name, birth date, time and place go unchanged; `goals` and `other_activities` are not redacted at all (email and phone go through); "(022) 2345.6789" survives; for a name written surname-first the surname is sent as `first_name`. Only with `NARRATOR_MODE=llm` (`setup_vps.sh:55-58` sets it when a key is first given). Reproduced (payload only; nothing sent) | `evidence/llm_payload.json` |
| SECURITY2-3 | major | `backend/i18n/strings.yaml:219` (`privacyBody`) against `llm.py:152-170` | Read the notice; compare the payload | Notice: the AI service receives "only your first name and the calculated data". Actual: also job title, responsibilities, routine, goals and the typed questions (`docs/PRIVACY.md` itself says so). The report narrator asks no separate AI consent. Applies in llm mode. Reproduced | `evidence/llm_payload.json` |
| SECURITY2-4 | major | `backend/app/money/events.py:22` (`raw_enc`), `backend/app/privacy.py:248-345` (no purge of `webhook_events`, `idempotency_keys`), `backend/app/otp.py:32` | Receive a payment webhook holding the payer's email and phone; run the purge dated 4000 days later | Data retention has a period and deletion removes personal data ("deletes everything"). Raw gateway notifications (Razorpay's carry payer email and contact) are kept for ever, also after account deletion, and are not in the export; idempotency rows (stored replies) are removed only with the account; expired one-time-code rows of addresses that never verify are never removed (`docs/PRIVACY.md`: kept 10 minutes). Encrypted or hashed at rest; the webhook part needs payments on. Reproduced | `evidence/retention_out.txt` |
| SECURITY2-5 | minor | `deploy/nginx/proxy.conf.template`, `shared.conf.template` (default `error_log`) | Exceed the `api` rate limit on a URL with `?key=...` | Comment says logs have no query string (download keys). The access log has none, but the error log writes the whole request line, including PDF download keys (valid 10 min), and `/places/search?q=` (typed birth place) or panchang coordinates. Reproduced | `evidence/key_log.txt` |
| SECURITY2-6 | minor | `backend/app/free.py:465` (`muhurta`), `_keep` at `:328` | New account with no storage consent: `POST /api/v1/muhurta` | Saved data needs the storage consent (profiles and matching answer 422 `needConsent`). The muhurta search (place, coordinates) is answered 200 and stored. Reproduced | script output: profile 422, matching 422, muhurta 200 |
| SECURITY2-7 | minor | `deploy/setup_shared.sh:175-183` | Read the script | `EDGE_KEY` (a secret) is written into the Caddy site file with mode 644 in a directory shared with the other apps on the server; any local account can read it. Code | - |
| SECURITY2-8 | minor | `content/legal/*.yaml` (privacy), `privacyBody`, `docs/PRIVACY.md` | Read | None of the three mentions Vastu data (addresses, coordinates, floor plans, images); the legal privacy page names no AI or other processor. `docs/PRIVACY.md` "Deleting" says deletion is immediate, while accounts have a 7-day wait. Code/docs | - |
| SECURITY2-9 | minor | `backend/app/staff/admin.py:355, 674` (also `:370, :382, :396`) | Read | Contract (`docs/modules/README.md`): lists `?cursor=&limit=` max 100. Money lists and audit allow 500. Code | - |

## Status

| ID | Status |
|---|---|
| SECURITY2-1 | fixed in 0c4de73: only the plan-image route allows 6 MB (tested in a real nginx 1.24) |
| SECURITY2-2 | fixed in 0c4de73: no name sent; names, birth data, town, phone, email, links cut from free text. Best effort: another person's name without an introduction, or a short own name typed in the other script, can pass |
| SECURITY2-3 | fixed in 0c4de73: notice, legal page and `docs/PRIVACY.md` say what is sent. No separate consent added (OPEN_QUESTIONS B161) |
| SECURITY2-4 | fixed in 0c4de73: payer details not stored; event bodies blanked, stored replies and expired codes purged (B159, B160). Bodies stored earlier keep their details until the period passes |
| SECURITY2-5 | fixed in 0c4de73: nginx error logs keep `crit` and above only |
| SECURITY2-6 | not reproduced: the route already saves only with storage consent (it answers 200 with `id: null`); regression test added in 0c4de73 |
| SECURITY2-7 | fixed in 0c4de73: site file mode 600, owned by the user Caddy runs as (script read and syntax-checked, not run) |
| SECURITY2-8 | fixed in 0c4de73: Vastu data, AI and other processors, deletion wait (texts still drafts for a lawyer) |
| SECURITY2-9 | fixed in 0c4de73: at most 100 rows, `cursor` and `next_cursor`; the admin page has "Show more" |

Noted, not counted: `get_pstn`/`start_masked_call` (`backend/app/consult/providers.py:183-193`) are used only by a test.

## Not tested

- Real gateways, Play, SMS, SMTP, Google/Apple, LiveKit, Claude API; any server; Docker images and compose stack;
  Caddy; TLS; backup and restore scripts (read only).
- Android APK build and runtime behaviour, iOS, Flutter web client behaviour (XSS in the built app, token storage).
- Dart/Gradle dependency audit and base image audit (no scanner here).
- Concurrency and race attacks on money routes; WebSocket abuse (read only); load and rate limits behind real proxies.
- The `/dev/shm` database and tokens used for probing were removed; `evidence/*.py` are the probe scripts (they need
  `lib.py` and a local server).

## Re-review

Verification of 2026-12-25 on `claude/review2-fixes` at 820c394, by a reviewer who wrote none of the fixes. Local
only: uvicorn and nginx 1.24 on loopback, PostgreSQL 16 and SQLite, fake gateway, dummy people. Nothing was fixed.
Backend and engine suite with PostgreSQL: all passed (1 skipped). No new critical or major defect.

| ID | Verdict | What was re-run |
|---|---|---|
| SECURITY2-1 | verified | nginx with `proxy.conf.template` (TLS removed) and `locations.inc`: 300 KB and 4.9 MB images 201; 6.5 MB 413; 200 KB to other routes and to near-miss paths 413; anonymous upload 413 |
| SECURITY2-2 | verified (residual gaps, below) | `evidence/llm.py`: no name, birth date, time, place, email or phone in the payload |
| SECURITY2-3 | verified | notice and legal page (mr/hi/en) list what is sent; no unfilled placeholder |
| SECURITY2-4 | verified | `evidence/ret.py` at +4000 days: no expired code, stored reply or event body left; payer email and phone never stored; invoices, credit notes, ledger, payments, refunds, wallets, audit log, orders, quotes unchanged; a repeat of a blanked event is still recognised |
| SECURITY2-5 | verified | rate-limit flood with `?key=`: key in neither log, error log empty |
| SECURITY2-6 | confirmed not a defect | muhurta without consent: 200 with `id: null`, no row written |
| SECURITY2-7 | verified | site-file part of the script run with stubs: mode 600 (no real Docker or Caddy) |
| SECURITY2-8 | verified | texts read and served |
| SECURITY2-9 | verified | 230 refunds and 250 audit rows with tied times: 3 pages, no gap or repeat; limit 101 and 500 refused; admin money and audit pages in Chromium, "Show more" works |

Migration 0018: up, down to 0017, up again (and down to base) on PostgreSQL and SQLite. At head only blanking
`raw_enc` and setting `processed_at` are allowed; at 0017 blanking is refused again; delete, rewrite and un-blank
are always refused; the other append-only triggers are all present.

New or left over, all minor (the text cleaning applies only with `NARRATOR_MODE=llm`):

| ID | Severity | Where | Seen |
|---|---|---|---|
| SECURITY2-R1 | minor, new | `narrator/redact.py`, "my name is" rule | two words after "my name" are cut whatever they are: "My name is not on the promotion list" loses "not on"; "मेरा नाम बदलना चाहिए क्या?" and "माझे नाव बदलू का?" lose what is asked |
| SECURITY2-R2 | minor, new | same, number, date, place rules | amounts of 7 digits or more without commas ("salary 1500000") become "[number removed]"; any full future date ("1 January 2027"), routine times ("6 वाजता", "9:00 to 18:00") and "born in August/India" are cut; "2027 2028" reads as a number |
| SECURITY2-R3 | minor, residual of SECURITY2-2 | same | still sent: own name with a case ending in the other script (name stored "Rohan", text "रोहनला", "रोहनचे"), which is ordinary Marathi; birth town in an oblique form ("पुण्यात" for पुणे); "RohanDeshpande", "rohan dot d at gmail dot com" (partly), "born at 1030", "साडेदहा वाजता" |
| SECURITY2-R4 | minor, residual of SECURITY2-4 | `money/events.py` `PERSONAL_KEYS` | a `name` inside a gateway `notes` object is stored (the app itself sends no names in notes) |

Also noted: with `error_log ... crit` nginx no longer records upstream connection failures either; an image between
5 and 6 MB gets 502 from nginx instead of the API's 413 (the app checks the size first).

Not tested: real Docker, Caddy, TLS, the Claude API (payload only).
