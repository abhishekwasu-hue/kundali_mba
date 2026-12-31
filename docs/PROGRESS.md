# Progress log

| Step | Built | Tested | Pending |
|---|---|---|---|
| 1. Docs | rules, style guides, glossary, architecture, design, privacy | glossary tables generated from one source | - |
| 2. Engine | time zones, positions, houses, 16 vargas, dashas, Shadbala, Ashtakavarga, yogas, Jaimini, transits, panchang, CLI | 161 tests, 97 % coverage, 64 golden charts + 200 Swiss reference moments | hand-verified charts from the owner (`tests/golden/manual/`) |
| Change order 1 | Swiss Ephemeris removed from production; Skyfield + DE440s adapter and own Vedic layer; `requirements-dev.txt`; `LICENSES.md`; CI check extended | planets/ascendant within 0.001 degree, Lahiri within 0.00004 degree of the oracle | - |
| 3. Findings and narrator | sourced findings, house scores, template narrator, Claude narrator, validator | unit tests on fixed charts; Claude path with a fake client | a real Claude run (needs an API key, B1) |
| 4. Backend | API of section 11, PostgreSQL tables + Alembic, email OTP and guest mode, encryption at rest, rate limits, job queue, GeoNames gazetteer, single-source UI strings, PDF renderer (light/dark, three languages) | API tests; migrations, gazetteer load and search on PostgreSQL 16; PDFs inspected | sample PDFs, deployment |
| 5. Flutter app | home, four-step form, progress, result with charts, kundlis, panchang, settings, privacy; mr/hi/en, dark/light, larger text, reduced motion | `flutter analyze`, 9 tests, web build, 36 screenshots against the real API | Android bundle; pinch-zoom and screen reader need a real phone |
| 6. PDF | A4 light/dark, three languages | 9 sample PDFs in `docs/samples/`, template text, validator passes | - |
| 7. Deployment | Dockerfiles, `docker-compose.yml` (api, db, web, nginx), VPS setup and backup scripts, CI, release guide | API image run in production mode against PostgreSQL (kundli + PDF); signed-with-debug-key release AAB built; nginx configs checked | run on a real VPS with a domain; upload key; iOS needs a Mac |
| 8. Self-review | read sample text against KUNDLI_RULES; fixed zero-length and split date ranges, a repeated yoga sentence, Hindi grammar in month themes | tests added for the first two; validator passes on 9 samples; added the admin screen, account profiles, premium badge, a translated not-found page | native-speaker reading of Marathi and Hindi |
| 9. End-to-end | `tools/e2e.py` fills the real web form, generates and downloads the PDF | mr, hi, en all pass | the same on a real phone |
| Change order 2 | full report content stored per kundli; range edges fixed (births of early January 1850 and late December 2149 were refused); app identity in `app/identity.json`; `llm_smoke`; review pack in `docs/review/`; `SHADBALA_NOTES.md`; SMTP docs, verified TLS; VPS dry run | PDF text identical across two downloads; golden charts for 1850, 1900, 1912, 2149; clean-container setup, backup and restore (`RELEASE.md` section 5) | hand-verified charts; a real Claude run; a real VPS |
| Change order 3 | today's nine planets (sign, degree, nakshatra, motion, houses, bindus, natal points touched); 18-month timeline of ingresses, stations and exact hits; focus-planet ranking with weights in `weights.yaml` and a score breakdown; earlier comparable period; new section in PDF, app and narrator; choice of report date | oracle comparison for positions, ingresses and stations (within 1 day); two golden top-three lists; validator checks dates, degrees, signs and length; 9 samples and review pack regenerated | native-speaker reading of the new text; astrologer review of the ranking; a real Claude run |

## Change order 4: full reports without an API key (2026-12-23)

- `NARRATOR_MODE=rules|llm`, default `rules`. `llm` without a key, or a failed call, uses the rules text and logs it.
  Claude, when used, gets that text as a draft to reword.
- Interpretation library `content/interpretations/{mr,hi,en}/`: 690 entries per language (6243 sentences each), at least 3 sentences per
  strength band, each with a `basis`. Checked by `tools/lint_content.py`. Not yet reviewed by a native reader or an
  astrologer.
- Composer `backend/narrator/composer.py` replaces the old templates: seeded by the chart, no sentence twice,
  combination sentences, one paragraph per month in the 12-month plan.
- Questions are classified by keywords (`content/questions/keywords.yaml`); unclear ones offer two topics in the app.
- Samples: `docs/review/` (Markdown and PDF). Screenshots: `docs/screenshots/question-choices-mr-{390,1280}.png`.


## Reply to the change order 4 report (2026-12-23)

- Citations: chapter numbers removed from all 2,070 `basis` fields, `verified: false` added, lint rule added; a test
  checks that no report shows a citation.
- Naturalness pass (AI editors, not a native reader): Marathi 3,448 and Hindi 3,908 of 6,243 sentences rewritten.
- Review pack: `docs/review/library_mr.md`, `library_hi.md`, `HOW_TO_REVIEW.md`; CI checks they are current.
- Repository cleanup in its own commit (`app.py`, `requirements.txt`, `fonts/`), new README; repository renamed to
  `kundali_mba`.

## Phase 2

| Module | Contract | Built | Tested | Reviewed | Screenshots | Flag |
|---|---|---|---|---|---|---|
| M0 contracts, data model, billing router, compliance map | yes | n/a | n/a | yes (15 findings, fixed in the contracts) | n/a | n/a |
| A accounts and profiles (M1) | yes | yes, except Google/Apple buttons | 379 pytest, 25 Flutter | security: 11 findings, 10 fixed, DPDP grievance/breach routes moved to M6 | `screenshots/accounts/` | `signin_*` off |
| H notifications (M1: inbox, settings, devices) | yes | yes | with A | with A | with A | `push` off |
| B free astrology (M2) | yes | yes; numerology and tarot not built, KP positions only | 478 pytest, 31 Flutter | astrology 14, security 8 findings fixed; language review 90 fixes | `screenshots/free/` | on, except `kp`, `numerology`, `tarot` |
| C reports, D subscriptions, money core (M3) | yes | yes; web checkout, Play Billing and Play adapter; never run against Razorpay or Google | 546 pytest, 43 Flutter, money code 100% coverage | money and security: signed off after three rounds | `screenshots/money/` | `paid_reports`, `subscriptions` off |
| E consultations, chat (M4) | yes | chat yes; images and offers not built; payouts not run against Razorpay | 627 pytest, 54 Flutter, billing and earnings 100% coverage, 200-session load test | money, security, privacy: signed off after three rounds | `screenshots/consult/` | `consult_chat` off |
| E voice, video, appointments (M5) | yes | yes; PSTN stub only, no recorder; never run against a real LiveKit or coturn | 723 pytest, 63 Flutter, new money paths 100% branch coverage; PostgreSQL | money, security, privacy: signed off after five rounds | `screenshots/calls/` | `consult_voice`, `consult_video`, `appointments` off |
| I admin, J support and legal (M6) | yes | yes; content editor, banners and coupon screens not built (B107) | 797 pytest, 68 Flutter; refund close 100% branches | security, money, privacy: signed off | `screenshots/admin/` | `support` flag; staff need TOTP |
| F assistant, H referrals and share cards, K public site (M7) | yes | yes; no coupon screen, referral reward or first-consultation offer; model and WhatsApp never called | 813 pytest (fake model), 72 Flutter; migration 0010 on PostgreSQL | not yet | `screenshots/assistant/`, `engagement/`, `public_site/` | `assistant`, `share_cards`, `public_site`, `referrals` off |
| G store and puja, E.14 live sessions (M8) | yes | yes; no shipping adapter; no card gateway in the Android app; never run against a real LiveKit | see `modules/G_store.md`; store and order paths 100% branch coverage, PostgreSQL | not yet | `screenshots/store/` | `store`, `puja`, `live_sessions` off |
| L | yes | no | no | no | no | `config/features.yaml` |
| M9 hardening and launch preparation | n/a | web end-to-end in CI, debug APK, encrypted backup and restore test, readiness/metrics, launch checklist, licence inventory, all-charts validator; iOS not prepared, no emulator test, no new load test | 912 pytest (1 skipped), 77 Flutter, web e2e, restore test, validator 198 reports | not yet | n/a | n/a |

## Vastu module (PROMPT_09, 2026-12-24)

Built: property profiles, compass with declination (WMM2025), plan editor, mandala overlay (81/64), checks with sources,
Ayadi with dimension finder, building muhurtas, site guide, learn articles (mr/hi/en), PDF report, sharing with a Vastu
expert. Contract: `docs/modules/vastu.md`. Flags: `vastu` on; `vastu_report`, `vastu_experts`, `vastu_modern`, `vastu_map`
off. Rules: 159 (156 read in the source, 3 not). Review: `docs/review/vastu/DEFECTS.md`; samples and screenshots:
`docs/review/vastu/`, `docs/screenshots/vastu/`.

Not done: the app screen for buying the report (V19); no modern-source rules and no map tiles; the compass was never run on a
real phone; no scholar has checked the Sanskrit readings and no native speaker the Marathi and Hindi.

## Detailed patrika (PROMPT_14, 2026-12-27)

Built: the "Detailed patrika" report type (mr/hi/en, PDF and HTML) beside the question report: the 18 sections of D1
including KP, engine additions of D2 and cited detailed rules. Lal Kitab waits for the owner's source pages. Checks:
305 births in three languages, no document with a problem; 36 printed, 51 to 61 A4 pages
(`docs/review/samples/detailed/page_counts.md`). Review pack: ten sample PDFs per language, and screenshots of every
section for two births per language, in `docs/review/samples/detailed/` (B610); rules in
`docs/review/detailed_rules_*.md`.

Not done: no astrologer has checked the rule conditions and no native speaker the Marathi and Hindi; bhava bala has no
independent oracle (B605).

## Change order 15: karma-centred guidance (PROMPT_15, 2026-12-27)

Built: engine `capacity`, verdict tempering and `personality`; optional track-record fields; guidance library (mr, hi,
en) with factor cards in the existing report, the answers, the detailed patrika and the app; the personality chapter
"Your nature, strengths and capacity"; full-sentence and universal-wording checks. Contract: `docs/modules/karma.md`.
Counts: `docs/review/samples/karma_guidance/counts.md`. Open: B700-B710.

## Service partners, family services, trust (PROMPT_17, 2026-12-27)

Built (contract: `docs/owner/PROMPT_17_PARTNERS_FAMILY_TRUST.md`; migration 0022):
- Partners (A1-A4, A5A, A6, F1, F2): one `ServicePartner` with astrologer and purohit roles, registration that
  resumes, references, temple authorisation, per-role approval and suspension, AI label, intro opt-in, marketplace,
  district pages, `/join` in mr/hi/en, partner dashboard, rites catalogue.
- Bookings and money (A5, E3): purohit and in-person bookings with offers, proof, confirmation, rating, refunds and
  payouts; intro sessions; `session_credit` with an owner switch; TDS/TCS defaults (`docs/STORE_BILLING.md`).
- Family (B1-B3): shraddha tithi by the Aparahna rule with an answer key, family board and calendar, baby names.
- Trust (C, D, E): wellbeing card and quiet period, held partner messages with moderator release, second opinion,
  prediction diary.
- App and admin pages; review pack in `docs/review/` (rites, names, phrase lists, reminder texts, `/join`
  screenshots). Every entry is hidden while its flag is off, and all nine flags are off.

Not done: the paid astrologer review of a second opinion (B990); nothing was run on a real phone or against a real
payment provider; the app screens were checked by widget tests with invented replies; no purohit, counsellor, lawyer,
CA or native reader has checked the catalogue, names, phrase lists, `session_credit` routing or tax defaults.

## Change order 16: subscription updates (PROMPT_16, 2026-12-27)

Built (flags off): dated events per profile with an importance score; messages in mr, hi and en with a monthly digest
and a birthday PDF, held until the owner approves each template; delivery by inbox, push (FCM), email (SES) and
WhatsApp (Meta Cloud API) with consents, STOP, unsubscribe, limits and fallback; plans, free month, pre-debit notices,
receipts and skip; written questions; settings, family consent and deletion; admin dashboard, template review, send
history and kill switches; app screens. Simulation: `docs/review/subscription_templates/simulation.md`. Module note:
`docs/modules/D_subscriptions.md`. Open: B800-B894.

Not done: no live call to Razorpay, SES, Meta, FCM or the stores; no astrologer, lawyer or native-speaker review.

## Change order 18: complete patrika (PROMPT_18, 2026-12-27)

Built: the complete patrika (at most 105 A4 pages; first built for 95-105, the minimum was dropped at the owner's wish, flag `report_complete` off, not on sale until a price is set): chapter
generators and one window engine (`engine/complete/`), builder with page budget, question answers, optional order-form
details in the app, C4 validators, six fictional answer-key charts (`tests/fixtures/complete/`, page count checked in
CI) and the review pack `docs/review/complete_patrika/`. Contract: `docs/modules/complete.md`.

Owner tasks: set the price, store product ids and subscriber discount (`config/report_complete.yaml`, `product`);
read the six Marathi PDFs and the Hindi and English one; give the common ashtakavarga table if it is to be printed
beside the BPHS one (B1020); have an astrologer confirm the answer keys and the B1000-B1006 and B1030 defaults.

Not done: PROMPT 17's shared and family views must drop the blocks marked "private" (B1052). No astrologer has checked
the rules and no native speaker the Marathi and Hindi.

## UI quality pass (2026-12-29)

Whole-app audit and fixes; see `docs/review/UI_REVIEW.md`.

## Independent review 3 (2026-12-31)

A third review of the whole project, all serious findings fixed; see `docs/review/INDEPENDENT_REVIEW_3.md`. Reports say
each thing once and are 10 to 24 pages shorter. Questions: B1210-B1218.
