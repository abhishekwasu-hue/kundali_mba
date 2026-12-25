# Independent review (24-12-2026)

Code reviewed: `main` at `bc2035a` (Phase 1 and Phase 2 M0-M9 plus the follow-ups). The prompt was written when M6 was unfinished; everything had been merged by the time of the review, so all of it was in scope.
Five reviewers that did not write the code, each with a fresh context: (a) astrology, (b) report and PDF, (c) UI/UX, (d) code and security, (e) money. Outputs for the dummy people: `docs/review/independent/`.

**Limit on independence:** reviewer (a) reports that the answer key was in the text it received at start, so its comparison was **not blind**. Its values come from its own pyswisseph script, run before it read engine code.

## Summary

| Area | What was checked | Critical | Major | Minor |
|---|---|---|---|---|
| Astrology (a) | 4 people + 250 random charts, 819 dasha periods, 15 vargas, panchang 34 dates x 2 cities, transits, matching, muhurta, varshaphal | 0 | 4 | 3 |
| Report and PDF (b) | 5 kundli PDFs, 3 matching PDFs, all report sections, 9 questions | 0 | 9 | 9 |
| UI/UX (c) | 57 screen states in 6 width/theme/text combinations, 18 admin pages, 8 public pages | 0 | 6 | 11 |
| Code and security (d) | 263 API operations, 37 cross-account probes, git history secrets, dependencies | 0 | 4 | 11 |
| Money (e) | ledger, webhooks, sessions, refunds, payouts, invoices, routing, flags, concurrency | 0 | 7 | 8 |
| Output generator | seen while producing the dummy outputs (not already counted above) | 0 | 1 | 1 |
| **Total** | | **0** | **31** | **43** |

Reviewers reported what they checked, not item-by-item pass counts.

## Answer key comparison

Reviewer values (own computation); the engine agrees with them on every sign, nakshatra, pada and dasha lord, and within 0.02' for lagna and Moon (Sun about 0.35', documented as E2).

| Person | Lagna: key / found | Moon: key / found | Sun: key / found | Dasha 24-12-2026 | Result |
|---|---|---|---|---|---|
| Rohan | Virgo 27°18′ / 27°18.4′ | Taurus 18°55′ / 18°55.8′, Rohini 3 | Cancer 28°23′ / 28°23.7′ | Jupiter-Venus / same | match |
| Meera | Sagittarius 23°17′ / 23°17.6′ | Scorpio 5°23′ / 5°23.9′, Anuradha 1 | Capricorn 11°46′ / 11°46.3′ | Mercury-Saturn / same | match |
| Arjun | Gemini 20°36′ / 20°36.8′ | Scorpio 10°22′ / 10°22.4′, Anuradha 3 | Libra 16°20′ / 16°21.0′ | Venus-Saturn / same | match |
| Sara | Scorpio 1°39′ / 1°39.7′ | Virgo 28°38′ / 28°38.7′, Chitra 2 | Aquarius 27°36′ / 27°36.2′ | Jupiter-Saturn / same | match |

Birth-time sensitivity note (Rohan, Sara): not shown, because the rule's limit is 1° (ASTRO-6, owner decision).

## Major defects

| ID | Screen or file | Steps | Expected / actual |
|---|---|---|---|
| ASTRO-1 | `engine/chart.py:87`, `part1.py:73`, `findings/builder.py:230`, `transits.py:187` | Rohan, birth time unknown | Moon-based analysis / yogas from a noon lagna that do not exist (Hamsa, Ruchaka), two house bases |
| ASTRO-2 | `part1.py:47,78`, `narrator/composer.py` | Same | No dated dashas or a clear warning / exact dasha months shown; over the birth day the dasha changes |
| ASTRO-3 | `engine/chart.py:17-25` | Time "about ±15 min" | A note that the lagna may differ / option has no effect |
| ASTRO-4 | `engine/festivals.py:49-76,176` | Festival calendar 2027, 2024 | Ganesh Chaturthi 4-9-2027, Vasant Panchami 14-2-2024 / one day early |
| RPT-01 | `composer.py:391-425` | "When ...?" and "Which months?" questions | A period, or a plain "no period stands out" / no answer |
| RPT-02 | `composer.py:522-540` | Second and later questions | Each keeps its dates / duplicate filter removes them |
| RPT-03 | `composer.py` `area_items`, `transit_item` | Study, career, stress questions | Sentences on the subject / off-topic sentences chosen by house |
| RPT-04 | `report.html:63`, `part1.py:48`, `result.dart`; screenshot `rohan_unknown_time/screenshots/report_390_01.jpg` | Birth time unknown | Marked as time-dependent, Moon chart first / "Your lagna is Libra" stated as fact |
| RPT-05 | `composer.py` `best()`, `plan()`, `coming_years()` | Compare plan with coming years | One tone per period / "prepare" and "favourable" for the same months |
| RPT-06 | `part1.py:70`, `report.html` legend | House scores | Wording matches the legend / weak houses called well supported |
| RPT-07 | `part1.py:73-77` | Yoga section | One entry per yoga / up to five identical lines |
| RPT-08 | `routes.py:111-121`, `part1.py:105`; `panchang/london_en.md` | Today card before sunrise | Date and weekday agree / previous weekday shown (India too) |
| RPT-09 | `composer.py` `plan()` | 12-month plan | Months differ / same sentence for 5-6 months |
| UI-01 | `pages.dart:154`, `progress.dart:69,89`; `independent/ui/UI-01_*` | Open or create a kundli at 390px | A way back / no back arrow or bottom bar; Back loops |
| UI-02 | `site.py:133`; `ui/UI-02_*` | `/mr/panchang` | Thursday / Wednesday and previous tithi |
| UI-03 | `app/lib/charts/charts.dart:193` | Screen reader on a chart | "house: sign, planets" / sign and planets swapped |
| UI-04 | `place_field.dart`, `form.dart`; `ui/UI-04_*` | Type a place at 360px | List visible / hidden under the Back/Next bar |
| UI-05 | `widgets/common.dart:140`; `ui/UI-05_*` | 130% text | Labels fit / cut off and split |
| UI-06 | `result.dart:286`, `free/horoscope.dart:74`; `ui/UI-06_*` | 360px, 130% text | Buttons readable / words cut |
| SEC-01 | `routes.py` `get_pdf`, `money/routes.py` `order_pdf` | 60 parallel PDF requests from one guest | 429 / all served, rest of API stalls 15 s |
| SEC-02 | `otp.py` `redeem` | 10 wrong codes for someone's email | Owner can still sign in / locked out |
| SEC-03 | `consult/admin.py` `moderate`, `moderate_review` | Astrologer-moderator acts on own complaint | 403 / allowed |
| SEC-04 | `form.dart:146-149`, `profiles.dart`, `pages.dart` SavedPeople | Delete a saved person | Gone from the device / still listed with birth data |
| MON-01 | `money/core.py:536-547`, `consult/billing.py:284` | Provider refunds a recharge while part is held, then release | Credit taken back / credit returns |
| MON-02 | `money/gateway.py:190-208` | Gateway chargeback webhook | Alert, credit taken back / ignored |
| MON-03 | `money/reconcile.py:82-94` | "Paid" webhook never arrives | Payment captured / only an alert, or nothing |
| MON-04 | `money/gateway.py:157`, `consult/earnings.py:318` | Transfer answers `failed` | Payout failed / marked paid (blocked today by the live switch) |
| MON-05 | `staff/admin.py` `tax_csv` | Invoice at 01:30 IST on 1 April | April / March (UTC) |
| MON-06 | `consult/billing.py:242-253` | Client disconnects repeatedly | Time billed / 20 min of chat billed as 1 min |
| MON-07 | `consult/routes.py:117`, `appointments.py:529` | Block real-time sessions in the billing table | Refused / allowed |
| GEN-1 | `app/lib/screens/consult/session.dart:757` | Dispute decided with no refund | "Decided" / "being checked" for ever |

## Fixes

| Defects | Fixed in | Regression tests |
|---|---|---|
| ASTRO-4 | `41ad6f9` | `engine/tests/test_festivals.py` |
| ASTRO-1, ASTRO-3 | `0f7cb1c` (note text `346a516`) | `engine/tests/test_unknown_time.py` |
| ASTRO-2, RPT-04 | `346a516` | `backend/tests/test_unknown_time.py` |
| RPT-01, 02, 03, 05, 06, 07, 09, UI-11 | `8ad88b9` | `backend/tests/test_review_report.py` |
| RPT-08, UI-02, SEC-01, 02, 03 | `c4d3c28` | `backend/tests/test_review_fixes.py`, `test_consult.py` |
| UI-01, 03, 04, 05, 06, GEN-1, SEC-04 | `a8daf1d`, `3745019` | `app/test/review_ui_test.dart` |
| MON-01 to MON-07 | `11df65c`, `d34fbeb` | `backend/tests/test_money_review.py` |

## Second round (fresh verification reviewers)

Two new reviewers checked the fixes by running the code. ASTRO-1, ASTRO-3, RPT-02, 04, 05, 06, 07, 09, UI-01 to 06, UI-11, UI-02, RPT-08, GEN-1 and SEC-01 to 04 passed their reported steps. They also found the items below, fixed now.

| Found | Severity | Fixed in |
|---|---|---|
| Unknown time: dasha warning said "months", dates can be years off; six dated sections had no note | major | `8078ff9` (no dasha without a birth time) |
| Vasant Panchami 2023 one day early; question words missed; off-topic lines; noon lagna still returned by `/vargas`, `/kp`, preview | medium/minor | `8078ff9` |
| More than 4 kundlis created at once got "busy" (introduced by the SEC-01 fix) | major | `46cab80` |
| A stranger could lock an owner out by requesting login codes | major | `46cab80` |
| Guests could fill the PDF queue; raw "busy" page; guest could not delete a saved person; segmented buttons and form Back | minor | `46cab80` |

The second-round fixes are covered by tests but were not re-reviewed by a third agent.

Choices made while fixing (owner may change them):
- RPT-02: a dasha or period line may appear again under a later question, so each answer keeps its dates.
- SEC-02: the wrong-code limit is now per account and address; a code dies after 20 wrong tries in total.
- MON-06: a client's own disconnects give at most 5 minutes of unbilled time per session.
- Unknown birth time: no dasha, no yearly (Varshaphal) chart; monthly guidance comes from transits over the Moon sign by a rule an astrologer must confirm (OPEN_QUESTIONS B149).
- Login codes: 3 per address and IP, 20 per address per hour.
- Razorpay event names and transfer statuses used by MON-02 to MON-04 were not checked against gateway test mode.

## Minor defects (logged, not fixed in this round; UI-11 was fixed)

> **Update 2026-12-25.** Most of the minor defects below have since been fixed, with regression tests
> (`*/tests/test_review_minor*.py`, `app/test/review_minor_test.dart`). Still open, waiting for an owner,
> lawyer or CA decision: ASTRO-6 (the 1° border threshold), SEC-09 (how long the audit log is kept),
> MON-13, MON-15 (the GST split needs the buyer's state) and the astrologer side of MON-14. UI-16 is partly
> fixed. SEC-10 changes a rule: consultation consent records are now kept, without the profile, for
> `consent_retention_days` after an account is deleted.

- ASTRO-5 Abhijit bonus never appears in muhurta (`muhurta.py:26`). ASTRO-6 1° birth-time limit (owner). ASTRO-7 server date used as today (`transits.py:225`).
- RPT-10 Hindi grammar in habits. RPT-11 Tiro heading font not loaded in PDF. RPT-12 mr/hi PDF body all bold. RPT-13 page breaks. RPT-14 Shadbala line strikes values. RPT-15 matching PDF bare and overstates low scores. RPT-16 ragged house list. RPT-17 current dasha appears to start today. RPT-18 ±15 min (same cause as ASTRO-3).
- UI-07 chart labels overflow. UI-08 mixed language after switch. UI-09 orange text contrast. UI-10 same name overwrites a saved profile (reviewer: may be major). UI-11 current dasha start date. UI-12 repeated yoga text, English book names. UI-13 today hard to find. UI-14 raw keys in admin. UI-15 "Sign in" shown when signed in. UI-16 form guidance, mixed digits. UI-17 bare public error pages.
- SEC-05 NUL gives 500. SEC-06 blank name breaks the report job. SEC-07 `/profiles` skips checks. SEC-08 place name not checked. SEC-09 audit log kept after deletion. SEC-10 session consents deleted with account. SEC-11 astrologer export incomplete. SEC-12 Android backup of token. SEC-13 unpinned dependencies. SEC-14 secure defaults and headers. SEC-15 contract drift.
- MON-08 old mandate not cancelled. MON-09 recharge offered with nothing to buy. MON-10 default route cannot be restored. MON-11 rate change not shown before booking. MON-12 false mismatch alerts. MON-13 no host share for live sessions (owner). MON-14 one person changes bank and pays. MON-15 invoice lacks GST split (accountant).
- GEN-5 console 404 on the apply screen.

## Could not be tested

- Real Razorpay, Google Play, Apple, Claude, SMTP, SMS, WhatsApp, push, Google/Apple/phone sign-in: no keys; real calls not allowed.
- Real phone calls, LiveKit/TURN, a courier, bank transfers.
- A VPS with nginx and TLS; container images.
- Android device or emulator: system Back, keyboard, TalkBack, backup, payment sheet.
- Deeper dashas than 3 levels (not built). Shadbala against hand-verified charts (none exist).
- Dark PDF fully; the same person's report in all three languages; printing.
