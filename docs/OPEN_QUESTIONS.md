# Open questions

Decisions the owner must take. Each has a provisional default that is already applied, so work never waited for it.

| # | Question | Default applied | Why |
|---|---|---|---|
| E1 | Swiss Ephemeris licence | Not used in production (change order 1). Skyfield + DE440s | Owner holds no commercial licence. |
| E2 | True or apparent planet positions? | "True" (geometric) positions; `apparent_positions` setting switches | Matches the reference oracle's convention; the two differ by under 0.01 degree. |
| E3 | Rahu/Ketu mean or true node? | Mean node; `true_node` setting | Master prompt. |
| E4 | True Chitra ayanamsa differs from Swiss Ephemeris by up to 0.0057 degree (target is stated for Lahiri only) | Kept | Swiss applies aberration and nutation to the star Spica; we place its mean catalogue position at 180. |
| E5 | Supported years | 1850-2149 | DE440s covers 1849-12-26 to 2150-01-22. Outside it the API returns a translated message. |
| E6 | Exact day Bombay Time (1955) and Calcutta Time (1948) ended | Treated as in use for that whole year, and the user is asked | Published sources give the year only. |
| E7 | War time 1941-10 to 1942-05 | IST by default, user is asked | The tz database calls its only source dubious. |
| E8 | Births before 1906 | Madras Time by default, Local Mean Time offered | Railway standard before IST. |
| E9 | BPHS vs Varahamihira Ashtakavarga places (Moon, Venus) | Parashara tables; SAV total 337 | Matches the oracle for all 64 charts. |
| E10 | Shadbala differs from PyJHora by more than 2 % in many totals | Engine follows BPHS; nothing forced. Formulas and per-component gaps are in `SHADBALA_NOTES.md`, every case in `SHADBALA_DIFFERENCES.md` | The oracle gives out-of-range Dig and Paksha values and uses other day-count epochs. Please verify a few charts in Jagannatha Hora. |
| E11 | Sun and Moon Cheshta bala | Not added again (B.V. Raman, V.P. Jain) | Their value is already inside Kala bala. |
| E12 | Planetary war winner and size | Northern planet wins; the whole strength difference moves | BPHS is brief here. |
| E13 | Combustion orbs | Surya Siddhanta ch. 9; separate retrograde orbs only for Mercury and Venus | Classical source. |
| E14 | Rahu/Ketu dignity | Exalted Taurus / Scorpio only | BPHS; other schools differ. |
| E15 | Vimshottari year | 365.25 days; setting | Master prompt. PyJHora's default (solar returns) differs by a few days. |
| E16 | Legal check of the ODbL time-zone boundary data | Used with attribution | Permissive for a web service; owner may wish to confirm. |

## Backend, narrator and report

| # | Question | Default applied | Why |
|---|---|---|---|
| B1 | Which Anthropic API key pays for report analysis? | None configured. `ANTHROPIC_API_KEY` must be set in `.env`; until then use `LLM_PROVIDER=template`. No real Claude call was made while building; the Claude path is tested with a fake client only. A key found in the build environment belongs to another project and was not used. | Spending money on another project's key is not allowed. |
| B2 | Phone OTP provider | Email OTP by SMTP only; `OtpSender` accepts another provider. | Provider not chosen. |
| B3 | SMTP server and sender address | Not configured; development writes the code to the log, production refuses to send without `SMTP_HOST`. | Owner's account needed. |
| B4 | Sakal Marathi font | Not included; Mukta and Tiro Devanagari (OFL). | Licence not confirmed. |
| B5 | A section fails validation twice | The fixed template text for that section is used. | A report must never show unvalidated text. |
| B6 | Privacy contact email and admin emails | `PRIVACY_CONTACT_EMAIL`, `ADMIN_EMAILS` in `.env`. | Owner to provide. |
| B7 | Saturn periods against dasha tone | Months and health periods inside Sade Sati or Ashtama Shani are "prepare", never "favourable". | One period must not be called both. |
| B8 | Rate limits are kept in memory | One API process on the single VPS. | No Redis in the agreed stack. |
| B9 | Application ID, app name, web title | **Owner to decide before first upload.** Placeholder `com.kundliapp.kundli`, names कुंडली / कुंडली / Kundli, all in `app/identity.json`. | The ID cannot change after the first Play upload. |
| B10 | PDF storage volume | PDFs are made on request and not stored, so there is no PDF volume or PDF backup. | Less personal data at rest. |
| B11 | Native-speaker review of Marathi and Hindi text | Written by Claude; checked by the validator only. | A person should read `backend/i18n/strings.yaml`, `backend/narrator/phrases.yaml` and the samples before launch. |
| B12 | Testing on real phones | Web screenshots and widget tests only; pinch-zoom, screen reader and the installed Android app are untried. | No device or emulator was used. |
| B13 | The template analysis is much simpler than the AI one | Used when no API key is set and for all samples. | Judge report quality with a real Claude run before launch. |
| B14 | Should a PDF stay the same after the app is updated? | The report content is stored (engine summary, findings, every section, model and tokens), so no LLM call is ever repeated and the text is identical for the same app version. Screen labels and layout come from the current version. | Freezing labels too would mean storing rendered files, which you decided against. |
| B15 | Tokens of a failed narration attempt | Cost is recorded for reports that are finished. A call that ends in an error before that is not in `report_costs`; the provider's bill is the full figure. | Rare, and retried by the job queue. |
| B16 | Hand-verified Jagannatha Hora charts | `tests/golden/manual/` is empty, so the 2 % Shadbala check is skipped. About 5 charts from different years would settle E10. | Only the owner can produce them. |
| B18 | Date of today's-planets events: whose time zone? | The birth place's time offset (India Standard Time for Indian births). | Readers are mostly in India. |
| B19 | Where does the new section go in Part 2, which has no dasha section? | After "Coming years" (the dasha-based section), before the closing message. In Part 1 it follows the dasha tables. | Change order 3, item 5. |
| B20 | Report date other than today | Chosen on the last form step (1900 to 2100, not before birth). An existing report is not re-dated; a new one is made. | Stored reports stay identical on every download. |
| B21 | Natal points "upcoming dasha lord"; third focus planet | Upcoming = Antardasha or Mahadasha starting within 12 months. A third focus planet only if its score is at least 0.8 of the second's (`weights.yaml`). | Item 3 says top 2 or 3 without a rule. |
| B22 | Aspects of Rahu and Ketu; fast-planet degree hits | Nodes: 7th aspect only, as elsewhere in the engine. Fast-planet hit: within 5 degrees on any day of its window. | BPHS ch. 26 gives no special node aspects. |
| B23 | Ranking check by an astrologer | The two golden top-three lists (`tests/golden/focus.json`) were checked against the written rules only. | No astrologer review yet. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B24 | Depth and wording of the report without an API key | Composed from `content/interpretations/`; Marathi and Hindi got a naturalness pass by AI editors. | A native reader marks `docs/review/library_mr.md` and `library_hi.md`. |
| B25 | Validator: how signs and dates are recognised | Signs are checked wherever named, in every Marathi and Hindi form of the glossary names (the person's first name is left out). A date without a year must be a day and month of a data date inside the report window (12 months back to 18 months ahead). Degrees and full dates in a planet's paragraphs must be that planet's. | An ordinary word that is also a sign (कन्या, सिंह) is read as the sign, so the text must use another word. |
| B26 | "Seed of the chart ID" for choosing sentences | A hash of the chart's rounded longitudes, so the same birth details give the same text even after a report is remade. | A database id would change on every new report. |
| B27 | Classical citations (`basis`) | No chapter or verse numbers; text name and principle only, every entry `verified: false`, enforced by the lint. Reports never show a citation. | Set `verified: true` per entry only after someone checks it against the text. |
| B28 | Minimum section lengths in rules mode | 150 words for each narrative section, question and the 12-month plan; 60 for coming years; 15 for the closing; the planets section keeps change order 3's limits. | Change order 3 gives limits only for planets; 150 comes from change order 4 item 5. |
| B29 | Where change order 4 is delivered | Added to the open pull request from `claude/eager-faraday-br5wkl` (not merged). | One branch is in use. |
| B30 | Where the sample PDFs live | `docs/review/` holds Markdown and PDF; `docs/samples/` was removed. | Change order 4 asks for both in `docs/review/`. |
| B17 | GitHub Actions stopped running (2026-12-22): "recent account payments have failed or your spending limit needs to be increased" | Fix under GitHub Settings, Billing & plans, then re-run the checks on the pull request. Last green run: commit `ca38674`; later commits change only the two deploy scripts and docs, and tests pass locally. | Only the account owner can change billing. |
| B31 | Phase 2 `accounts` table | The existing `users` table is extended; no second table. | Avoids a data migration. M1. |
| B32 | Branches for Phase 2 | `claude/phase2-m<N>`, one pull request per milestone; M0 starts from the Phase 1 branch until PR #2 is merged. | The prompt asks for one PR per milestone. All milestones. |
| B33 | Owner inputs (Phase 2 section 13) | Gateway test mode, "to be filled" placeholders, money flags off. | Not yet provided. M3 onward. || B34 | OpenAPI files | Each module's endpoint list is in `docs/modules/`; its OpenAPI file (`docs/modules/openapi/<module>.json`, generated from the Pydantic schemas) is written before that module's code. | Keeps one source of truth. M1 onward. |
| B35 | Wallet balance on account deletion | Must be refunded or explicitly forfeited first. | Refund policy is the owner's. M3. |
| B36 | Play and StoreKit server details | Confirm against current platform documentation before M3. | Not verified yet. M3. |
| B37 | Sunrise definition for panchang | Centre of the disc without refraction (existing engine); moonrise uses upper limb and refraction. | Published panchangs often use the upper limb; a few minutes differ, also Rahu kalam. |
| B38 | Panchang end times | Geometric positions, as the rest of the engine. | Apparent positions move them by up to a minute. |
| B39 | Moonrise/moonset day | Civil day, midnight to midnight. | Some panchangs use sunrise to sunrise. |
| B40 | Vashya, Yoni, Gana tables | Most common published version; `verified: false`. | Gana pairs corrected from web sources; an astrologer should still check (see RESEARCH_ANSWERS). Settled from books and web on 2027-01-01, no astrologer: kept, the published tables disagree with each other on gana points (RESEARCH_ANSWERS_BOOKS.md). |
| B41 | Cancelled Nadi/Bhakoot dosha | Score stays 0, dosha marked cancelled; Bhakoot exception only same or mutually friendly sign lords. | Some software awards full points. |
| B42 | Manglik | Houses 1,2,4,7,8,12 from lagna, Moon, Venus; cancellations as coded; both partners = balanced. | Some traditions omit house 2. |
| B43 | Matching with unknown birth time | Noon Moon; matching warns when the birth star or Moon sign is not certain. | Module B matching. |
| B44 | Manglik match when one side is cancelled | A cancelled dosha counts as none, so present + cancelled is one-sided. | Some practitioners treat it as balanced; owner's choice. |
| B45 | Ekadashi on two sunrises | Second day; no dashami-viddha rule, no Smarta/Bhagwat split. | Module B. |
| B46 | Raksha Bandhan, Janmashtami | Purnima at sunrise; the evening before if under three muhurtas remain (Bhadra itself is not computed). Janmashtami: midnight tithi, Rohini ignored; 2027 differs between publishers (24 or 25 August). | Module B. |
| B47 | Lakshmi Puja | Amavasya at pradosh (mr 2025: 20 October). Some Maharashtra almanacs print 21 October; a convention choice, kept. | Module B. |
| B48 | Dropped lunar month; regional festival lists | A kshaya month carries both names, so its observances are kept (flag `kshaya_month`); `mr`/`hi` lists need an astrologer. | Module B. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B49 | Muhurta scope | Day windows only (no night marriage muhurta); no lagna shuddhi, disha shool, naming-day or solar-month limits; Chaturmas and kharmas block marriage and griha pravesh; lists and points need review. | Module B. |
| B50 | Varshaphal conventions | Positional friendship, Tajika decans, year lord = strongest claimant aspecting the annual lagna else Muntha lord; a Moon choice passes to the strongest planet in itthashala with her, else stays if she is trirashi lord, else her sign lord. Full Mudda periods. | Module B. |
| B51 | Char dasha | K. N. Rao method, no exaltation/debilitation change; later cycles repeat the first one's years. | Module B. |
| B52 | Verification of B45-B51 tables | Written from memory; an astrologer must check before release. | Module B. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B53 | Old sign-in tokens after M1 | Not accepted; users and guests sign in again. | Assumes nothing is deployed. |
| B54 | Phone sign-in provider | `log` adapter (returns 503 in production); msg91/twilio are stubs; flag off. | Owner picks the provider. |
| B55 | Google and Apple buttons | Not built in the app; need the SDKs and the owner's client ids. Flags off. | Server side is ready. |
| B56 | Dev email sender logs the code | Left as is for local development. | Never used in production. |
| B57 | Consent record retention after deletion | 1095 days (`consent_retention_days`). | Needs legal confirmation. |
| B58 | SMS daily cap and OTP limits | 500 a day, 10 checks per identity per hour; cap kept in memory. | A restart resets it; move to Redis with M3. |
| B59 | Kundli form saves every person as `self` | Relation and permission are asked in the profile editor only. | Should the form ask too? |
| B60 | Push devices | The app registers none until FCM/APNs exist; flag `push` off. | Owner's accounts needed. |
| B61 | New Marathi and Hindi app text | Not reviewed by a native reader. | Review before launch. |
| B62 | Marathi future form in free texts | `करील / लावील` kept. | `करेल / लावेल` is more common today; owner's house style. |
| B63 | Choghadiya "रोग" label | Shown as `रोगप्रद` (the validator bans `रोग`). | A reader may prefer the traditional name. |
| B64 | Regional names (Hindi festivals, Marathi yoni "केसरी") | Left as written. | Native reader to confirm. |
| B65 | English "sensitive point" in alerts | Left; Marathi and Hindi now say "important point". | Align if wanted. |
| B66 | Muhurta range and load | 90 days a search; at most 2 heavy computations at once; limits in settings. | In memory, so assumes one API process. |
| B67 | Festival location | Coordinates snap to a 1-degree grid. | Enough for tithi-based dates; may differ near a boundary. |
| B68 | KP | Only KP-ayanamsa positions; no sub-lords or Placidus cusps; flag off, no screen. | Needs an engine addition. |
| B69 | Matching sides | `a` is the groom and `b` the bride of the classical tables. | The app labels them so. |
| B70 | Chalit view and offline entry points | Chalit is a table; entry points are hidden when `/meta` cannot be read. | Change if wanted. |
| B71 | Alerts coverage | Self, horoscope and daily-horoscope profiles, 3 days ahead; page shows 90 days. | Cost per user. |
| B72 | Who may buy and pay | Signed-in accounts only; adults confirmed on the server. | Guests buy nothing. |
| B73 | Client platform is only a claim | `trust_web_platform` off; a client claiming `web` could still spend Play credit on digital goods. | Store rule risk; owner's legal review before launch. |
| B74 | Tax and invoices | Wallet recharge invoiced with tax at recharge (no second invoice on spend); 18%, SAC and `KM/26-27/000001` are placeholders. | Accountant to confirm. |
| B75 | Store prices and coupons | Store sets the price; coupons refused on Play and StoreKit. No real store adapter yet. | Owner accounts needed. |
| B76 | Raw webhook retention | Kept encrypted with no expiry; may hold email or phone. | Set a retention period. |
| B77 | Staff money caps | Adjustment ₹1,000 each, ₹5,000 per staff per day; not their own wallet. | Owner to set. |
| B78 | Razorpay behaviour | Built from knowledge: `refund.failed`, plan and refund lookups, offers, mandate cancel, retry window (12 h). Never run against Razorpay. | Confirm in test mode once keys exist. |
| B79 | Subscription and charge lock order | A narrow deadlock is possible; PostgreSQL aborts one and it is retried. Untested. | Watch in load tests (M9). |
| B80 | App gaps before payments go live | No resume or cancel for an unpaid order; recharge packs hardcoded in the app; no wallet history list; subscriptions not payable from wallet; a subscription quote does not warn about a running one. | Fix before enabling `paid_reports` or `subscriptions`. |
| B81 | A refund the provider will never make | Finance closes it by hand: `paid_outside` (bank reference, used once) or `not_made` (never for automatic or ungranted refunds). Only when the provider refused it or after 7 days; never while a call runs, a provider id is held or the last answer is unknown (Retry asks again first), so a provider that never answers keeps it open. | Accountant to confirm the bookings. |
| B82 | Recharge packs | ₹100, 200, 500, 1000; shown only when a consultation flag is on. | Owner to set. |
| B83 | Chat images, photo upload, free first consultation, offer badges | Not built; profile photo is an https link. | Needs object storage (M7/M9). |
| B84 | Billing start and cancel | Billing starts when both sides are connected; an unjoined session costs nothing; a cancelled request is `expired` with reason `cancelled`. | Owner to confirm. |
| B85 | Commission on gift credit | Charged on the full cost, so the platform bears the credit. | Owner to set. |
| B86 | TDS/TCS, commission, windows, retention | Placeholders in `config/consult.yaml`; TDS/TCS 0. | Accountant and owner. |
| B87 | Razorpay Route | Onboarding does not match Razorpay's Route steps; see B151. Payouts stay off. | Confirm in test mode. |
| B88 | Several API processes | Needs `REDIS_URL` and the redis package (tested with a fake). | M9 deploy. |
| B89 | Moderation word lists (mr, hi) | Written by an AI. | Native review. |
| B90 | Unbilled time after silence | Up to 3 windows of 25 s per session (about 75 s); the third silence ends it. | Closing it fully needs delivery receipts in the billing rule. |
| B91 | Chat app gaps | `low_balance` sent once; receipts not replayed on reconnect; astrologer sees no question or chart before accepting; timeouts and minimum minutes not published to the app; weekday 0 = Monday; no unblock screen. | Fix before enabling `consult_chat`. |
| B92 | Astrologer agreement text | Short placeholder. | Owner or lawyer wording. |
| B93 | Late-cancel and no-show fees | 0% (`appointments` setting); 24 h free cancellation, 10 minutes to arrive. | Owner to set; blocks `appointments` revenue rules. |
| B94 | Fee disputes and tax for late-cancel and no-show fees | A fee is earned like a session. The client can dispute it within the dispute window; finance can refund it in full or part and the astrologer's share is reversed; an open dispute holds the earning back. No separate tax invoice or credit note for a fee (the recharge was invoiced). | Accountant: invoice and credit note. Owner: window. |
| B95 | Masked PSTN provider | None; `NoPstn` refuses. | Owner picks Exotel or another. |
| B96 | Call recording | Not built; setting `recording` false. If switched on it only shows the consent step. | Lawyer and owner before any recorder. |
| B97 | LiveKit and coturn not run | Token, webhook and room-service shapes and the compose settings built from knowledge; tests use the fake provider. | Verify on the VPS before `consult_voice`/`consult_video`. |
| B98 | Calls when LiveKit cannot be reached | Billing stops after 25 s, so talk that continues meanwhile is free. | Monitor LiveKit. |
| B99 | TURN over TLS | Not configured. | Add certificate on 5349 if strict networks fail. |
| B100 | Android release size and permissions | livekit_client adds camera, microphone and Bluetooth permissions and native libraries; Play data-safety form must say so. | M9. |
| B101 | Call screen on real devices | Built for web and Android; no call made with real audio or video. | Device test on the VPS. |
| B102 | Appointment reminders | Inbox and push at 24 h and 1 h; no SMS or WhatsApp. | M8. |
| B103 | Booking times in the app | Shown in the device's time zone, 24-hour. | Change if users expect IST. |
| B104 | Sudden network loss on a call | Counted as on the call until LiveKit removes the participant (not measured). | Measure on the VPS; lower LiveKit's timeout or add client heartbeats. |
| B105 | First authenticator enrolment | Whoever passes the email code of a staff address enrols it (within 10 minutes of signing in); no recovery codes; another admin resets it. A single admin who loses the phone needs a database delete of `staff_totp`. | Owner: enrol right after deployment and keep two admins. |
| B106 | Time limits for grievances, breach notices and tickets | No legal period assumed: `grievance_ack_hours`, `grievance_resolve_days` unset; tickets purged 1095 days after closing; breach notices are recorded, not sent. | Lawyer. |
| B107 | Content editor, banners, coupon and catalogue screens | Built: editor for help, learn and legal pages, banners, coupons (both flags off). Astrology text stays in files with review. A refunded order does not give the coupon use back. No report catalogue screen. | Owner: switch `banners` and `coupons` on when wanted; say if a refund should free the use. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B108 | Legal pages | Templates in mr, hi, en, to be reviewed by a lawyer; company name Northbound Private Technologies; address, GSTIN, officer, contacts, jurisdiction "to be filled". The company refund windows section says the owner will fill it (edit `content/legal/`). Marathi and Hindi not checked by a native speaker. | Lawyer and owner. |
| B109 | Astrologer sees question and kundli summary before accepting, after consent | Owner decided yes (2026-12-23). Not built in M6 (consultation change). | Build with the next consultation change. |

## Owner answers, 2026-12-23

- Not decided (current assumptions stay): prices and sales, commission, late and no-show fees (0), TDS/TCS (0), AI assistant (built, off), VPS and domain (calls off).
- Company: Northbound Private Technologies. Address, GSTIN and grievance officer: to be filled.
- Launch order: A free features and paid reports, B chat, C calls, each behind its flag.
- Platforms: web and Android first, iOS later.
- Before accepting a request the astrologer sees the question and a kundli summary, only with the user's consent for that request, which is recorded.
- Export the Marathi and Hindi library and the astrology rules to `docs/review/` whenever a milestone changes them.
- Legal pages and astrologer agreement: templates marked "to be reviewed by a lawyer".
- Privacy: the owner has a backup of `documents/hba-b2-gahankhat` and asked for the remote branch to be deleted. The session's GitHub access refused the delete (HTTP 403), so the owner deletes it. Other branches stay until the owner decides.
| B110 | Idle tickets and grievance retention | Answered tickets close after 30 idle days; resolved grievances are deleted after 1095 days; unanswered and unresolved ones stay. | Lawyer to confirm. |
| B111 | Bank reference after a late provider answer | The provider id replaces the stored manual reference, so it could be typed again (the audit log keeps it). | Separate unique column later. |
| B112 | AI assistant: key and monthly spend cap | No key; `ASSISTANT_MONTHLY_CAP_INR=0`; flag off. Without both, or without the user's consent, the rules text is the answer. Model `claude-opus-5-6` (needs 30-day data retention at Anthropic). Never run against the real API. | Owner sets key and cap; run a test call first. |
| B113 | AI assistant: daily questions | 5, and 20 with a running subscription (settings); rules answers count too. | Owner to set per plan. |
| B114 | AI assistant: privacy text | The consent text says that the typed words may be sent and that the check for personal details is not perfect; the legal privacy template does not yet describe it. | Lawyer to add before the flag is on. |
| B115 | Checking AI answers | The model only returns numbers of supplied sentences; anything else is refused and the rules text is shown. It cannot reword. The typed question is sent only when nothing in it looks like a birth or contact detail; this check is best effort. | Sample real answers before launch. |
| B116 | Referral reward, first-consultation offer, coupon screen | No reward is paid; codes and joins are only recorded. Coupons stay as the quote's existing setting. First-consultation offer not built. Deleting an account and opening it again allows a new referral claim: settle this before any reward is paid. | Owner to set amounts; build with the money launch. |
| B117 | WhatsApp provider; email notices | Log adapter only (nothing sent); email needs SMTP and the `email_notices` flag. Each code has a short text; the worker sends after commit, and at the end of quiet hours (account messages at once). A message lost while sending is not retried. | Owner picks a provider; templates need approval there. |
| B118 | Public site address and app link | `PUBLIC_BASE_URL` empty; production refuses to start with `public_site` on without it. No app link until `APP_URL` is set. The home address `/` stays the app. | Set both on the VPS. |
| B119 | Public site content | Kundli and matching pages only explain; there is no public calculator form. Panchang is for Pune. Astrologers appear only if they switch on the listing in the app, have a chat rate and a consultation flag is on. | Lawyer to cover the listing in the astrologer terms. |
| B120 | Helpline for a person in distress | `ASSISTANT_HELPLINE` is empty: the message names no number and points to local emergency services or a trusted person. The phrase list (`content/moderation/distress.yaml`) cannot catch every wording. The check is in the assistant only. Production refuses to switch the assistant on without the number. | Owner to give a verified number; native reader to review the mr/hi phrases and message. |
| B121 | Push notices | Sent before the transaction commits (harmless while push only writes to the log). | Send through the outbox before adding a real push provider. |
| B122 | Store tax | HSN/SAC codes and GST rates for goods and puja are empty; production refuses such sales until filled. One rate for both. | Accountant to fill; say if rates differ per item. |
| B123 | Cancel and return windows | Goods: cancel until shipped, return within 7 days; puja: cancel until 24 hours before; full refund, no fees. | Owner to confirm; refund policy text to be reviewed by a lawyer. |
| B124 | Shipping | No partner, no shipping fee; staff enter tracking by hand. | Owner to choose a partner and fee. |
| B125 | Live session refunds | Full refund before start or if called off; a buyer may cancel 10 minutes after a start that did not happen, the session is called off after 30. A host can start and end at once, which marks tickets done with no refund; an alert `liveEndedEarly` is raised when a session is ended before a quarter of its length. | Owner to confirm the minutes, and decide whether such a session is refunded. |
| B126 | Retention of order addresses | Cleared 30 days after the order is over, and on account deletion. | Lawyer to confirm the period. |
| B130 | Backup encryption key and offsite copy | Passphrase file made by `setup_vps.sh`; no offsite target. | Owner to keep a copy of the key off the server, or give a public key and set `BACKUP_OFFSITE`. |
| B131 | Where alerts and errors go | Log files only (`ALERT_CMD` empty, no error service). | An outside uptime check and an alert channel are the owner's choice. |
| B132 | Android camera and microphone permissions in a release without calls | Left in the manifest. | Decide before the phase A upload (`docs/LAUNCH.md`). |
| B133 | Android end-to-end test on an emulator (section 12) | Not built: CI builds a debug APK only; web flows are tested end to end. | No emulator available while building; test on real phones. |
| B134 | Play sales where Google funds a discount or Play Points are used | Invoiced, booked and refunded at the listed price (what the developer is paid on), though the buyer paid Google less, or nothing. | Accountant: is the listed price the invoice and GST value, or the amount the buyer paid? |
| B140 | Birth time unknown: what counts from the Moon | Houses, house lords, yogas, house points and the lagna's share of the Ashtakavarga use the Moon sign in place of the lagna. Shadbala still uses the 12:00 chart. No lagna, D9 or D10 chart is shown. | Astrologer to confirm, mainly the Ashtakavarga share, the yogas read from the Moon, and Shadbala. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B141 | "About ±15 minutes" | A note lists what differs 15 minutes earlier or later (lagna, D9 and D10 lagna, Moon sign, nakshatra, pada; dasha when its end moves 30 days or more). The D9 or D10 lagna differs in most charts. The 1 degree border rule (KUNDLI_RULES 7) is unchanged for exact times. | Owner to say if the D9 and D10 items are wanted. |
| B142 | Ganesh Chaturthi and Vasant Panchami | Ganesh Chaturthi takes the midday period (madhyahna kaal), Vasant Panchami the forenoon (purvahna, sunrise to midday); each takes the day covering more of its period: 4-9-2027 for Ganesh Chaturthi, 26-1-2023 and 14-2-2024 for Vasant Panchami (Pune). Ram Navami and Vat rules still test the midday point. | Astrologer to confirm. Settled from books and web on 2027-01-01, no astrologer: kept, both rules. Dharmasindhu would put Vasant Panchami a day earlier in 2019, 2020, 2023 and 2035, but the calendars in use kept 26 January 2023, so the printed practice stands (RESEARCH_ANSWERS_BOOKS.md). |
| B143 | Provider refund or chargeback of credit already used | What was used is a loss (`suspense`, alert `refundExceedsCredit`); the astrologer is paid for time served, also in a session still running. Other credit of the same person is not taken. | Owner: say if other credit or future recharges should repay it. |
| B144 | Chargeback phases | Every dispute, also a `fraud` or `retrieval` one that may not debit, sets the money aside until `won`/`closed` or `lost`; a lost one gets a credit note like a refund. A dispute that is never closed stays on the list as `chargebackOpen`. | Accountant: credit note or not; confirm the event names in gateway test mode. |
| B145 | Missed captures | Orders of the last 7 days are asked about daily; staff can check any one. Subscription charges are not covered (they come only by webhook). | Verify `orders/<id>/payments` in test mode. |
| B146 | Transfer status | Only `processed` is paid. A reply without a status stays `processing` and alerts after a day. Live payouts stay off (`razorpay_payouts_live`). | Verify statuses and `transfer.*` events in test mode. |
| B147 | Client disconnects in a session | At most 300 s in total without billing because the client's own connection closed (`max_client_paused_seconds`, admin setting); then the session ends and nothing more is billed. Each single absence is still limited by the grace time. | Owner to confirm; a poor mobile network uses the same allowance. |
| B148 | Real-time route and country | The router is asked with country IN. An appointment booked before a route was blocked still starts. | Say if blocking should also cancel bookings. |
| B149 | Birth time unknown: no dasha | No current dasha, dasha tables, dasha explorer or annual chart. A month is favourable when the Sun is 3, 6, 10, 11 or Jupiter 2, 5, 7, 9, 11 from the Moon (never inside a Saturn period); a question's periods are the months Jupiter is in or aspects the topic's houses from the Moon. | Astrologer to confirm the transit rules. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B150 | Sign-in code limits | Per network address 5 an hour, per address and email/phone 3, per email/phone from all addresses 20 (`OTP_*`). A stranger on one network cannot lock the owner out, but one with 7 or more network addresses can still use up the 20; the same stranger can send the owner at most 20 codes an hour (SMS costs money, capped a day by `SMS_DAILY_CAP`). Many people behind one mobile-network address share the address limits. | Owner to confirm the numbers; a captcha would be the next step if abused. |
| B151 | Razorpay linked-account onboarding | Not changed: it needs the stakeholder, product and bank-detail steps and Razorpay must enable Direct Transfers. | Build before any payout; needs the gateway account. |
| B152 | Births before 1906 in Bombay or Calcutta | Madras Time or local mean time offered; the city's own civil time is not. | Likely worth adding (one source); astrologer to say which should be the default. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B153 | Who sells a consultation (owner, 24-12-2026) | The company is the SELLER of consultations and astrologers are its service providers, not sellers on a marketplace. So a payout is a fee for professional services: TDS on professional fees, not e-commerce TDS, and no TCS by an e-commerce operator (`tcs_bps` stays 0). | **Needs lawyer and CA confirmation**, also that the terms, invoices and agreement say the same. |
| B154 | TDS rate and yearly threshold | `payout.tds_bps` 0, `tds_threshold_paise` 0 (off), `tds_no_pan_bps` 0 (off). With a threshold: payouts created in April-March (IST), pending, being sent or paid, are added up; nothing is withheld until they pass it, then what was not withheld earlier is caught up, never more than the payout in hand. The higher rate is for a bank payout without a PAN (with Route the gateway holds it). Puja partners keep the plain rate. | CA: section, rates, threshold, whether TDS is on the whole year once it is passed, the date that counts (credit or payment), and returns after a cancelled or returned transfer. |
| B155 | PAN and bank details after account deletion | Bank details are cleared. The PAN (encrypted) stays only if tax was withheld from a paid payout; the name is not kept and nothing purges the PAN later. Payout rows (amounts, TDS, UTR) stay under a random key. | CA/lawyer: what the TDS returns need kept (name, address too?) and for how long. |
| B156 | Bank transfers made by hand | `BANK_PAYOUTS_ENABLED` off. Staff check the details before verifying (no penny-drop or PAN check); astrologers with bank details cannot use Route. The export is an XLSX; a lost file is downloaded again, and the bank statement must be checked before uploading it. A UTR is unique among astrologer payouts, not checked against puja partners'. | Owner: who checks the bank statement, and whether the bank takes this XLSX or needs its own format. |
| B157 | One finance person | The same person may verify details, export, mark paid and correct a UTR (all audited); nobody may do so for their own account. No second approval. | Owner: is a maker-checker rule wanted once there are two finance people? |
| B158 | Downgrading below migration 0015 | Do not, once a bank payout exists: the downgrade drops `payouts.method`, so bank payouts would look like Route payouts (a pending one could be sent to the gateway) and the exported accounts and bank details are lost. Settle or cancel them and take a backup first. | No decision needed. |
| B159 | How long gateway event bodies are kept | `WEBHOOK_RETENTION_DAYS` 180, then the body is blanked; event id and times stay. Payer email, phone, card, UPI id and address are not stored at all. Invoices, ledger and payments are untouched. | Owner and lawyer/CA: the period (chargeback window, accounting evidence), and whether rows stored before this change need anything sooner. |
| B160 | How long stored replies to repeated requests are kept | `IDEMPOTENCY_RETENTION_DAYS` 30. After that a very old retry would be taken as new. Expired one-time codes are deleted by the hourly purge. | Owner to confirm. |
| B161 | Consent for the AI-written report | No separate consent: the privacy notice says what is sent. The notice and legal page changed but their version stays 1 (nothing is launched). "Ask about my kundli" has its own consent. | Lawyer: is a separate consent needed, and a new notice version. |
| B162 | Lunar months for marriage and griha pravesh | Marriage: Vaishakha, Jyeshtha, Ashadha (until Devshayani), Kartika (after Prabodhini), Margashirsha, Magha, Phalguna. Griha pravesh: Vaishakha, Jyeshtha, Kartika, Margashirsha, Magha, Phalguna. So Pausha and Chaitra give nothing. Lists in `config/muhurta.yaml`; the solar rules (Kharmas) still apply. | Astrologer to confirm, mainly Ashadha and Kartika for marriage, and Kartika and Margashirsha for griha pravesh (docs/RESEARCH.md M1). Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B163 | Saturn periods and "favourable" | A whole Sade Sati / Ashtama Shani is told with its returns. Months and health periods inside a stay are never favourable; a dasha period is called a time to prepare when more than half of what is left of it lies in a stay. Without a birth time, a month of a "prepare" year is not offered as favourable in a question answer. | Astrologer to confirm, mainly that a 7.5-year Sade Sati leaves few favourable periods. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B164 | **Owner question: what commission on consultations?** | `config/consult.yaml` ships `commission_bps: 3000` (30%), a placeholder nobody decided: switching consultations on without setting it takes 30% of every session. Puja commission has no default (none until set). | Owner to decide the rate (and any per-skill rates) before `consult_chat`, `consult_voice`, `consult_video` or `appointments` go on. |

## Vastu module (sources; details in `docs/RESEARCH.md`)

| No. | Point | Default used | Who / what is needed |
|---|---|---|---|
| V1 | Vastu: readings of the Sanskrit | Mayamata and Samarangana rules are our own reading of the printed Sanskrit, marked `verified: true` because the verse was seen. | Sanskrit scholar or Vastu expert to check before the paid report. |
| V2 | Ayadi: remainder 0 | Counts as the last value of the cycle. Manasara calls no remainder in aya or in vyaya auspicious; Samarangana 26.51 rejects a house without vyaya. With this default, vyaya 0 becomes 10, the largest expense. | Vastu expert to decide, mainly for vyaya. |
| V3 | Ayadi: which base, and no names for aya and vyaya | Manasara's formulas (length, breadth, perimeter). Mayamata uses length + breadth, Samarangana the area. The 12 aya and 10 vyaya values are plain numbers. | Expert to confirm; a printed Manasara or Acharya's dictionary may give names. |
| V4 | Ayadi: unit | Hasta of 24 angula = 45.72 cm (18 inches), adjustable. The texts give no fixed length; Mayamata names 26 angula for buildings. | Owner or expert to choose the default. |
| V5 | Doors W3 and S6 | Neutral, because editions or texts disagree. E2 is also neutral. | Vastu expert. |
| V6 | Marma points on the 64 grid | Only the crossing of the two diagonals is used; marma checks run on the 81 grid. Which deity has which half of the inner corner squares is not stated. | Expert, if the 64 grid is to be used for checks. |
| V7 | Foundation stone: SE or NE | Two Sanskrit texts say south-east, the 1884 English north-east. Shown as neutral. | Family priest or expert. |
| V8 | Muhurta: door fixing and entry after renovation | Door fixing uses the bhoomi puja list. Renovation entry uses the griha pravesh rules, and also allows Shravana and Kartika. No direct source found. | Astrologer to give the lists; Muhurta Chintamani verses needed. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| V9 | Muhurta: bhoomi puja stars | A published 15-star list, `verified: false`; Pushya is not in it. Months: the five of Samarangana 26. The 9th tithi is left out although that text allows it. Weekdays as for griha pravesh. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| V10 | Kitchen in the north-east | Neutral: Mayamata 27.100 accepts it, Brihat Samhita prefers the south-east. | Vastu expert. |
| V11 | Rooms without a source | No rule for staircase, overhead tank, living room, study, guest room, parking or balcony; the app says it has no classical rule for them. | Owner to say if `modern` rules are wanted (flag `vastu_modern`). |
| V12 | Caste, gender and class statements in the sources | Left out: directions, colours and smells by caste, and statements about women. The lamp test is described without a result for the same reason. | Owner to confirm. |
| V13 | Corner squares on the 81 grid | A side has nine squares but eight named places; each corner square belongs to the side it starts (E1, S1, W1, N1). | - |
| V14 | Reference rules | 37 rules have `when: null` (muhurta, Ayadi, building order, surroundings): shown in guides, never evaluated on a plan. | Engine agent. |
| V15 | Vastu map tiles | Off. Commercial satellite tiles need an agreement and a key. | Owner, if wanted. |
| V16 | Vastu and the law | Maharashtra Act 2013 s.12(7) exempts advice on vastushastra; fear, miracles and health claims stay forbidden. | Lawyer to confirm. |
| V17 | Bhoomi puja and door fixing in an adhik month | Left out (the engine already leaves adhik months out of marriage and house entry). The Vastu data does not say. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| V18 | Vastu plan geometry thresholds | A room is "in" a square when it covers a tenth of it; cut and extended corners by the half-of-a-side method (RESEARCH V10); the grid follows the cardinal directions, not the walls. | Vastu expert. |
| V19 | Buying the Vastu report | The server side is wired (`POST /vastu/properties/{id}/report/orders`, the `vastu` row of `config/reports.yaml`). No price is set and the flag `vastu_report` stays off; the app screen is not built. | Owner: price (and store product ids for Android and iOS). |
| V20 | Door S6 (Gandharva) band | Neutral. BS 53.73 and SS 39.64 name an ill result, SS 39.60 lists it among the best; the "oldest primary text decides" rule would make it needs attention. | Vastu expert to confirm neutral. |
| V21 | First stone: stars and season | SS 35.1-3 is the verified list and Pushya is added; the other stars stay from the published list (`verified: false`). SS 35 wants the Sun's northern course, SS 26 allows Shravana and Margashirsha: the app keeps the SS 26 months. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| V22 | Extended corners | BS 53.116-117 (Sanskrit 52.114-115, checked on GRETIL) is about enlarging a house: growth on one side is called a fault, east or north if it must be, and an unwelcome result is named for all four sides. So every extended corner needs attention. A projecting corner is our mapping of "enlarging". | Sanskrit scholar or Vastu expert. |
| V23 | Doors near a diagonal | No pada within 5 degrees of NE, SE, SW or NW; the user is asked to measure again. A house that truly faces a corner direction therefore gets no entrance result. | Vastu expert: threshold, or a method for corner-facing houses. |
| V24 | Ayadi: length and breadth | Length means the longer side; the app warns when it is shorter and computes as given. | Vastu expert. |
| V25 | Consent for properties | The same storage consent as for saved kundlis; withdrawing it with erasure removes the properties too. | Lawyer, if a separate notice is wanted. |

Answers found by web research: `docs/RESEARCH_ANSWERS.md`; Vastu: `docs/RESEARCH.md`.

## PROMPT 10: question map and practices (`docs/narrator/`)

| # | Question | Default applied | Why |
|---|---|---|---|
| B190 | Verdict thresholds, window score, 5-year horizon and 45-day minimum in QUESTION_MAP 0 | As written there, all settings. | No text gives numbers; astrologer to review. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B191 | Rules marked secondary (D4 property, 9th/12th/Rahu for travel, land and trade karakas) | Used, marked secondary in the astrologer view. | Not found in BPHS or Phaladeepika passages checked. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B192 | Show the gemstone information line? | Off (`remedy_gem_info`). | B8 allows information; KUNDLI_RULES section 3 discourages gemstones. |
| B193 | KUNDLI_RULES section 3 and WRITING_BRIEF forbid rituals; B8 asks for mantra, daan, fasting | Allow them only in the practices section, optional, with the fixed footer; update both texts with the code change. | Owner's later order (PROMPT 10). |
| B194 | Native review of mantra names, stotra choice and grain names in mr/hi | Unverified flag until reviewed. | Needs an astrologer and native reader. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B195 | BPHS names some stotras only inside fear-laden verses (Mrityunjaya for Saturn) | Name the practice only, never the context. | No-fear rules. |
| B196 | Career field lists modernise Phaladeepika 5 and drop its unsavoury items | As listed in QUESTION_MAP 1. | Wording is ours; astrologer to confirm. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
## Part B computations (PROMPT 10; settings in `config/report_b.yaml`)

| No. | Question | Default taken | To confirm |
|---|---|---|---|
| B170 | Paya method | By the Moon's house from the lagna; not shown without a birth time. | Astrologer: keep, use the nakshatra method, or drop. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B171 | Mangal dosha houses, references, cancellations | 1,2,4,7,8,12 from lagna, Moon and Venus; all eight cancellations; all afflicted references must be cancelled for "present with cancellation". | Settled from books and web on 2027-01-01, no astrologer: kept, the houses and cancellations; the wrong comment on regional practice is corrected (RESEARCH_ANSWERS_BOOKS.md). |
| B172 | Kalsarpa definition | By degree, both directions; partial = exactly one planet outside. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B173 | Yoga strength weights | +/-1 or 2 per factor, mean over the yoga's planets; strong from 2.0, weak below 0. Dasha "in life" = Mahadasha within ages 0-80. Nodes and yoga members do not count as aspecting. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B174 | Extra yogas | Adhi needs all three benefics in 6/7/8 from the Moon; added ids are not in `chart.yogas` until names and texts exist. | Astrologer; narrator owner. Settled from books and web on 2027-01-01, no astrologer: kept, the rule; its citation is now BPHS 37.5 (RESEARCH_ANSWERS_BOOKS.md). |
| B175 | Birth-time doubt | 5 minutes (15 for "approximate"); dasha shift noted from 30 days; near sunrise/sunset 20 minutes; lagna edge 1 degree. | Owner. |
| B176 | No sunrise on the day (very high latitude) | Weekday of the civil date, marked `civil_no_sunrise`. Births are limited to 66.5 degrees. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B177 | Without a birth time, the dasha table | Not shown at all (start dates could be years out). | Owner. |

## Part A fixes A1-A7 (PROMPT 10)

| No. | Question | Default taken | To confirm |
|---|---|---|---|
| B200 | Tone of a month and of a window | One timeline for the whole report (`backend/findings/windows.py`): the Antardasha's tone, split where Sade Sati or Ashtama Shani runs. The month plan no longer takes its tone from the Pratyantar lord (it still names it and gives its advice), so neighbouring months are more often alike. The old "more than half under Saturn" rule is gone: the Saturn stretch itself is "prepare". | Astrologer: should the Pratyantar lord move the tone? If so it goes into `tone_timeline`, never into one section. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B201 | Dates of a window | A window shows the real start of the period it comes from, even when that is in the past, and its real end; "continues" when the end is past what the section looks at (5 years for windows, 10 for dasha tables). | Owner. |
| B202 | "When / this year" answers | They say whether a favourable window falls in the asked time and point to the one printed list, instead of printing a second, cut list. | Owner. |
| B203 | Windows without a birth time | Whole calendar months in which Jupiter's transit touches the houses, looked back three years for the real start. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B204 | Levels in Yogini and Char dasha | The app names their rows महादशा / अंतर्दशा like Vimshottari. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
## Narrator rewrite (change order 10, A8-A10)

| # | Question | Provisional default | Who / when |
|---|---|---|---|
| B210 | Should a question's favourable window also follow the report's tone timeline? QUESTION_MAP 0.2 does not say so. | Yes (favourable only in `support`, care only in `prepare`), so that no two parts of a report contradict each other. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B211 | Questions of different types often print the same dates. | Printed with the sentence that the same periods support both; the factor sets stay as the map has them. | Astrologer: should a type's windows be narrowed further? Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B212 | The minimum word counts per section (change orders 3 and 4) conflict with A10's limits. | A10 wins; the minimums were lowered (`MIN_WORDS` in composer.py). | Owner. |
| B213 | Library sentences with a lifestyle tip under a factor that is not about health (306): delete or rewrite? | Kept in the yaml, marked `removed` and never printed; listed in `content/interpretations/CHANGELOG.md`. | Content writer. |
| B214 | The divisional chart of a type when no condition on it is true. | One descriptive sentence on the first primary lord; no effect on the verdict. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B215 | Topic tags come from a word rule over the three languages, not from a person; a sentence with no subject word is "general" and may stand in any section. | As is. Misfiled sentences go into `OVERRIDES` in `tools/tag_library.py`. | Content reviewer. |
| B216 | Section length is a setting: `REPORT_BODY_SENTENCES` (2..5, default 5) between the opening and the step; `REPORT_QUALITY_MIN` (default 90) is the CI threshold. | As named. | Owner. |

## Own kundli upload (module upload)

| # | Question | Default applied | Why |
|---|---|---|---|
| U1 | Read photos (and scanned PDFs) automatically with an AI model later? | No. The person types the details. | It would send the picture, with name and birth details, to an outside service: it needs a separate consent, a privacy notice change, an API key and a budget. Owner to decide. |
| U2 | Should the privacy notice name uploaded files? | Yes: the in-app notice and the public privacy page say so (to be reviewed by a lawyer); the consent version is still 1, as nothing is launched. | Lawyer: whether a new consent version is needed. |
| U3 | May guests upload? | Yes, like making a kundli; their files expire after the guest retention days. | Sign-in is not needed for any free kundli. |
| U4 | How long are uploaded files kept for accounts? | Until the person deletes them or the account. | No period was given. |
| U5 | Which karma details does a kundli made from an upload use? | Activity "other", default hours, no questions. | The upload flow asks only for birth details; the ordinary form remains for a fuller report. |
| U6 | Signs-only reading: aspects, strength of houses (Sarvashtakavarga)? | Left out, although both need only signs. | The request lists lagna, houses, dignity, lords and sign-only yogas. |
| U8 | Run the file reader under its own system user or a system-call filter? | No: a separate process with no environment and CPU, memory and time limits, under the same user as the API. | A flaw in the PDF or image library would otherwise reach what the API can reach. Owner, at deployment. |
| U7 | Combustion needs degrees | Not considered in a signs-only reading, so a yoga that combustion would cancel is reported. | It cannot be known from signs. |

## PROMPT 10 Part B presentation (`backend/narrator/partb_section.py`, `partb_phrases.yaml`)

| # | Question | Default used | Why / who decides |
|---|---|---|---|
| B220 | Are the new sections free or paid? The change order does not split them. | Free: they are part of the chart section, which every report carries (free and paid). Nothing new is sold. | Owner. |
| B221 | The Vastu module defines no rule that takes a direction from the birth chart. What does B10 show? | Two sentences and a link to the Vastu section, saying that no direction is suggested from the chart. | Owner / Vastu reviewer. |
| B222 | B2 "3 strengths": which? | The three houses with the highest score in the house table of the same report, taking a house the table marks as needing effort only when no other is left. | Owner. |
| B223 | B2 "3 actions": which? | One short action for each of the two areas with the lowest house score (three when there is no birth-time doubt), then "check your birth time" when B7 asks. | Owner. |
| B224 | "Astrologer view shows the chosen school" (Part B): there is no astrologer screen for a kundli. | Settings stay in `config/report_b.yaml`; not shown to anyone. | Owner: which screen? |
| B225 | Antardashas of the current and next Mahadasha that ended before birth | Listed, marked "ended before birth". | Owner. |
| B226 | B7 "lower the confidence" | The B7 note names the parts; the basis line of the affected area sections says the birth time is still to be confirmed. | Owner. |
| B227 | Stored reports made before Part B | They open and print without the new sections; they are not rewritten. | Owner. |
| B228 | Practice table of REMEDIES.md: blood donation (Mars) and "quiet time before sleep" (Moon) are lifestyle or health advice | Left out; Moon's routine reads "a few quiet moments in the evening". Saturn's hymn is printed as Mahamrityunjaya mantra, name only. Rahu shares Saturn's weekday; the fasting line is then printed once. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B229 | Practices without a birth time | No dasha lords and no strength can be known, so the block is left out. | Owner. |
| B230 | Glossary | One fixed list of all terms in every report, not only the terms a given report uses. | Owner. |
| B231 | B8 and KUNDLI_RULES section 3 (B193) | Reconciled in text: practices only in that block. Gem information stays off (B192). | Done; owner to confirm. |
| B232 | Native review of `partb_phrases.yaml` (mr, hi) | Unreviewed. | Native reader and astrologer. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B233 | A favourable window shows its period's real start (B201), so the summary can print a start years back ("running"). | Kept, for one rule across the report; the summary words a begun window as already under way, never as the next one. | Owner. |
| B234 | A yoga rated weak (B6) also stands behind sentences of the area sections. | Those sentences use the weak (modest) wording of the library and are not told first. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B240 | S7 weights: what are the right point values and strong / mild limits? | Defaults in `config/depth.yaml` (order of dignities and avastha shares from BPHS; points and limits are our own; over the regression set about 25% strong, 37% moderate, 38% mild). | Replaced by change order 12 C (B390-B391). |
| B241 | Pratyantar rule ids `pd.<a>.<b>`: which two lords? | A rule that names `pd` is matched on (md, ad, pd); one with two lords only is read as (antardasha lord, pratyantar lord), its `ad_*` keys describing the pratyantar lord against the antardasha lord. | Content author / astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B242 | Which Saturn houses from the Moon are Kantaka? | 4, 7, 10 (`kantaka_houses`); the 4th and 8th overlap the Ashtama/Ardhashtama usage of some authors. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B243 | Arudhas of Scorpio and Aquarius houses: stronger of the two lords (Mars/Ketu, Saturn/Rahu, as PyJHora) or the one lord? | One lord, as the report already does (`engine/jaimini.py`). | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B244 | Unknown birth time: apply bhava-lord and from-lagna dasha rules counted from the Moon? | No: facts are shown, lagna-based rules are left out. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B245 | S8 candidate ranking: how much may a few yes/no answers decide? | An aid only: at least 4 answers and a 0.1 score margin before any divisional reading is called available; window ±30 min in 3 min steps, hourly for no time. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |


## PROMPT 11 rule data: bhava lords, nakshatra, Jaimini, avastha

| # | Question | Default used | Why / who decides |
|---|---|---|---|
| B260 | No passage was read for Arudha Lagna, Upapada, A7 and A10 by house, or for Amatyakaraka and Darakaraka by planet. Print them? | Kept, marked `unverified` with no verse; written from house and planet significations. | Astrologer: confirm, correct or switch off. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B261 | BPHS 29 reads the A7 pada from the Arudha Lagna (angle or trine good, 6/8/12 strained), BPHS 30 reads Upapada through benefic and malefic links. The condition vocabulary has neither. | Records are by house from the lagna only. | Add conditions later if the astrologer wants them. Settled from books and web on 2027-01-01, no astrologer: changed, the 12 records of A7 by house from the lagna are removed. The career rules already read A7 from the Arudha Lagna; no further records were added (RESEARCH_ANSWERS_BOOKS.md). |
| B262 | Some classical results are too harsh or social judgements to restate (several marriages, others' spouses, theft, loss of a child, short life). | Restated as a care point about loyalty, honesty or health, or left out; never as a prediction. Karakamsha health and animal results are care points with a practical step. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B263 | Nakshatra results in Brihat Jataka 16 are of the Moon; none found for lagna or Sun. | No lagna or Sun records. Deities follow the BPHS 6.24-26 list; for Purva Ashadha the usual Waters (Apah) is used where the OCR copy reads Varuna. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B264 | Avastha and similar sentences recur in many reports (nine planets, five states), which the 20% interchangeability test would flag. | The five avastha sentences are meant as a legend or to be printed beside the planet's name. | Engine and validator owner. |
| B265 | Native and astrologer review of the Marathi and Hindi rule texts | Unreviewed. | Native reader and astrologer. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B280 | Alternative (OR) conditions of one antardasha result are separate records with the same text and action. | The report prints an identical sentence once. | `when` can only AND its keys. |
| B281 | BPHS ch. 61 gives pratyantar results by antardasha and pratyantar lord, not by mahadasha. | `pratyantar.yaml` uses `when: {ad, pd}`, ids `pd.<ad>.<pd>`. | Source. |
| B282 | Conditions the vocabulary cannot express (link with a 6th/8th lord, navamsha dignity, mulatrikona, company of a debilitated planet, Rahu in named signs, place from the Moon, positional strength). | Left out or approximated by the nearest key. | Extend the vocabulary if an astrologer wants them. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B283 | The text ties 2nd/7th lordship in nearly every pair to grave harm. | Worded as rest and medical check-up care points; no death, no remedy. | Owner: confirm, or show these only in the astrologer view. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B284 | Wording of `antardasha.yaml` and `pratyantar.yaml` (mr, hi, en), including concrete cautions such as theft or injury. | Unreviewed. | Native reader and astrologer. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |

## Change order 11: report sections, S9 and S10

| ID | Question | Provisional default | Needed from |
|---|---|---|---|
| B300 | Sentences chosen by the form's work, hours and habit answers are the same for any two people who answer alike. The test uses one person for all 50 charts. | Left out of the score and counted apart (at most 5 per language, "with form-input"). | Owner: confirm. |
| B301 | What the interchangeability score leaves out: headings, glossary, house, vastu, remedy and panchang reference blocks, basis lines, the closing, the birth-time note, three fixed cautions and two notes on how to read the page. | As listed in `tools/interchangeability.py`. | Owner: confirm. |
| B302 | Most of the drop (44-46% before, 0% after) comes from leading a sentence with the placement it rests on. With the lead stripped, 31-34% of a report's sentences are still shared with more than 20% of charts (130-145 distinct sentences per language), mostly Antardasha actions and themes, area actions and month lines. | Kept; the "bare" figure is printed by the tool and not enforced. | Astrologer: is a placement lead enough, or should these texts be written per placement? Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B303 | The S9 answer paragraphs are outside the ten-type specificity check (A8) and the sentence cap per section (A10). | Excluded, like basis lines. | Owner. |
| B304 | The care texts were softened where they named theft, injury, chest, blood sugar, snakes and other concrete risks. The new mr/hi phrases of the report sections are also unreviewed. | Softened wording in use. | Native reader and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B305 | The astrologer view is the consultation workspace; it shows each planet's strength factors and weights. Condition and rule ids are not shown in the app. | Ids only in `docs/review/samples_specific/`. | Owner. |
| B306 | The depth sections make a report much longer (all Antardasha rows, pratyantar rows, ten years). Free and paid see them as they see Part B. | No cut. | Owner: which of these are paid? |
| B307 | With an unknown birth time, Antardasha and pratyantar readings and the dasha column of the ten years are left out. | Left out. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B308 | S8 sentences and screens are not covered by these checks (built separately). | Check after merge. | Coordinator. |
## PROMPT 11 S8: past-period verification

| # | Question | Default used | Why / who decides |
|---|---|---|---|
| B320 | May an astrologer answer the past-period questions for the person? | Owner of the report only; an astrologer fills it in with the person on the person's screen. | Owner: decide whether a consultation may share this screen. |
| B321 | Are answers carried over when a new report is made for the same birth details? | No: they belong to one report and are deleted with it. | Owner. |
| B322 | When is the ranking of birth times shown? | From the first answer, with a note asking for at least `past.min_answers`; the five best times; divisional readings only from the minimum on. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B323 | The list may hold a period that began shortly before age 5 (it runs into age 5). | Kept, shown with its starting age; under 18 the marriage, children and career words are replaced by childhood ones. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B324 | Wording of the questions per house and marker (mr, hi, en) and the added privacy-notice sentence. | Unreviewed. | Native reader, astrologer and legal reviewer. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |

### Change order 11: independent review

| # | Question | Default taken | Who |
|---|---|---|---|
| B340 | The classical Antardasha reading and the month/year plan weigh a period differently and could say opposite things. | Where one says "favourable" and the other "prepare" (or "needs care" against "favourable time"), the Antardasha and pratyantar rows read "mixed". | Astrologer: should one reading drive both? Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B341 | In "Planets now" the lead "Jupiter, now in your house of ...:" opens most sentences of a paragraph, and short report areas repeat "With <planet> in the <house>:"; some leads (question answers) name a lord that the sentence itself does not speak of. It reads repetitively. | Kept: without the leads about a third of a report's sentences are shared with more than 20% of charts (B302). | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B342 | Under a strict reading the interchangeability score counts only the specific lead: with the lead stripped it is 31-34% per report, far above the 20% limit per sentence. With the leads, counting everything except reference blocks, sign-off and basis lines, the only shared sentences are cautions, the table legend and form-input lines. | Enforced on whole sentences only. | Owner: is this enough, or must these texts be written per placement? |
| B343 | With Scorpio and Aquarius the arudha padas use Mars and Saturn only; PyJHora picks the stronger of the co-lords (Ketu, Rahu), so A1, A10 or Upapada can differ. | Single classical lords. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B380 | None of the 64 Jaimini results (Arudha Lagna, Upapada, A7, A10 by house; Amatyakaraka and Darakaraka by planet) is in the BPHS text checked. Verify them in another text (Jaimini Sutras with commentary) or drop them? | Kept as `unverified`: only in the astrologer's consultation view, never in a customer report or answer. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B381 | Eight of them can never match: a pada cannot fall in its own house or the 7th from it (BPHS 29.4-5), so arudha_house 1 and 7, upapada_house 12 and 6, a7_house 7 and 1, a10_house 10 and 4. Keep the records? | Kept, unused. | Owner. |
| B382 | The read karakamsha sign rules soften the source (33.2-8): Gemini "small irritations" for itch, Leo "wild animals" for tiger, Virgo "weight gain" for corpulence. Acceptable paraphrase? | Kept; guidance stays within the source. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B390 | Strength (change order 12 C): BPHS gives the measures but no relative weights. | `strength.weights` in `config/depth.yaml`: Shadbala 2, Vimshopaka 2, Ishta 1, avastha 1, combust 2, aspects 1; house type, Ashtakavarga and Dasha-in-lifetime points kept. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B391 | Where are the strong, mild and care limits? | strong 3.0, mild 0.4, care 0.25: chosen to keep the earlier shares of verdicts over the regression set. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B392 | Which Vimshopaka scheme? | Sixteen divisions (`vimshopaka_scheme`); D60 makes it sensitive to a wrong birth time of the Moon. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B393 | Ishta phala: half the sum (text as read) or the geometric mean of later books? | Half the sum, BPHS 28.6. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B394 | Aspects are counted again beside Shadbala's Drik bala, and the nodes cast no graded drishti. Is that wanted? | Yes: conjunctions are not in Shadbala; ch. 26-27 give drishti values for the seven only. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |

### Change order 12: narrator, repetition score and review pack

| # | Question | Default taken | Who |
|---|---|---|---|
| B370 | Limit for the stripped repetition score. | 15% (`interchangeability.max_stripped`, config/depth.yaml). On 50 charts: before (main) mr 63.2%, hi 64.3%, en 63.3%; after mr 11.9%, hi 13.9%, en 13.0%. Hindi is close to the limit. | Owner. |
| B371 | What the score counts. | Every reading sentence, and table cells with a full stop or six words or more beside names, numbers and brackets. Not counted: headings, fixed cautions and table legends, basis lines, sign-off, reference blocks. Facts that moved into tables as short cells (dates, places, period names) are therefore not counted. | Owner. |
| B372 | The raw score rose (mr 0.3% to 1.2%, hi 0.4% to 3.1%, en 0.3% to 1.7%). | Accepted: before, the chart facts inside each sentence made it look different; now they sit in brackets after a meaning that must itself differ. | Owner. |
| B373 | Part of the fall comes from several phrasings of the same fact chosen per chart (backend/narrator/variants.yaml), not from more chart-specific content. | Kept; the phrasings are in the language review pack. | Owner, native reader. |
| B374 | The rule "no reason in brackets after a sentence" (change orders 10 and 11) conflicts with the owner's plain-language rule. | Meaning first, reason in brackets; the A10 score no longer marks brackets down. | Owner. |
| B375 | Library strengths are strong and mild; the engine rates strong, moderate and weak. | strong reads `.strong`; moderate reads `.mild`; weak keeps the earlier modest wording. Parivartana dainya (a hard exchange) and a cancelled yoga keep their own text. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B376 | Guidance actions with a sleep, exercise, phone or meditation tip. | Not printed outside health and lifestyle. | Owner. |
| B377 | The privacy sentence about stored past-period answers is out of the live notice until a lawyer clears it, but the app still collects the answers. | Feature left on; question put to the lawyer (docs/legal/LAWYER_REVIEW.md). | Owner, lawyer: decide before launch. |
| B378 | A focus planet in "Planets now" is one paragraph; how short may it be? | At least 20 words; the other planets and the key dates are tables. | Owner. |
| B383 | The 12-14% score depends on what counts. How strict should the limit be? | Limit kept on the score as defined (B370, B371). Stricter counts on the same 50 charts: each ";" part on its own, mr 27.7%, hi 29.8%, en 29.5% (printed by the tool, not limited; was about 73-75% on main); every block, basis line, fixed note and table cell of two words or more, about 73-74% (was about 83%). So much of the fall comes from table cells and joined clauses, not from new sentences. | Owner. |
| B440 | Career verdict: BPHS gives no scoring of rules against strength. How to combine them? | Domain score = mean of house and karaka strength (the shared strength function) plus 2 x lean of the met rules; limits in `config/career.yaml` set from the regression spread; capped below strong by any weight-3 weakening. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B441 | Functional nature: BPHS ch. 34 also lists each lagna separately. | General method only: kendra+trikona yogakaraka; 1/5/9 good; 3/6/8/11 adverse; 2/7 maraka. | Astrologer: per-lagna lists. Settled from books and web on 2027-01-01, no astrologer: changed, Mars for Leo and Saturn for Libra are yogakarakas, and the maraka lists of Libra and Scorpio are filled. The optional Virgo note was not taken (RESEARCH_ANSWERS_BOOKS.md). |
| B442 | Bhava damage limits: which SAV is low, and how heavy is each cause? | SAV under 25; weights sav 2, weak avastha 1, unaspecting lord with malefic 2, defeated lord 3. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B443 | D1 exalted and D9 debilitated (and the reverse) in a dasha: no verse read in this work. | An antardasha of such a lord is never wholly favourable (or wholly adverse in the reverse case); a text record adds its own rule. | Settled from books and web on 2027-01-01, no astrologer: changed, the cap stays and now cites Jataka Parijata 6.35; no new records were added (RESEARCH_ANSWERS_BOOKS.md). |
| B444 | Penury and trade yogas beyond the existing list: verses not read. | Structural checks marked `verified: false`, not counted, not for customers. | Rule records with read verses replace them. |
| B445 | Farming has no house domain in the rule schema. | Ranked from house 4, Moon, Mars, Saturn less 1.5, plus 0.5 for each of up to two livelihood or trade records naming farming or cattle; last when none does. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B446 | When does the results phase start? | First favourable antardasha linked to 7, 10 or 11, not before 12 months; with 5 or more years of experience, no minimum. | Owner. |
| B447 | Two readings of the karakamsha tenth (D9 or D1): which does the report print? | D9; both are stored. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B448 | How far ahead are antardashas and windows judged? | 10 years from the report date. | Owner. |

### Change order 13: BPHS career and trade rules

| # | Question | Default taken | Who |
|---|---|---|---|
| B400 | BPHS 11 does not put service or employment under the 6th house. | `houses.service` is 6 with status `unverified`; it needs another text (C1 list). | Engine agent and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B401 | Karakamsha houses: the BPHS rules are recorded on the navamsa (`karakamsha_d9`); the text does not name the chart. | Report uses D9; D1 stored beside it (C2.4). | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B402 | No BPHS rule read for a planet exalted in D1 and debilitated in D9 (C2.8). | Flag it; apply a dasha rule only if another text gives one. | Settled from books and web on 2027-01-01, no astrologer: changed, the cap stays and now cites Jataka Parijata 6.35; no new records were added (RESEARCH_ANSWERS_BOOKS.md). |
| B403 | The English BPHS used is under copyright and reached through an unlicensed upload. | Only own-words paraphrases and verse numbers are stored. | Owner and lawyer. |
| B404 | Many verses speak of kings, elephants and royal favour. | Paraphrased as authorities, official work, high position; Ketu's "elephants" kept at weight 1. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B405 | OCR damage: ch. 24 v.124 is printed "12.", and some verse ranges are half verses. | Cited by their position in the sequence. | Astrologer to spot-check. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B420 | None of the English translations used for the career rules is confirmed public domain or openly licensed. Keep them? | Kept: own-words paraphrases and verse citations only, no text stored (docs/sources/career/TEXTS.md). | Owner, lawyer. |
| B421 | The texts state conditions the contract's `when` vocabulary lacked. Extend it? | Added keys, listed in docs/modules/career.md; a key the engine does not support must count as not met. | Engine work. |
| B422 | Verse numbers come from OCR copies (Hora Sara inferred from verse markers). | Recorded as read; to be checked against a printed copy. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B423 | Old occupations (cattle, horses, arms, carrying loads) need a modern reading. | Kept close to the text; no modern job titles added. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B424 | The same rule appears in several texts (navamsa-lord trades). Count each, or once per idea? | One record per text; the verdict layer should not add weight for repeats of one clause. | Engine work, astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B449 | `trimurti` (BPHS ch. 36) is named by a record without the places; `house_karaka` and `ashtakavarga_planet` are reference only. | Never met; no places filled in from memory. | Rules data: give the places. |
| B450 | Transit records (`transit`, `bav_high`, `bav_low`) are not judged. | Never met; the transit tables already print the bindus. | Owner. |
| B451 | BPHS ch. 11 general bhava records list five houses; planet-state records hold for nearly every chart. | Ch. 11 read per domain house; planet-state records are notes only. About a dozen records still match most charts (11.04-11.09, 31.06, 29.06, 40.04), so domain verdicts often show both sides. | Astrologer: narrow or reweight them. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B452 | `benefics_in` / `benefics_only_in`: "benefics in houses" means all of them or any? | All natural benefics (malefics) sit in the listed houses. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |

## Change order 13: narrator, report and calculator (`backend/narrator/career_section.py`)

| id | Question | Provisional default | Who decides |
|---|---|---|---|
| B460 | How much of each domain's rules does the report print? | Up to three rules for and three against, every weight-3 rule always, then the verse record; records that list four or more houses come last; the table gives the full counts. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B461 | Which questions get the engine's work answer? | Questions of the career, job change, business and trade kinds, plus a comparison when the text names at least two of job, business, farming, trade. Trading words turn a question into a trade question. | Owner. |
| B462 | A work question without a birth time. | No career block and no ranking; the answer says the birth time is needed. | Owner. |
| B463 | How does the existing question section stay within its length limit with both sides shown? | For work answers the general care window is left out (the Antardasha line carries it) and a window already printed for an earlier question is not repeated. | Owner. |
| B464 | A hedged option seller asks about trading. | Hedging is taken as the method in use; the answer covers suitability, timing, scale and keeping gains, and never says whether to hedge or what to trade. | Owner and lawyer. |
| B465 | A rule text names a gem among livelihood fields. | That field name is left out of the report, because the report names no gems. | Owner. |
| B466 | When is the retention advice shown? | Only when the engine flags a weak 2nd with a strong 11th: a fixed share of profits to separate long-term assets, no product named. | Owner. |
| B467 | Income calculator: limits and storage. | Up to 120 months and 12 own-return periods, returns between -100% and +100% a month, starts in the current month (the API takes 1900 to 2200; a period must end after it starts), nothing is stored, no login. Amounts are shown in whole units. | Owner. |
| B468 | Old stored reports and the new blocks. | They are not rebuilt; they open as before without the career blocks. | Owner. |

## Change order 13: independent review

| id | Question | Provisional default | Who decides |
|---|---|---|---|
| B470 | The report blocks do not print the 7th house sign, lord, occupants, SAV or the trade karaka's state as such (C2.3), and the ranking table has no reasons column (C3.3). | They act through the rules; both sides per area are in the weighing block and the comparison answer names reasons. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B471 | Yogas (C2.10) are computed with formed, partly or not, but no yoga moves a domain verdict except through a rule record. | Unchanged: only read rule records and house and karaka strength count. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B472 | Partly met claims (C3.4): the report prints at most one, for trade and job, and the answers none. | Partly met claims are never counted or printed as met. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B473 | Business answers also print the older dated windows of the question type, which carry the running Antardasha's reading but not one for every date in them (C3.7). | Kept; the phase and window tables under the answer give the Antardasha of each date. | Owner. |
| B474 | C3.5 speaks of experience and results; the form asks only for years of experience. | 5 years or more shortens the preparation stage (config/career.yaml). | Owner. |
| B475 | Size advice when the Antardasha is favourable but the trade verdict is weak. | Hold the size. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |

## Change order 14: strength, friendships, ashtakavarga

| id | Question | Provisional default | Who decides |
|---|---|---|---|
| B480 | Bhava drishti bala (ch. 27 v. 29): "add that Grah's Drik Bal also" for Jupiter and Mercury. | A quarter of the other aspects (benefic plus, malefic minus) and the whole of Jupiter's and Mercury's (B.V. Raman). | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B481 | Bhava dig bala: Cancer cusps. The text measures Cancer with Scorpio from the lagna; common software counts Cancer as watery (from the 10th). Which half of Capricorn and Sagittarius. | The text as read: Cancer from the lagna; halves at 15 degrees. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B482 | Bhava bala v. 30-31: occupants and rising signs. | Occupants by Sripati bhava; "dual signs" (Gemini, Virgo, Sagittarius, Pisces) for twilight, twilight being 24 minutes either side of sunrise or sunset. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B483 | Sputa drishti special aspects: ch. 26 v. 9-12 as translated differs from the Shadbala function already in use (for example Saturn between 60 and 90 degrees). | The existing function is reused unchanged, so tables and Shadbala agree. | Settled from books and web on 2027-01-01, no astrologer: kept, the function; its source label is Raman's visesha drishti (RESEARCH_ANSWERS_BOOKS.md). |
| B484 | Ekadhipatya (ch. 68): one sign occupied, the empty one larger; do Rahu and Ketu occupy. | The empty sign keeps the excess (as printed; PyJHora copies the occupied number). Only the seven planets occupy. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B485 | Rasimana of Virgo and Capricorn: the chapter's prose and chart disagree. | The chart: Virgo 6, Capricorn 5 (PyJHora's default uses 5 for Virgo). | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B486 | Lagna's own ashtakavarga (ch. 67 v. 1 includes it in the reductions). | Not computed; the engine has the seven planets' BAV only. | Owner. |
| B487 | SAV bands: ch. 72 says "more than 30"; the existing report counts 30 as strong. | The existing limits (30 or more, 25-29, below 25). | Owner. |
| B488 | Jagradadi (ch. 45 v. 5): friendship used. | Natural relationship, the dignity the engine already gives. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B489 | Verse numbers of chapters 27, 28, 45 and 72 follow the online Santhanam-numbered text; other editions number them differently. | Cited as read there. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
## Change order 14: Sade Sati, transits, Varshaphal, KP, Lal Kitab, birth factors

| id | Question | Provisional default | Who decides |
|---|---|---|---|
| B500 | KP ayanamsa, node and house method. | The engine's "kp" value (within 1 arcsecond of the Swiss Ephemeris "Krishnamurti" mode); Placidus; mean or true node as the chart is set; no 249-number horary input. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B501 | KP significators of Rahu and Ketu (they act for their sign lord and joined planets). | Nodes are given the same four levels as other planets; no agency rule is added. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B502 | Ruling planets: time and place; sub lords included? | Local noon of the report date at the birth place unless `report_time` / `report_place` are set; day, Moon sign and star, lagna sign and star lords only. | Owner: should the app send the viewing time? |
| B503 | Gochara vedha: do Rahu and Ketu obstruct or suffer vedha? | They obstruct as any planet; they have no vedha places of their own (Phaladeepika 26.2 gives only their favourable places). Favourable places for all planets are judged from the Moon. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B504 | Tajika muntha and year lord results. | Muntha helps in houses 1, 2, 3, 5, 9, 10, 11 and asks preparation in 4, 6, 7, 8, 12; written from memory of Tajika Neelakanthi, verse numbers not checked. | Settled from books and web on 2027-01-01, no astrologer: changed, the strongest claimant is lord of the year when none aspects the lagna (RESEARCH_ANSWERS_BOOKS.md). |
| B505 | Lal Kitab: pakka ghar table, sleeping planets and houses, rin conditions, varshphal year chart. | Pakka ghar as commonly published, not checked; the others are not computed. The section stays hidden. | Owner input: source pages (edition and page), placed in the folder named by `LALKITAB_SOURCE_DIR`. |
| B506 | Birth factors of BPHS 85-94: Sankranti window, eclipse visibility, Tithi Kshaya, Krishna Chaturdashi parts. | Sankranti: the Sun changes sign on the local birth date. Eclipse: the discs or the shadow overlap at the birth moment, anywhere on Earth. Kshaya: the birth tithi holds no sunrise. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B507 | Birth factors not judged: parents' or siblings' nakshatra, sibling order, delivery, Yamaghant, Dagdha yoga, Pata; BPHS 94.10-13 (effects on in-laws by the bride's or groom's nakshatra). | Not computed; the in-law statements are left out as fear wording. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B508 | KP Readers page references. | Rules are our own words with the work named, no page. | Owner. |
| B509 | Ages past the ephemeris (births after about 2045 or before 1853). | The Saturn list stops at the data's edge and the section says so. | No action expected. |
| B520 | P14: BPHS ch.12-23 and ch.9 verses on death, lifespan, illness, loss of spouse or children, and similar are in the source. | No record is written for them (KUNDLI_RULES). Ch.19 (8th house) is about lifespan, so house 8 has no ch.19 record (bhava-lord and planet records still show); houses 6 and 12 carry fewer results. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B521 | P14: detailed rule records paraphrase OCR English translations (archive.org BPHS Santhanam, Saravali Santhanam, Phaladeepika V. S. Sastri); Sanskrit was not checked, and the Marathi/Hindi are new. | Status "read" means the translation was read. | Astrologer and language reviewer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B522 | P14: Phaladeepika ch.8 pages for the Sun in houses 1-7 are unreadable in the scan. | Saravali ch.30 is used for those seven and cited as such. Saravali gives no planet-in-sign results for Rahu and Ketu, so none are written. | Settled from books and web on 2027-01-01, no astrologer: kept, the records; only the stated reason is out of date, since the Phaladeepika verses can be read (RESEARCH_ANSWERS_BOOKS.md). |
| B523 | P14: dasha and birth-condition remedies are given per chapter, not per sub-period, and costly items (idols, cows, gold) are left out. | Kept. | Owner. |
## PROMPT 14: detailed patrika (product, cover, basic, charts, vargas, Jaimini, glossary)

| id | Question | Provisional default | Who decides |
|---|---|---|---|
| B550 | What does the detailed patrika cost? | `price_paise: null` and `paid_reports` is off, so nobody can buy it yet. | Owner. |
| B551 | Ghatak chakra and the "favourable" numbers, days, colours and stones (D1 item 2). | Both left out: the repository has no cited source for either. | Owner or astrologer: give an edition and page. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B552 | Varga significations: the change order says BPHS ch. 6; the Santhanam text gives them in ch. 7 v. 1-8. | Cited as ch. 7 v. 1-8, in our own words ("evil effects" of D30 worded as unfavourable results). | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B553 | Karakamsha and Swamsha can be drawn in more than one way. | Karakamsha = the Atmakaraka's D9 sign taken as lagna over D1 planets; Swamsha = the same lagna over D9 planets; both houses (from D1 and D9 lagna) are stated. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B554 | The sub lord in the planet table: which ayanamsa? | The report's own (Lahiri by default), in Vimshottari proportions; the KP section uses its own setting. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B555 | Editions of the works in the sources list. | BPHS in R. Santhanam's translation; for the others the author only, with each rule's own source line. | Owner: give editions. |
| B556 | Varga charts without a birth time. | Drawn from the Moon's sign in each varga and marked provisional. | Owner. |
| B557 | A rule id that only the new rule library knows, before that library is merged. | The validator lets unknown ids through and logs a warning until `detailed.rules` exists. | Engineering, at merge. |
| B570 | Detailed patrika: the contract does not say whether `points` of a chart block are listed by house or by sign. | By house, the first entry being the lagna's sign (as the existing SAV chart); PDF and app draw them so. | Section builders. |
| B571 | Detailed patrika: names of the order options. | The app sends `chart_style`, `kp`, `lalkitab` at the top level of `POST /reports/orders`. | Route author. |
| B572 | Debilitation is not a flag of the chart data, yet D3.3 asks for its mark. | The renderer and the app derive it from the sign (seventh from exaltation; nodes per BPHS ch.47). | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B573 | Retrograde and combust marks on detailed charts. | Letters in brackets as elsewhere (R)(C); exalted is an up arrow, debilitated a down arrow, unlike the existing report's (+). | Owner. |
| B574 | The PDF contents list has no page numbers (Chromium cannot print the target page). | Clickable entries and PDF bookmarks only. | Owner. |
| B590 | The review pack asks for 10 sample patrikas per language with screenshots, but thirty PDFs would add about 100 MB to the repository. | One PDF per language and reduced desktop and phone screenshots of the top of each section are committed (about 18 MB); `python tools/export_detailed_samples.py --all <folder>` writes all thirty outside the repository. | Owner. |
| B591 | The first full samples were 100 to 104 pages; the change order asks for 55 to 70. | Long tables and dasha results are set in small print (about 8.6 pt in English, 9.6 pt in Marathi and Hindi), in columns where they fit; a sentence that repeats (table caption, closing line, mark key) is printed once. Nothing the change order lists is left out. Full-life samples are 55 to 80 pages. | Owner: say if the small print should be larger (that adds pages). |
| B592 | D1.14 asks for one page per house, which leaves some house pages less than half full. | Kept one page per house; a house with more than five results is set in small print so that it stays on its page. | Owner. |
| B593 | A yoga the engine reports as cancelled (for example Shakata with the Moon in a kendra): partly formed or not formed? | Not formed, with no result text; only a yoga that is present but weak is shown as partly formed. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
## Change order 14: review

| id | Question | Provisional default | Who decides |
|---|---|---|---|
| B600 | D1.9 asks for "met / partly / not met" on a claim. Every sentence listed already applies to the chart, so "Not met" (mr "does not apply") read as if the care results did not apply. | The badge names the lean: Supportive / Both sides / Needs care. The stored status keys are unchanged. | Owner. |
| B601 | Phaladeepika's verses on Venus and Rahu in some houses speak of other partners. | Worded as trust in close relationships, not faithfulness. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B602 | BPHS 84 and the dasha chapters name mantra counts and daan; KUNDLI_RULES section 3 allows these only in the "Positive practices" block, D1.16 asks for them here. | Kept as the change order asks, as optional, with the health caution on fasting. | Owner. |
| B603 | KP ruling planets (see B502): which moment? | The moment the order was made, at the birth place; a document built without an order uses local noon. | Owner. |
| B604 | Placidus cusps are not defined inside the polar circles; births there get clipped cusps, with no note. | Not handled; no listed city is that far north. | Engineering / owner. |
| B605 | Bhava bala totals have no independent oracle (PyJHora counts differently), and the dasha and house rule conditions were not checked verse by verse in this review. | Parts are tested against their definitions. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |

## Change order 14: review samples

| id | Question | Provisional default | Who decides |
|---|---|---|---|
| B610 | D4.4 asks for ten detailed patrikas per language with screenshots of every section. As the product prints them, thirty PDFs are about 110 MB and 1,080 screenshots several tens of MB more. | All thirty PDFs are committed without the accessibility tag tree (bookmarks and contents links kept) and with Inter cut into static weights, so their Latin text is not Type 3 (about 23 MB). WebP screenshots of every section, desktop and phone, only for an ordinary birth and one without a birth time in each language (216 files, about 8 MB); the other eight births per language are reviewed from their PDFs. | Owner. |
| B611 | The product's own detailed PDF is 3-4 MB, mostly the tag tree, and embeds Inter (a variable font) as Type 3 glyphs. | Unchanged: the tags help screen readers. Static Inter weights in the report templates could be a later change. | Engineering / owner. |

## Change order 15: karma-centred guidance

| id | Question | Provisional default | Who decides |
|---|---|---|---|
| B700 | Resilience, track-record and tempering have no weights or limits in the texts. | Our own settings in `config/karma.yaml`, listed in `docs/modules/karma.md`; only a "care" verdict is tempered, and nothing classical is removed. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B701 | No character results were found for the lagna nakshatra, the navamsa signs or the birth panchang (K3A items 2, 7, 9). | Nothing is concluded from them; the panchang values are only stated, and the lagna star is read through its Vimshottari lord's qualities (our own link). | Astrologer: give a text and page. Settled from books and web on 2027-01-01, no astrologer: kept, the verses found are mostly harsh judgements of people; none added (RESEARCH_ANSWERS_BOOKS.md). |
| B702 | Each planet's "risk", "better way" and "quality in daily life" lines in `content/rules_personality/` are our own wording, not classical statements. | Kept, without a source tag. | Astrologer and owner. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B703 | K2.2 asks for an entry per weakening rule id. | One shared guidance entry lists the ids it covers (no wildcards); 193 entries cover about 1,500 ids, and the build fails on any id without one. | Owner: say which factors need their own wording. |
| B704 | Detailed patrika page count with the cards and the nature chapter. | Full-life samples are 68 to 75 pages (59 without a birth time): inside the 50-80 test limit, above the 55-70 target for many births. A guidance entry is printed in full once and short after that. | Owner: accept, or name what to shorten. |
| B705 | The nature chapter repeated the same sentences in every chart (interchangeability 43%, limit 15%). | No limit or exclusion changed: sentences now name the chart's planet, house matter or quality; "nothing was found in the texts" lines were removed; "only a tendency" is printed on the synthesis only. Now 9-11%. | Owner: read the review pack for tone. |
| B706 | Patrika lines that are not rule records (KP, divisional charts, middling bands): weakening factors? | No. The weak readings (`backend/app/detailed/cards.py` `FACTOR_IDS`) get cards; the rest are information. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B707 | The classical Moon-sign, lagna-sign and nakshatra records, the guidance library and all new mr/hi text were written without a native or scholar review. | Shown as they are; review pack in `docs/review/samples/karma_guidance/`. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B708 | Should the existing single-question answer of the assistant shorten cards already printed in the report? | No: it is read on its own, so its cards stay full. | Owner. |
| B709 | Short lines in the report and patrika (K1). | Closed in the PR 33 review: no interpretive item under six words is left in the 305 births (counts.md). Table cells are labels and are counted apart. Technical words inside longer sentences (bindus, moolatrikona) remain. | Astrologer: say which terms need a plain gloss. |
| B710 | In a domain section a factor card's action can repeat the section's own action sentence. | Shown as it is. | Owner. |
| B711 | At 390 px the report HTML is wider than the screen (446 px mr, 629 px en) because of its wide tables. The same widths come from the code before change order 15. | Not changed here. | Owner: a separate change for the report's tables. |
| B712 | When the model rewrites a report section, that section's factor cards are all placed on its first paragraph. | Kept: no card is lost. | Owner, when the model narrator is switched on. |
| B713 | The free-text note about hard times is collected and saved, but no rule reads it and it is not sent to the model. | Kept as an optional field (change order 15, K3.1). | Owner: keep the field, or remove it from the form. |

## Change order 16: subscription updates (step 0 and S1)

| No. | Question | Provisional default | Who answers |
|---|---|---|---|
| B800 | The unpriced `monthly` and `yearly` premium plans from module D are still in `config/billing.yaml`. | Kept beside the six new plans; they are not on sale. | Owner: remove them when the new plans go on sale. |
| B801 | S1.3 sends a Pratyantar change when its lord is lagna or Moon-sign lord, or rules or occupies one of houses 1, 2, 5, 7, 9, 10, 11 or a chosen topic's house. Most lords meet this. | `importance.pd_threshold` 0.3 in `config/updates.yaml`, the rule as written. 0.5 would need rulership, not only occupation. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B802 | No lead time is given for a transit over a natal point (`natal_hit`). | 3 days. | Owner. |
| B803 | What do the new plans give of the older `premium` entitlement? | All three grant it. | Owner. |
| B804 | Meta's starting messaging tier and the free service-reply allowance. | 250 users a day and 1000 replies per number per month, both in `config/updates.yaml`. | Owner: confirm with Meta's current terms. |
| B805 | With an approximate birth time, are the dasha dates still usable? | Yes: the dates are kept, the houses are counted from the Moon and the message says the time is not sure. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B806 | How early is our own pre-debit notice? | 48 hours before the debit (at least 24 are required). | Owner. |


## PROMPT 17: service partners, family services, trust

| # | Question | Provisional default | Who decides |
|---|---|---|---|
| B900 | Is commission taken on samagri and travel, or on dakshina only? | On dakshina only; samagri and travel pass to the purohit in full. | Owner. |
| B901 | How much is the platform service fee on a rite booking? | 0 (`platform_fee_bps` in `config/partners.yaml`) until the owner sets it. | Owner. |
| B902 | What is the late cancellation charge? | 0; free cancellation is shown up to 48 hours before. | Owner. |
| B903 | In which month is shraddha observed when the lunar month repeats (adhika masa)? | In the nija (regular) month, with a note. | Settled from books and web on 2027-01-01, no astrologer: changed, the nija month stays the rule, with Dharmasindhu's two exceptions (RESEARCH_ANSWERS_BOOKS.md). |
| B910 | The public site runs no scripts, forms or cookies. Where is the /join form filled in? | `/join` explains who, what and how; the form itself is in the app (menu "Join as a service partner"), which the page points to. | Owner. |
| B911 | Should a purohit's home-visit radius exclude customers beyond it inside a listed district? | No: the listed districts and talukas decide who is matched; a radius above 0 only means home visits are offered. Distance orders the list. | Owner. |
| B912 | The gazetteer has no list of talukas per district. How is a taluka chosen? | District and state must be in the gazetteer; the taluka is the typed name (empty = whole district). | Owner: a taluka list, if one with a suitable licence is wanted. |
| B913 | Should district pages show partners' photos? | No: the site loads no outside files. Names, experience, rites, prices and checks only. | Owner. |
| B914 | Are the rites of the catalogue, their durations, muhurta rules and dakshina ranges right? | The values of `config/rites.yaml` (review: `docs/review/rites_catalogue.md`). | Owner and a purohit. |
| B915 | Does a purohit need both references submitted before approval? | No: approval needs one positive reference, verified KYC and the agreement; two are asked for in the form. | Owner. |
| B916 | May a self-registered purohit be paid by the gateway, or only by bank transfer? | Bank transfer, through the existing puja partner payouts, once finance has verified the account. | Owner. |
| B930 | What share of the late cancellation charge does the purohit get? | The charge is their earning, less their commission. A partner or platform cancellation after acceptance refunds everything and adds the same charge to the customer's wallet as promotional credit. | Owner. |
| B931 | A home visit the customer neither confirms nor disputes: when is it complete? | After `dispute_window_days` from "done"; an accepted home booking nobody marked done goes to staff as disputed. | Owner. |
| B932 | A purohit declines or does not answer: may the next one have another price? | Only one who asks no more than was paid; the difference is refunded. No such purohit: full refund. | Owner. |
| B933 | Which GST rate and SAC apply to the platform service fee? | The store's puja rate and SAC (`STORE_TAX_RATE_BPS`, `PUJA_SAC_CODE`). Dakshina, samagri and travel are on the invoice total without tax. | CA. |
| B934 | Does the ₹5 lakh TDS threshold count astrologer and purohit payouts together? | Yes, both kinds of one individual in April-March. A bank payout without a PAN is taxed at 5% from the first rupee. Partners staff add (temples) keep the flat rate. | CA. |
| B935 | Does an intro session that billed nothing use up the customer's one intro? | No. One that billed anything does. | Owner. |
| B936 | Video proof size. | The upload limit of the other image uploads (about 8 MB); photos and short clips. Longer video needs streaming upload. | Owner. |
| B937 | May the customer's existing recharge lots pay for an AI-answered chat? | Only lots that may buy digital goods (Play, or trusted web); never `session_credit`, promo or app gateway recharges. | Owner with a lawyer. |
| B950 | Which Pitru Paksha day is kept for a death on a Purnima? | Bhadrapada Purnima. | Settled from books and web on 2027-01-01, no astrologer: changed, a Purnima or Chaturdashi death is kept on Sarva Pitru Amavasya, with a note on family custom (RESEARCH_ANSWERS_BOOKS.md). |
| B951 | Which tithi is used when the time of death is not known but the date is? | The tithi at midday, with a note. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B952 | At which time of day is the tithi birthday decided? | The tithi running at sunrise (udaya tithi). | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B953 | Which family reminders count against the PROMPT 16 monthly limit? | Board reminders only; shraddha reminders are always sent (they can be switched off per ancestor or with the category). | Owner. |
| B954 | When does a held message add a strike by itself? | From the second held message on, at most one strike for a session; the first only goes to the moderator. | Owner. |
| B955 | Should the second opinion give practices quoted from the classical texts instead of the guidance library? | The reviewed free practices of the karma guidance library; a citation is given for the factor, not for the practice. | Owner, astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B956 | What does the paid astrologer review of a second opinion cost, and how is it paid? | Price 0, so it is not offered; payment is not built. | Owner. |
| B957 | What should the shraddha rule show when the tithi is in two days' Aparahna? | As `engine/festivals.py` period rules: the day covered longer (the first if equal); both days are listed with a note. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B970 | Should the marketplace use the device location or the profile city as its first area? | Neither yet: the person picks a district; distance is measured from that district. The app has no location permission. | Owner. |
| B971 | On which clock are rite and visit dates and times chosen? | India Standard Time. A payer abroad picks their zone from a short list and sees both clocks. | Owner. |
| B972 | Where does a shared baby-name list open? | `<server origin>/#/names/shared/<token>`: the web app must be served at that origin. | Owner. |
| B973 | How is a taluka chosen? | Typed as text; there is no taluka list yet. | Owner. |
| B974 | Session credit goes through the payment gateway on Android as well as iOS (live sessions with a person). Is that allowed by the store rules? | Built that way behind the owner switch; digital purchases stay on store billing. | Owner, with a lawyer. |

| Id | Question | Provisional default | Who |
|---|---|---|---|
| B990 | The paid astrologer review of a second opinion: who receives it, how is it paid and answered? Not built: there is no queue for an astrologer to answer in, no product to charge and no payout for it, and each needs a decision first (it would be a digital item, so store billing applies on Android and iOS). | Not offered (`available: false`), whatever `second_opinion.review_price_paise` holds. The engine check, its explanations and the free practices work without it. | Owner: price, turnaround, who reviews, and the astrologer's share. |
| B991 | A moderator dismisses the flag of a repeat held message after its automatic strike had already suspended the astrologer. Is the astrologer reinstated on its own? | No: the message is delivered and the strike is taken back; staff reinstate with the existing action. | Owner. |
| B992 | How large may the platform-funded credit be when a purohit cancels late? | At most ₹500 per booking (`credit_cap_paise` in `config/partners.yaml`). | Owner. |
| B993 | The shraddha date test key is our own second calculation (its own code, the same DE440 ephemeris): it is not an independent or printed panchang. | Kept as a regression check only; compare the listed cases with a printed panchang before relying on it. | Owner. |
| B994 | 20 of the 108 nakshatra padas (for example ङ, ण, ठ, ञ) have no name in the list. | The page says that no name is listed for this syllable. Names for these are needed. | Owner input. |
| B995 | Which switch opens the new entry points that had none: intro offer, in-person settings, the rites list, the safety note? | Intro: `area_marketplace`. In-person settings: `partner_signup` or `area_marketplace`. Rites: marketplace or booking. Safety note: `partner_signup`, `purohit_booking` or `area_marketplace`. All stay off. | Owner. |
| B996 | A booking whose time has started: may the customer still cancel? | No. The customer reports a problem (a dispute, decided by staff). Proof uploaded without "done" also goes to dispute, not to an automatic refund. | Owner. |
| B997 | Are booking ratings public at once? | No: stars and text count only after a moderator approves them. | Owner. |
| B998 | Who counts as the account holder when several profiles say "self"? | Only the oldest; the others need consent like any family member. An in-person visit can be booked only inside the astrologer's weekly hours, and not with an AI listing. | Owner. |
| B999 | Which days are shown to a purohit as "muhurta-day demand"? | The next 30 days that have a muhurta for a rite they offer (computed at their place, or their first area), with the count of bookings in their districts, without names. | Owner. |

## Change order 16: delivery (agent C)

| id | Question | Provisional default |
|---|---|---|
| B840 | Legacy notices on WhatsApp once Meta is the provider | One utility template `account_notice` for account, report and consultation notices; horoscope, alert and offer notices are not sent on WhatsApp (they would be marketing) |
| B841 | What does "unsubscribe" turn off? | Update mails: the consent `email_updates`. Other mails: that notice category (offers also withdraws `marketing`) |
| B842 | A message held back (kill switch, template not approved, limits) | Kept 7 days, then dropped from that channel |
| B843 | Who may use the WhatsApp number for questions | Accounts with `whatsapp_updates`; unknown numbers get no reply (STOP is still confirmed) |
| B844 | Language of the sign-in code template | Marathi (the sender interface carries no language) |
| B845 | Does the WhatsApp kill switch stop the sign-in code? | No: the flag `signin_phone` governs sign-in |
| B846 | STOP confirmation while the WhatsApp flag is off | Sent unless the kill switch is on |

## Change order 16: plans, consents, questions and deletion (S4-S6)

| No. | Question | Provisional default | Who answers |
|---|---|---|---|
| B860 | How is one renewal skipped at Razorpay? | The mandate is paused and resumed a day after the skipped date; no access is added for the skipped period. Not tried against the live gateway. | Owner: try in Razorpay test mode. |
| B861 | Until when may a renewal be skipped? | Until the debit time; a charge the gateway already started is granted as usual. | Owner. |
| B862 | What does "delete my data" after a subscription remove? | Profiles, kundlis (paid reports included), update messages, settings and the WhatsApp contact; the account, invoices and send logs stay. Account deletion is separate. | Lawyer. |
| B863 | The free month and a deleted account. | A keyed hash of each sign-in address that took it is kept (B809). | Owner and lawyer. |
| B864 | When does a plan year of written questions start? | Every 365 days from the account's first paid subscription charge, so cancelling and buying again brings no new quota. | Owner. |
| B865 | Who is the astrologer "assigned" to review written answers? | One astrologer, set by an admin (`PUT /api/v1/admin/updates/reviewer`). Without one, answers are engine-written. The user sees the engine answer, marked as such, while review is pending. | Owner. |
| B866 | How does the invitation reach the member? | Only to the member's own email or phone, with a one-time code to it before consent; the holder never sees the link (B807). | Owner. |
| B867 | A member under 18: how is the parent verified (DPDP verifiable consent, from mid-2027)? | The signed-in adult account holder states name and relation; recorded with time and notice version. | Lawyer. |
| B868 | The under-18 account gate. | An account that did not confirm 18+, or whose own profile has a minor's birth date, cannot take a plan, the free month or settings. Profile creation is not blocked. | Lawyer. |
| B869 | A minor member turns 18. | The parent's consent ends at the next hourly purge; the holder invites them again. | Lawyer. |

## PROMPT 16, admin and app (agent E)

- B880. The dashboard's "net revenue per channel" needs the fee each channel takes, which the code cannot know.
  Default: collected minus done refunds, less an estimate (gateway 2%, Play 15%, Apple 30% until the Small Business
  Program is enrolled; `FEE_BPS` in `backend/updates/admin.py`). GST is not deducted. Store invoices are the truth.

## Change order 16: composition (B820-B839)

| Id | Question | Provisional default | Who |
|---|---|---|---|
| B820 | Do the monthly digest and the birthday message count toward the cap of messages a month? | Yes. The birthday is kept first, then the digest, then events by importance; with a cap of 1 a quiet month is the digest only. | Owner. |
| B821 | Messages closer than 7 days apart merge. Does that reach across a month end? | No: a message late in a month and the digest of the 1st may be closer. | Owner. |
| B822 | What may the short form (WhatsApp, push) say about meaning? | Only the change, a fixed topic vocabulary without health or partnership, the matter of one house of the chart, and one general action; library texts stay on the app page and in email. | Owner. |
| B823 | Which classical basis do the transit guidance sentences cite? | Phaladeepika ch. 26 v. 2-8 (gochara from the Moon); house themes BPHS ch. 11. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B824 | How are the messages kept specific to the chart (PROMPT 15 validator, limit 15%)? | Every interpretive sentence is tied, in the same sentence, to a house the planet rules or occupies at birth, in words without health or partnership. Part by part the fixed wording still repeats (last column of simulation.md, not limited, as B383). | Owner and astrologer: read the samples for tone. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B825 | Owner task: approve every template in three languages (admin panel; texts in docs/review/subscription_templates/). Nothing is sent until then. | Held messages older than 14 days are dropped. | Owner, with a Marathi and a Hindi reader. |

## Change order 16: integration

| id | Question | Provisional default | Who |
|---|---|---|---|
| B890 | A change that falls in the month's digest or in the birthday message: does it reach WhatsApp, which gets neither? | Yes: the WhatsApp template of the most important change in it is sent. A digest or birthday message with no change goes by email and in the app only. | Owner. |
| B891 | The birthday annual chart and the `seva` plan. | Birthday events are composed only for plans that grant `birthday` (seva plus, family). | Owner. |
| B892 | Private blocks (health, partnership; also any event of the 1st or 6th house). | Left out of the email body and of the emailed birthday PDF; they are on the app page only. | Owner and lawyer. |
| B893 | The `muhurta` grant of seva plus: muhurta search is free today. | The grant is recorded; nothing is gated by it. | Owner. |
| B894 | WhatsApp template wording exists once per event kind and language (`config/whatsapp_templates.yaml`); the owner approves those texts as `wa:<name>` beside the message templates. | As built. Both approvals are needed for a WhatsApp send. | Owner. |

## Change order 16: review fixes (B807-B817)

| Id | Question | Provisional default | Who |
|---|---|---|---|
| B807 | Can the account holder still consent for a member by giving a second address of their own? | The holder's sign-in addresses are refused as a member's contact, and consent needs a code sent to the contact. Another address of the holder cannot be told apart. | Lawyer. |
| B808 | After a skipped renewal, when is the next debit? The gateway is not asked. | One calendar month (or year) after the skipped date; the pre-debit notice goes against that. | Owner: confirm in Razorpay test mode. |
| B809 | How long is the keyed hash kept that stops a second free month? | Without limit, after account deletion too. | Lawyer. |
| B810 | A WhatsApp text is not counted as a question until the person replies YES. | As built; 5 replies an hour to one number. | Owner. |
| B811 | Editing birth details: messages already sent stay, with what they said of the old details. | Kept, so that the month's cap and the once-only rule hold; unsent ones are composed again. Deleting a profile and adding it again still starts a new cap. | Owner. |
| B812 | Invitations by WhatsApp need the approved `notice_memberInvite` template, and by email the `email_notices` flag. | Until then the invitation is refused with a message. | Owner. |
| B813 | Push: the app registers no device, and a push carries no message id or link. | Pending the owner's FCM keys; messages are in the app inbox. `Message.short` is stored and checked but sent nowhere. | Owner. |
| B814 | Specificity of messages (change orders 12 and 15): see docs/review/subscription_templates/simulation.md. | Met (stripped mr 7.7 / hi 7.5 / en 13.7, limit 15, unchanged): each composed sentence joins two or more facts of the chart. The joined reading of those facts is labelled ours, beside the BPHS / Phaladeepika citation for the facts. Clause by clause (not limited, B383) is mr 16.4 / hi 16.0 / en 13.6. The pass rests on the 12 fixed house-theme phrases, which the masking leaves in; masking them too gives about mr 60 / hi 53 / en 75%. Owner and astrologer: accept this or ask for a larger written library, and review the new sentences. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B815 | Our own advice is labelled "our suggestion, not a classical statement"; S2.1 asks a classical citation on every interpretive sentence. | Only what a source says is cited to it. | Owner and astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B816 | No message is planned in the last 6 days of a month (it goes early), so the next digest stays 7 days away. A day-of notice can thus come up to 6 days before the day; its text names the date. | As built. | Owner. |
| B817 | Every WhatsApp template ends with the disclaimer, the utility notices too; Meta's sign-in code text is fixed. Meta may re-class a utility template for it. | As built. | Owner: watch Meta's review. |

## Change order 18: complete patrika (engine part)

| # | Question | Default | Who |
|---|---|---|---|
| B1000 | No classical text gives points or limits for a "foreign settlement" level (C3.1). | Our own points per factor and floors for strong/good/moderate in `config/report_complete.yaml`; every factor is printed, found or not. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B1001 | Which houses the dasha lords signify for each kind of window (go abroad, settle, return, marriage, property and the others), and which house the double transit is read on. | The table `purposes` in `config/report_complete.yaml`; promotion is as the change order states it. A house is signified by standing in it or ruling it; a node also by its sign lord's houses. | Settled from books and web on 2027-01-01, no astrologer: changed, five rows as in the table, except that the 2nd house stays for children: the common KP rule reads 2, 5 and 11, and the research called dropping it only medium (RESEARCH_ANSWERS_BOOKS.md). |
| B1002 | C4.2 "apply forward only the factors that fired": fired on one past event or on all, and may a Mahadasha become a new demand? | Fired on at least one. Of AD, PD and double transit only those that fired are required forward; MD is required only when nothing else fired. If nothing fired, the default stays and confidence is "low". | Settled from books and web on 2027-01-01, no astrologer: kept, the rule; the check of past events now counts the same karakas as the windows do, but not for the Mahadasha, which is too long to time one event (RESEARCH_ANSWERS_BOOKS.md). |
| B1003 | C4.3 says ±5 minutes; an approximate birth time is doubtful by ±15. | A varga is low weight when its lagna changes within 5 minutes for an exact time and within 15 for an approximate one. D60 (about 2 minutes) is nearly always low. | Owner |
| B1004 | The engine's six windows per purpose: more exist over 15 years. | The six with the most signified target houses are kept (`windows.max_per_purpose`); the timeline is capped at 40 rows, opportunity rows dropped first. | Owner |
| B1005 | Lists of income streams, asset types and their houses and karakas (C3.2, C3.4) are not given by one classical list. | `streams` and `assets` in `config/report_complete.yaml`; a stream or asset is scored like the change order 13 domains. | Settled from books and web on 2027-01-01, no astrologer: kept, the lists (RESEARCH_ANSWERS_BOOKS.md). |
| B1006 | "Possible return" and "duration of stay" (C3.1). | Return windows: lords of 4 or 2 with the transit on the 4th. Stay: years of antardashas of the 9th or 12th within 15 years, printed as a tendency (short under 2, long from 5). | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |

## PROMPT 18, builder and product (B1020 on)

- **B1020** C2.8 asks for the BPHS-text ashtakavarga beside the common table where they differ. The repository holds only the BPHS table and no record of the cells the common table changes. Default: the BPHS table alone.
- **B1021** C2's 95-105 pages assume houses and windows. Without a birth time there are none, and the patrika comes to about 60 pages. Default: nothing is padded; the lower limits were dropped on 2026-12-31.
- **B1022** A subscriber's discount applies on gateway and wallet purchases only (a store sells at its own price). With a coupon, the larger of the two applies and the coupon is then not used up.
- **B1023** A profile saved by an app that does not send the complete-patrika form keeps the form already stored; sending `complete: null` erases it.

| B1030 | C3.5 extramarital question: "a tendency with verses", but the rule library holds no verse cited for it. | The answer is private, gives no verdict, date or count, says no classical verse is on record, and speaks only of the marriage houses and what to look after. | Settled from books and web on 2027-01-01, no astrologer: changed, the wording only: we do not read a verdict on this from the chart (RESEARCH_ANSWERS_BOOKS.md). |
| B1031 | C3.5 questions outside astrology (law, government rules, lottery, health). | The chart part is answered where there is one and the limit is stated in one sentence; health gets routine lines only, no verdict or dates. | Owner Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B1032 | C2.21: routine, yoga and breathing sentences of the health section cite no verse. | General, non-medical routine lines in `phrases/health.yaml`, with "ask a doctor"; no claim of effect on a condition. | Owner |
| B1040 | Where the optional C1 and C4.7 details are typed: the order screen, the profile editor, or both? | Both, as one collapsible section. It is saved into the profile before the price is shown; the profile editor shows it while `report_complete` is on or when details are already saved, so they can be cleared. | Owner |

## PROMPT 18, validators, fixtures and review pack (B1050 on)

| # | Question | Default taken | Who |
|---|---|---|---|
| B1050 | C6.1 wants expected verdicts and windows per answer-key chart. | The births were found by searching random charts for each situation, and the expected values are what the engine computes by the general rules; they guard against change until an astrologer confirms them. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B1051 | Some chapters hold less than their page budget (career about 4 of 6, family 3 to 4 of 5); personality runs 8 to 12 of 11. | Nothing is padded. Since 2026-12-31 each thing is said once and there is no minimum: about 73 to 80 pages, 60 to 62 without a birth time; the limit stays 105. | Owner |
| B1052 | What do copies for others hold back, now that PROMPT 17 is merged? | No family view reads a report (orders are the buyer's only; the family board and the astrologer's workspace show nothing of the order form). The copy to share (`?share=true`) is a short one that fails closed (`backend/app/complete/share.py`): only the cover, at a glance, basic details, main charts, friendships and aspects, strength, ashtakavarga, dashas, sade sati, career, income, wealth, timeline and glossary; nothing typed on the order form and no question or answer; every remaining line, list item, row and card with a word of marriage, partners (also business partnership), children, health, illness, daily-health habits or relationships in mr, hi or en is dropped, doubtful words included. A word list cannot catch every indirect wording; house numbers (5, 6, 7) stay as chart facts. The app's plain PDF holds everything. | Owner may widen the list of sections or relax the words. |
| B1053 | C2.11 asks for every antardasha with its BPHS conditions, in 4 pages. | The running and next 8 to 15 years are written out; earlier and later ones are one table with the count of supporting and caution conditions and the first verse. | Owner |
| B1105 | C3 gives no ages for dated windows. | `ages` in `config/report_complete.yaml` sets, for each purpose and question topic, the ages at which a window is given (for example promotion 18-65, marriage 21-60, children 21-45); windows are cut to them. A short tail of a list or table can still end a section on a mostly blank page, since each section starts on a new page. | Owner |
| B1100 | Sections that cannot reach their budget from real content: divisional charts and ashtakavarga run to 5 pages (budget 3), remedies to 1 (budget 3), questions to 1-3 (budget 4, it depends on how many were asked); in English the Sade Sati table runs to 3 pages (budget 1) and the timeline, which keeps every window, to 4 (budget 2). | `config/report_complete.yaml` gives these a `max` or `min` of their own; nothing is padded and the font is unchanged. | Owner |
| B1101 | Each section is checked within a quarter of its budget, at least one page. | `section_tolerance: 0.25`. | Owner |
| B1102 | C4.3 gives no amount for the lower weight; the shashtiamsa lagna changes every few minutes, so it is nearly always near a boundary. | A division near its boundary counts half (`sensitivity.low_weight`) in Vimshopaka and node strengths, and a doubtful D10 does not tip the career reading. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B1103 | C4.2 keeps only the factors that fired on past events, C3.1 says a promotion window needs AD/PD lords and the double transit. | A promotion window always needs AD, PD and double transit, plus any other factor that fired. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B1104 | A person who has children: should birth windows still be printed? | No: with a child count or birth years given, no birth windows are printed; past 45 at the window's date none are printed either. | Owner |
## Integration of change order 16 and PROMPT 17

| Id | Question | Provisional default | Who |
|---|---|---|---|
| B1200 | In a distress quiet period, what does a WhatsApp question get? | The care message, for every text that is not small talk; no question is counted or offered. The app still answers a question that shows no distress. | Owner and counsellor. |
| B1201 | Do family and diary reminders use up a profile's monthly limit of update messages? | Only one way: reminders stop once update messages and reminders together reach the limit. The planner does not count reminders, so a paid dasha or transit update or digest is never displaced, and the month's total can exceed the limit by the reminders sent before a later update. Shraddha reminders are outside the limit (B953). | Owner. |
| B1202 | Is the diary's "did it happen?" also held back in a quiet period? | No: only transit alerts, horoscopes, update messages and offers are held back. | Owner and counsellor. |

## Audit of 2026-12-31 (docs/review/INDEPENDENT_REVIEW_3.md)

| Id | Question | Provisional default | Who decides |
|---|---|---|---|
| B1210 | Paksha bala of the waning Moon: read literally, BPHS makes the Moon a malefic after the full Moon, so its value falls from about 120 to 0 at once and is highest on Amavasya. Many astrologers count twice the Moon-Sun arc / 3 for the Moon in both halves. | The literal reading, as before. In a sample of 105 waning-Moon charts the other reading changed the Moon's strength verdict in 20. | Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B1211 | Lakshmi Puja when Amavasya touches two evenings (2024: 31 October here, 1 November in Maharashtra's holiday list, from memory), and Tulsi Vivah on such days (2024, 2027, 2033, 2034). | Unchanged: Amavasya at pradosh. Taking the second evening whenever Amavasya lasts past its sunset would also move Delhi's 2025 date (see B47). | Settled from books and web on 2027-01-01, no astrologer: changed, Tulsi Vivah on the Dwadashi at sunrise; Lakshmi Puja in Marathi calendars by Dharmasindhu (1 November 2024, 21 October 2025). The Hindi calendar is unchanged: the only cut-off found was fitted to one website's dates (RESEARCH_ANSWERS_BOOKS.md). |
| B1212 | Sign-in codes are limited to 5 an hour per network address, and many mobile users share one (also B150). | Unchanged; `OTP_LIMIT_PER_HOUR` in `.env` raises it. | Owner, before launch. |
| B1213 | Are the twelve fixed texts for questions about death, grave illness, a pregnancy's course and a child's sex right (`content/questions/sensitive.yaml`)? | Used as written. On WhatsApp the full text is sent, as in the app. | Counsellor, doctor, native readers. |
| B1214 | "When will I get pregnant?" | Gets the ordinary answer about children; only the outcome of a pregnancy is withheld. | Owner, astrologer. Settled from books and web on 2027-01-01, no astrologer: changed, the answer stays and now always carries the line about a doctor (RESEARCH_ANSWERS_BOOKS.md). |
| B1215 | A classical rule and the dated plan disagree about a period. | The verdict is "mixed" everywhere, and both reasons are printed. | Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B1216 | The career rules name Gajakesari and Adhi yoga in some charts where the yoga table says "not formed". | Both definitions stand; the check of stated facts accepts either. | Settled from books and web on 2027-01-01, no astrologer: changed, the career sentences no longer use the yoga names; the yoga table alone decides whether a yoga is named (RESEARCH_ANSWERS_BOOKS.md). |
| B1217 | The line on which a dasha text rests calls both planets "lord of this period". | Unchanged. Clearer would be "mahadasha lord" and "antardasha lord". | Astrologer, native reader. Settled from books and web on 2027-01-01, no astrologer: changed (RESEARCH_ANSWERS_BOOKS.md). |
| B1218 | The career tables stand twice in the standard report (chart part and career section). | Unchanged. | Owner. |
| B1222 | The ages at which advice changes: 13, 18, 50 and 60 (`engine/audience.py`). | Used as written. A person whose work is not known is read as working. | Owner, astrologer. Settled from books and web on 2027-01-01, no astrologer: kept (RESEARCH_ANSWERS_BOOKS.md). |
| B1223 | May a horoscope match or a marriage muhurta be made for a person under 18? | Refused (`matchingAdults`). Questions about marriage, travel and property asked for a child get "after 18". | Owner, lawyer. |
| B1224 | Are marriage and children windows printed for a single person who did not ask? | No, only when the person asks. | Owner. |
| B1225 | The table from planets to a child's interests, and the older sentence on "mother's health, reptiles" that a child still gets. | Used as written. | Settled from books and web on 2027-01-01, no astrologer: changed, the sentence on reptiles and a mother's health is replaced for every reader, and such words are kept out of texts for minors. The interest table stays (RESEARCH_ANSWERS_BOOKS.md). |

## The AI check of premium reports (docs/AI_REVIEW.md)

| Id | Question | Provisional default | Who decides |
|---|---|---|---|
| B1219 | Which way and model pays for itself: the API at once, the API in batches, or Claude Code on the server? | Off. When switched on: Haiku in batches first, about ₹1 a report. Claude Code on the server needs the same API key and costs the same as the API; a personal subscription is not allowed for customers' reports. | Owner, after ten checked reports. |
| B1220 | Is a separate consent needed before a bought report is sent for the check? | The privacy notice names it; no separate consent, as for the report text itself. | Lawyer. |
| B1221 | Should a report with a serious finding wait for a person? | No: it goes out at once and the finding is shown to staff, so that a paid report is never held up. | Owner. |
