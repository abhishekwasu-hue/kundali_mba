# MASTER PROMPT — Kundli App, Phase 2 (complete product: all free features, paid reports, 1-to-1 astrologer consultations, admin, launch)

This prompt replaces the need for further master prompts. It describes the whole remaining product. Build all of it, module by module, in the order of Section 14, using multiple agents (Section 1). Phase 1 (free kundli, rules narrator, transits, validator) is the foundation: keep everything it built working, and keep all Phase 1 rules in force (`docs/KUNDLI_RULES.md`, language style guides, validator, licence rules, no Swiss Ephemeris in production).

---

## 0. How you must work (binding)

1. **Work non-stop.** Never pause to wait for the owner. When something is not specified, choose the safest reasonable default, write it in `docs/OPEN_QUESTIONS.md` (question, the default you chose, why, which module it blocks) and continue.
2. **Never guess astrology, law or money rules.** Astrology logic must come from the classical sources already used (BPHS, Phaladeepika, Saravali, Muhurta Chintamani for muhurta, Tajika Neelakanthi for varshaphal) or from a widely published standard method, recorded in a `basis` field. Do not write a chapter or verse number unless you have checked it against the text. Legal, tax and payment-platform rules are listed in Section 11; where a rule needs a professional's decision, build it as a setting and log the question.
3. **Calculations are deterministic code.** The LLM never calculates. With no API key, every feature must still work through the rules narrator (Phase 1, Change Order 4). An LLM, when enabled, only rewords computed findings.
4. **Feature flags.** Every module in Section 4 has a flag in `config/features.yaml` and an admin toggle. A module that is off leaves no broken button, link or empty page.
5. **Contracts first.** Before any module's code, write its API contract (OpenAPI), DB schema migration plan and screen list in `docs/modules/<module>.md`. Agents build against the contract.
6. **Tests and proof.** Every module: unit tests, API tests, at least one end-to-end test, and screenshots at widths 1280 and 390 in `docs/screenshots/<module>/`. Payment and wallet code: 100% branch coverage of money paths and idempotency tests.
7. **Self-review every diff.** No secrets in git. Run the full suite before every commit. Small commits, English messages.
8. **Security reviewer.** Every module ends with an independent review agent (Section 1) that has not seen the build conversation; its findings are fixed or logged before the module is closed.
9. Keep `docs/PROGRESS.md` current: module status table (contract / built / tested / reviewed / screenshots / flags), test counts, open items.
10. The repository is `abhishekwasu-hue/kundali_mba` and is dedicated to the kundli app. Never merge to `main` yourself: open one pull request per milestone (Section 14); the owner merges after CI is green.

---

## 0A. Use the minimum tokens (binding for the lead and every agent)

1. Read only what the task needs: locate with `grep`/`rg` and file lists, then read the needed line ranges; never read whole large files, generated files, lock files, PDFs or the content library in full.
2. Never re-read a file you already have in context unless it changed; keep a short per-module notes file (`docs/modules/<module>.md`) and work from it instead of re-exploring the codebase.
3. Command output: pipe long output through `tail`/`head` or filters (failing tests only, summary lines); never print full logs, full test runs or full diffs into context.
4. Tests: run the targeted tests while building; run the full suite once before each commit, not after every edit.
5. Agent briefs are short and point to files (contract, AGENT_BOARD, rules) instead of pasting their contents; agents return a short result (what changed, files, test result, open questions), not transcripts or code dumps.
6. Use the cheaper model for routine agents (tests, content formatting, screenshots, simple CRUD, lint fixes) and the strongest model only for the lead, architecture, money engine, astrology logic and review agents; model names are settings.
7. Batch related edits into one change; do not rewrite files that only need a small edit; do not regenerate samples, screenshots or PDFs whose inputs did not change.
8. Keep research in one file (`docs/RESEARCH.md`, with sources) and check it before searching again; search the web only for facts not already recorded.
9. Reports to the owner are short: status table, numbers, links, open questions — no long prose.
10. Do not start more agents than the work needs; stop an agent as soon as its task is done.

---

## 1. Multiple agents — orchestration (mandatory)

Run this work with multiple agents in parallel. You are the **lead agent**.

1. **Lead agent (you):** reads this prompt, writes the module contracts (Section 0.5), splits work into workstreams, assigns them, integrates, resolves conflicts, runs the full suite, writes PROGRESS and the milestone PR. The lead does not hand off integration.
2. **Workstream agents** (start them in parallel where their files do not overlap):
   - **Astro-engine agent:** new calculations (Section 4.B, 4.C) in `/engine` and their golden tests.
   - **Backend agent:** APIs, DB, jobs, wallet, billing, payouts (`/backend`).
   - **Realtime agent:** chat, presence, voice and video calls, live sessions (`/backend/realtime`, `/deploy` media services).
   - **App agent:** Flutter screens for user app and astrologer app modes (`/app`).
   - **Admin agent:** admin panel (`/admin` web) and moderation tools.
   - **Content agent:** interpretation library entries, horoscope texts, matching texts, translations, glossary (`/content`), in Marathi, Hindi and English per the style guides.
   - **QA agent:** end-to-end tests, load tests, the all-charts validator run, screenshot capture.
3. **Review agents** (fresh context each time; they read only the diff, the contract and the rules): a **security and money reviewer** (auth, payments, wallet, payouts, data protection), an **astrology reviewer** (checks each rule against its `basis`), and a **language reviewer** (Marathi and Hindi naturalness, banned words, no fear wording).
4. **Rules for parallel work:** each agent works in its own git worktree and branch; one owner per file path at a time (the lead keeps `docs/AGENT_BOARD.md` with who owns which paths); agents communicate only through contracts and the board; the lead merges workstream branches into the milestone branch after tests pass.
5. Keep at most 5 agents running at once. When an agent finishes, the lead reviews its output against the contract before starting the next.
6. Agents follow every rule of Section 0. An agent never stops to ask; it logs questions.

---

## 2. Product principles (keep for every module)

1. Positive, karma-centred guidance. No fear selling: never "you are in danger", "dosha will destroy", "only this remedy can save you". Remedies are lifestyle and spiritual practice first (meditation, pranayama, yoga, routine, mantra, charity); any paid remedy is optional and never pressed.
2. No guarantees of outcomes. No medical, legal or investment advice as instructions; astrology text about health covers routine and lifestyle only and says to see a doctor for medical concerns.
3. Benefit first, reason in brackets, plain language (Phase 1 rule), in the user's chosen language.
4. The user's own data belongs to the user: export and delete work for every module.
5. Phone first: every screen works at width 360–390 without overflow, cut-off text or low contrast.
6. Transparent money: prices, per-minute rates, taxes and refund rules are shown before any payment; the user sees a running cost during a paid session.

---

## 3. Users and roles

- **Guest** (no account; Phase 1 behaviour).
- **User** (account; multiple saved profiles: self, family, friends — each profile has its own birth data and consent flag).
- **Astrologer** (verified expert; separate app mode in the same Flutter app and web).
- **Support agent**, **Moderator**, **Finance**, **Admin** (admin panel roles with least-privilege permissions; every admin action is audit-logged with who, what, when, before/after).

Paid features require the user to confirm they are 18 or older.

---

## 4. Modules

### A. Accounts and profiles
1. Sign-in: phone OTP (provider adapter: MSG91 / Twilio / others; provider is an open question), email OTP (exists), Google sign-in (web + Android), Apple sign-in (iOS, required if any third-party sign-in is offered on iOS).
2. Multiple birth profiles per account; edit history; relation label; "use for daily horoscope" choice.
3. Language switch (Marathi, Hindi, English) everywhere, including notifications and PDFs.
4. Account deletion and data export (JSON + PDFs) self-service, with a cooling-off period setting.

### B. Free astrology features (all rule-based, no key needed)
1. **Daily, weekly, monthly, yearly personalised horoscope** for each profile: from the Moon sign and lagna, current and coming transits, BAV bindus of the transit signs, running dasha and pratyantar; uses the interpretation library and the focus-planet ranking. Also a generic Moon-sign horoscope for people without birth time.
2. **Panchang** for any date and place: tithi, vara, nakshatra, yoga, karana, sunrise, sunset, moonrise, moonset, Rahu kalam, Yamaganda, Gulika kalam, Abhijit muhurta, choghadiya, hora; month view.
3. **Festival and vrat calendar** (Marathi and Hindi traditions; Ekadashi, Sankashti, Purnima, Amavasya, main festivals) computed from rules, with the rule recorded per festival; regional differences as settings.
4. **Kundli matching (Guna Milan):** Ashtakoota (36 points) with each koota explained in plain words, Manglik check with classical cancellation conditions, Nadi and Bhakoot exceptions as recorded in the sources; report screen + PDF. Written positively: strengths of the pair first, then what to work on together. Never says "do not marry".
5. **Muhurta finder:** for marriage, griha pravesh, vehicle purchase, business start, naming ceremony, travel, property registration; input a date range and place; output ranked windows with reasons (tithi, nakshatra, vara, lagna, tara bala, chandra bala, avoided periods).
6. **Varshaphal (annual chart, Tajika):** solar return chart, Muntha, year lord, Mudda dasha; annual summary.
7. **Transit alerts:** sign changes, retrogrades and exact natal hits of slow planets for each profile, from the Phase 1 timeline.
8. **Dasha explorer:** interactive Vimshottari timeline to 5 levels; Yogini dasha and Char dasha (Jaimini) as additional views.
9. **Additional charts:** all 16 vargas viewable; Chalit; KP view (cusps, sub-lords) as a separate tab behind a flag.
10. **Numerology and tarot:** optional modules, flag off by default (owner decision). If turned on: numerology by a named published system (Chaldean or Pythagorean, chosen by setting), tarot as daily card with fixed meanings; labelled as separate from Jyotish.
11. **Learn section:** short articles and glossary in 3 languages explaining houses, planets, signs, dasha, transits, yogas — original text.

### C. Paid digital reports
1. Report catalogue (config-driven): detailed life report, career and business, finance and wealth habits, marriage and relationship, education, health routine and lifestyle, yearly forecast (varshaphal + transits + dasha), child report, matching detailed report, trading/investing temperament report (study and discipline focus, no buy/sell advice).
2. Each report: computed sections + interpretation library + user questions (up to N, setting); PDF with the Phase 1 design system; stored in the user's library; re-download free.
3. Pricing, discounts and bundles from admin; prices shown with tax.

### D. Subscriptions
1. Plans (config): monthly and yearly premium — e.g. unlimited saved profiles, all detailed horoscopes, transit alerts, ad-free, set number of free report credits, discount on consultations.
2. Grace period, cancel anytime, renewal reminders, invoices.

### E. 1-to-1 astrologer consultations (marketplace)
1. **Astrologer onboarding:** application form (experience, systems known, languages, specialisations, sample work), skills test using 3 test charts from the golden set with a rubric reviewed by an admin, interview scheduling, agreement acceptance (code of conduct, Section 2 principles, no fear selling, no guarantees, no medical/legal/financial instructions, no off-platform contact, privacy), payout account linking through the payment gateway's linked-account KYC (Section 11). Status: applied → test → interview → approved / rejected / suspended.
2. **Astrologer profile:** photo, bio in up to 3 languages, languages spoken, specialisations, experience, per-minute rates for chat / voice / video (within admin limits), availability calendar, online / busy / offline status, verified badge, rating and review count.
3. **Discovery:** list and search with filters (language, specialisation, price, rating, online now); sort; "free first consultation" or offer badges; favourites.
4. **Wallet:** recharge packs (config), balance, transaction history, invoice per recharge; minimum balance check before a session (rate × minimum minutes setting); refunds back to wallet or source as per refund policy.
5. **Real-time chat consultation:** request → astrologer accepts within a timeout (setting) → session starts; per-minute billing with a visible timer and cost; low-balance warning at a setting threshold; top-up without ending the session; auto end at zero balance; typing indicator; images allowed only for the user's own charts (setting); the user's selected kundli profile shared with the astrologer only after explicit consent per session.
6. **Voice and video calls:** WebRTC through a self-hosted SFU (LiveKit, Apache-2.0) behind an adapter; option for masked PSTN calls through a provider adapter (Exotel / others; open question); same billing rules as chat; network-drop handling (grace reconnect window; no billing while disconnected).
7. **Scheduled appointments:** book a slot in the astrologer's calendar, prepay or hold amount, reminders, reschedule and cancellation rules (setting), no-show rules for both sides.
8. **Astrologer workspace:** during a session the astrologer sees the shared chart, engine findings, dasha, transits and the user's karma profile and questions; a notes area private to the astrologer; quick links to charts; templates for follow-up summaries.
9. **Session summary:** after a session the astrologer may send a written summary; the user keeps the chat transcript and summary in their library.
10. **Ratings and reviews:** only after a paid session; one review per session; moderation queue; astrologer can reply once.
11. **Earnings and payouts:** commission per astrologer or category (setting); earnings ledger per session; payout schedule (setting) through the gateway's split/route feature; TDS/TCS handling as settings decided by the owner's accountant; monthly statements.
12. **Safety and moderation:** report and block buttons; automatic flagging of messages that share phone numbers, emails, payment handles or links, or that contain fear-selling, guarantee or medical-instruction phrases (word lists per language in `content/moderation/`); moderator review; strikes and suspension; transcripts kept for disputes for a set retention period, then deleted.
13. **Disputes and refunds:** user raises a dispute within a set window; support reviews the transcript; refund full / partial to wallet; astrologer earnings adjusted by reversal.
14. **Live sessions (one-to-many)** and **group Q&A:** flag off by default; when on, they are sold as digital goods through store billing on Android and iOS (Section 11).

### F. AI assistant (optional)
1. "Ask about my kundli" chat for a profile: rules mode answers by topic (Change Order 4); LLM mode (key present) rewords the same findings; daily question limit per plan.
2. Clearly labelled as automated guidance; offers "talk to an astrologer" as a next step.

### G. Store and puja booking (flag off by default)
1. Puja / homa booking with partner temples or pandits (physical service), and physical items (books, mala, diya, yantra).
2. Product text may describe tradition and use, but never claims to cure, prevent or treat any disease or to guarantee a result (Section 11, magic remedies law). A content check blocks such claims.
3. Gemstone recommendations, if ever enabled, are shown as traditional suggestions with "optional" wording and no pressure; never in a fear context.
4. Orders, address, shipping partner adapter, order tracking, returns.

### H. Engagement
1. Push notifications (FCM; APNs for iOS) and in-app inbox: daily horoscope, transit alerts, appointment reminders, offers — each category can be turned off by the user; quiet hours.
2. Email and WhatsApp channel adapters (WhatsApp provider is an open question); templates in 3 languages.
3. Referral programme (wallet credit for both sides after the friend's first paid action; limits and fraud checks), coupons, first-consultation offer — all from admin.
4. Share cards: horoscope or chart image to share (no personal birth data on the image unless the user chooses).

### I. Admin panel (`/admin`, web)
1. Dashboard: users, active sessions, revenue, wallet liabilities, payouts due, astrologers online, open disputes, error rates.
2. Users and profiles (view with permission, support actions, data export/delete requests).
3. Astrologers: applications, tests, interviews, approvals, rate limits, commissions, suspensions, payouts.
4. Money: transactions, refunds, reconciliation against the gateway, wallet ledger audit, invoices, tax reports (export CSV).
5. Content: interpretation library editor with review workflow (draft → reviewed → published; per-language; diff view; the validator and lint run before publish), horoscope templates, festival rules, moderation word lists, banners, report catalogue, pricing, plans, coupons.
6. Moderation queue, disputes, reviews.
7. Feature flags and settings (Section 0.4), with audit log.
8. Support tickets.

### J. Support and legal pages
1. In-app help centre (FAQ in 3 languages), ticket form, ticket status.
2. Pages: Terms, Privacy, Refund and Cancellation, Astrologer Code of Conduct, Disclaimer (astrology is guidance, not a guarantee; not medical/legal/financial advice), Grievance Officer contact, Contact. Text comes from templates with owner-provided company details (open questions); never hard-code a legal claim the owner has not provided.

### K. Web public site and SEO
1. Public pages for free tools (kundli, matching, panchang, horoscope by sign), astrologer listing, learn articles; server-rendered or pre-rendered for SEO; sitemap; per-language URLs.

### L. iOS release
1. Publish the iOS app (Apple sign-in, APNs, StoreKit for digital goods, Section 11 rules). Store listing texts and screenshots in 3 languages.

---

## 5. Data model (extend Phase 1)

Add tables with migrations: `accounts`, `profiles` (birth data, consent), `consents` (purpose, version, given_at, withdrawn_at), `astrologers`, `astrologer_applications`, `astrologer_rates`, `availability_slots`, `sessions` (type, state machine, start/end, billed seconds), `session_events`, `messages`, `transcripts`, `wallets`, `wallet_ledger` (double-entry: every movement has a debit and credit row; balance is derived and cached; no update or delete of ledger rows), `payments`, `refunds`, `payouts`, `earnings`, `invoices`, `subscriptions`, `report_orders`, `reviews`, `reports_flags`, `disputes`, `tickets`, `notifications`, `devices`, `referrals`, `coupons`, `orders` (store), `audit_log`, `feature_flags`, `settings`. Document every table in `docs/DATA_MODEL.md`. Personal data columns are tagged in the schema for export and deletion.

---

## 6. Money engine rules (security and money reviewer must sign off)

1. All amounts in integer paise. Currency INR (other currencies as a later setting).
2. Every external payment event is processed from the gateway webhook (signature verified), idempotent by event ID; client callbacks never credit money.
3. Session billing: server-side clock; bill per started minute or per second (setting); the hold amount is reserved at start, settled at end; crash or disconnect never double-bills; reconciliation job compares sessions, ledger and gateway daily and opens an alert on any mismatch.
4. Refunds and payout reversals are ledger entries, never edits.
5. Tax computed from settings (rate, inclusive/exclusive, HSN/SAC code), shown on invoices; invoice numbering per financial year, gap-free.
6. Load test: 200 concurrent paid sessions on the target VPS with correct ledger totals.

---

## 7. Realtime and media

1. WebSocket service for chat and presence (FastAPI + Redis pub/sub); message delivery receipts; reconnect with resume.
2. LiveKit SFU in Docker for voice and video; TURN server (coturn) for users behind strict networks; token issuance by the backend per session; recording off by default; if recording is enabled by setting, both sides consent on screen first.
3. Measure and document bandwidth and CPU per concurrent call on the VPS; document the upgrade point (when to move media to a separate server or a managed provider via the adapter).

---

## 8. Background jobs and infrastructure

1. Job queue (Redis + RQ or Celery): daily horoscope generation, notifications, transit alerts, reconciliation, payouts, report PDFs, data deletion, backups.
2. Caching of computed charts per profile (invalidate on birth-data edit).
3. Object storage for PDFs and images (S3-compatible adapter; local disk default).
4. Monitoring: health checks, uptime alerts, error tracking (self-hosted, e.g. GlitchTip or Sentry-compatible), metrics; logs without personal data.
5. Backups: nightly DB dump encrypted, offsite copy (provider open question), restore test documented and run once.
6. Deploy docs for a single VPS and for the split setup (app server + media server + managed DB) with the measured thresholds.

---

## 9. App design

Keep the Phase 1 design system (colours by meaning, numbers first, details behind expanders, phone-first). Add: astrologer cards, session screen with timer and cost, wallet screens, matching and panchang screens, calendar views. Accessibility: font scaling to 130% without breaking layouts, contrast AA, screen-reader labels. Screenshots for every new screen at 1280 and 390.

---

## 10. Content and languages

1. Every new feature's text lives in the interpretation library or translation files, in Marathi, Hindi and English, per the style guides; the content agent writes, the language reviewer checks.
2. Horoscope texts must vary by chart and day without repeating the same sentence for the same profile within a set number of days.
3. Matching, muhurta, panchang and festival texts: plain words, positive framing.
4. Export each new library area to `docs/review/` for human review (Phase 1 format).

---

## 11. Platform, payment and legal rules (from research; build as settings where marked)

1. **Apple App Store:** real-time one-to-one services between two people may be paid outside in-app purchase (guideline 3.1.3(d)); one-to-few and one-to-many live services must use in-app purchase; asynchronous text consultations (reply later) are treated as digital and need in-app purchase. Reports, subscriptions and AI features are digital goods → StoreKit on iOS.
2. **Google Play:** in-app purchases of digital goods and services must use Google Play billing, or, for users in India, Google Play user choice billing (an alternative billing system offered alongside Play billing, with a reduced service fee). Physical goods and physical services (store items, puja booking) must not use Play billing. Build a `BillingRouter` that picks the payment path per platform and product type from a config table; default for Android digital goods = Play billing with user choice billing as an option; whether the consultation wallet counts as digital on Android is an open question for the owner's legal review — default: treat it as digital on Android and iOS-async, and as real-time one-to-one on iOS chat/call/video.
3. **Web:** payment gateway checkout (Razorpay by default behind an adapter; UPI, cards, netbanking).
4. **Marketplace payouts:** the gateway's split / linked-account feature (Razorpay Route by default) for astrologer and partner payouts, with deferred settlement for the dispute window.
5. **Data protection (India, DPDP Act 2023 and DPDP Rules 2025):** notice before consent, purpose-wise consent records, withdrawal as easy as giving, data principal rights (access, correction, erasure, grievance), security safeguards, breach intimation process, retention limits per data type, a named contact for data questions. Build all of these now; the owner fills the legal names. Birth data of family members is stored only with the account holder's confirmation that they have permission.
6. **Magic remedies law:** no product, remedy, puja or text may claim to cure, prevent or treat any disease or condition (Drugs and Magic Remedies (Objectionable Advertisements) Act, 1954). Enforce with a content check on store items, astrologer profiles, banners and notifications.
7. **Tax:** GST on services and goods from settings; marketplace tax collection or deduction obligations are settings decided by the owner's accountant; invoices carry the owner's GSTIN when provided.
8. **Consumer-facing duties:** clear seller/astrologer identity on each profile, prices with taxes before payment, refund and cancellation policy, grievance contact and ticket tracking.

Record every rule above in `docs/COMPLIANCE.md` with where it is enforced in code and its test.

---

## 12. Quality gates (every milestone)

1. All tests pass; coverage report; money-path coverage 100%.
2. The Phase 1 all-charts validator run passes for every text-producing feature.
3. End-to-end flows pass on web and Android emulator: sign-in → profile → free features → buy report → recharge → chat session → review → refund via dispute; astrologer: apply → approve → go online → session → earnings → payout (gateway test mode).
4. Security review findings closed or logged; dependency audit; OWASP top-10 checks for the new endpoints; rate limits on OTP, sign-in, payments and chat.
5. Phone-layout screenshots reviewed for overflow, contrast and cut-off text.
6. `docs/PROGRESS.md`, `docs/OPEN_QUESTIONS.md`, `docs/COMPLIANCE.md`, `docs/LICENSES.md` updated (every new library, SFU, TURN, font with its licence and commercial-use note).

---

## 13. What the owner must provide (log each as an open question with a default; never block on it)

Legal entity name and address, GSTIN, grievance officer and data contact, payment gateway account and keys (test keys first), Play Console and Apple developer accounts, SMS/OTP provider, WhatsApp provider, email sender domain, final app name and ID, brand assets, commission rates, recharge packs and prices, report and plan prices, refund windows, retention periods, which optional modules to switch on, first astrologers to onboard, legal review of the Android consultation billing question.

Until provided: use gateway test mode, placeholder company details clearly marked "to be filled", and flags off for anything that would take real money.

---

## 14. Milestones (build in this order; one PR per milestone; each closes only when Section 12 passes)

1. **M0 — Contracts and plan:** module docs, data model, AGENT_BOARD, BillingRouter design, COMPLIANCE skeleton.
2. **M1 — Accounts, profiles, notifications:** Section 4.A, 4.H.1–2, consent records.
3. **M2 — Free astrology:** Section 4.B (all items; numerology/tarot behind flags).
4. **M3 — Money core and paid reports:** wallet ledger, gateway adapter, webhooks, invoices, Section 4.C, 4.D, BillingRouter for all platforms (test mode).
5. **M4 — Consultations (chat):** Section 4.E items 1–5, 8–13.
6. **M5 — Voice, video, appointments:** Section 4.E items 6–7, Section 7.
7. **M6 — Admin, support, moderation, legal pages:** Section 4.I, 4.J.
8. **M7 — AI assistant, engagement, public site:** Section 4.F, 4.H.3–4, 4.K.
9. **M8 — Store and live sessions (flags off):** Section 4.G, 4.E.14.
10. **M9 — Hardening and launch:** load tests, backups and restore test, monitoring, iOS release build (Section 4.L), store listings, launch checklist in `docs/LAUNCH.md`.

After each milestone, report: what was built, test counts, screenshots folder, review findings and fixes, open questions added, and the PR link. Then continue with the next milestone without waiting.
