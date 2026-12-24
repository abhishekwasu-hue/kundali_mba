# Independent review: generated outputs (generator, not a reviewer)

Made on 24-12-2026 from code at `bc2035a` by `tools/review_generate.py`, on a throw-away local stack (PostgreSQL
`rev_gen`, fake payment gateway, no API keys, `NARRATOR_MODE=rules`). Flags turned on in that stack only: `assistant`,
`consult_chat`. All people are fictional. The stack held four places (Pune, Nagpur, Nashik, London) typed in by the
script, not the GeoNames gazetteer. All text was produced by the product; only test messages, the astrologer
application, test answers, session summary and review text are dummy strings from the script.

## Produced

| Folder | Contents |
|---|---|
| `rohan/`, `meera/`, `arjun/`, `sara/`, `rohan_unknown_time/` | `report.pdf`, `report.md` (text of the PDF's HTML), `kundli.json`, `answers.md` (report question sections and assistant), `horoscope.md` + day/month JSON, `transits.md` (engine data, report sections, alerts, varshaphal), `screenshots/` |
| `matching/` | Rohan (a) + Meera (b): `.md`, `.json`, `.pdf` in mr, hi, en; screens in mr, hi |
| `muhurta/` | griha pravesh, Pune, 24-12-2026 to 21-02-2027, without and with Rohan, mr and en; form and result screens (mr) |
| `panchang/` | Pune and London, mr and en: full data, today card, screens |
| `edge_cases/` | `edge_cases.md` (API replies) and form screens for 31-02-2000 and an unknown place |
| `astrologer_flow/` | `flow.md` (every API step and reply) and screens 01-16 |

Screenshots are JPEG at 1280 and 390 wide, light theme, numbered screenfuls (viewport 1100 high unless a single shot).
Another reviewer's `ui/` folder, if present, is not part of this output.

## Not produced

- AI-written text of any kind (no model key): reports and assistant answers are rule-based (`source: rules`).
- Real gateway, payouts, SMS/email delivery, voice or video calls, the Android build.
- No "money off" or demo mode for a chat: with an empty wallet the request is refused (`409 walletBalanceLow`), so the
  flow used a Rs 500 recharge through the fake gateway (test mode).
- Dark theme; matching screens in English; muhurta screens in hi/en; astrologer desk in mr/hi.
- PDF page images (the PDFs themselves are saved).
- Admin screens of the astrologer approval (done through the API).

## Errors and things met while generating (for the reviewers to confirm and rate)

1. Dispute closed with refund 0 gets status `rejected` (`astrologer_flow/flow.md`, "admin resolve"), but the client
   screen still says it is being checked: `app/lib/screens/consult/session.dart:757` treats every status other than
   `resolved` as open. Screenshot `astrologer_flow/screenshots/14_client_dispute_resolved_390_01.jpg`.
2. London "today" card gives vara Wednesday under the date 24 December 2026 (a Thursday); the full panchang says
   Thursday (`panchang/london_en.md`). The card was asked for before London sunrise.
3. Birth time unknown: the report still prints a lagna (Libra 18.18 degrees) and lagna chart from the noon default;
   the only notice found is one line far down (`report.md` line 153). In the header:
   (`rohan_unknown_time/report.md`, line 5).
4. The API accepts an empty or made-up place name when the coordinates are valid (202); the form does not allow it.
   Impossible date and out-of-range latitude are rejected (422), with raw validation detail rather than a message code.
5. `GET /api/v1/astrologer/status` answers 404 in the browser for a user who has not applied yet (console error on the
   apply screen).
6. Rohan (lagna Virgo 27.31) and Sara (lagna Scorpio 1.66) have `near_border: false`.

No server errors (5xx), tracebacks or browser page errors were seen. Every report question was classified, so no
topic had to be chosen by the generator. The first run of the muhurta screen step failed on a wrong selector in the
script (fixed, re-run).
