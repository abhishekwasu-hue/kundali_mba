# PROMPT 16 — Change Order: subscription service with periodic dasha / transit updates (app, email, WhatsApp)

Read fully before starting. The working rules of PROMPT 10–15 apply: multiple agents, non-stop work, open questions logged in `docs/OPEN_QUESTIONS.md` with provisional defaults, minimum tokens, general rules only (no dates, names or single charts in rule text), one PR, and merge yourself after CI is green and review passes. Branch from main after PROMPT 15 is merged.

**Purpose.** The product serves the customer after the kundli, not only sells the kundli. Most people read their chart once or twice and forget it. Then their sub-periods change and major planets change sign without anyone telling them what it means or what to do. Subscribers get timely, chart-specific guidance in plain language before each change. Every message follows the PROMPT 15 karma rules: full sentences, guidance directly under any weakening factor, and no fear, guarantees or remedy selling. The customer controls topics, channels and timing, and can stop at any time.

**What already exists (reuse, do not rebuild).**
- `backend/app/alerts.py` `upcoming()` and `run_one()`.
- `backend/app/notify.py`: categories, quiet hours, consent check, outbox, and the `WhatsAppProvider` / `PushProvider` protocols.
- `backend/app/worker.py`, `backend/app/mail.py`.
- `backend/app/money/`: gateway (Razorpay), Play and StoreKit routing; `config/billing.yaml`.
- Consent routes in `accounts.py`; `privacy.py`.
- `engine/dashas.py` `vimshottari()`, which already builds 3 levels (MD, AD, PD).

## S1. Event detection (engine side, pure functions, tested)
1. Extend `alerts.upcoming()` to return these event kinds for a profile within a horizon:
   - `ad_change`, `pd_change`
   - `slow_ingress` (Jupiter, Saturn, Rahu/Ketu sign change)
   - `natal_hit` (as today)
   - `sade_sati_phase`, `ashtama_shani` (start and end)
   - `station` (retrograde/direct of Jupiter, Saturn, Mercury)
   - `birthday` (the varshaphal year start)
2. Each event carries `date`, `kind`, `planet`/`lord`, `house_from_lagna`, `house_from_moon`, and the profile's affected topics (houses ruled/occupied, from the PROMPT 11/13 engines).
3. **Importance score.** Use the shared strength weighting (PROMPT 12). PD changes are sent only when the PD lord is significant for the native: it rules or occupies lagna, the 2nd, 5th, 7th, 9th, 10th or 11th house, or the house of a topic the user chose. Above all others, the lord of lagna or of the Moon sign. Make the threshold a config value.
4. **Lead times** (config): `ad_change` 30 days and on the day; `pd_change` 7 days; `slow_ingress` 15 days; `sade_sati_phase` and `ashtama_shani` 30 days; `station` 3 days (Mercury only for users who chose it); `birthday` 7 days.

## S2. Message composition (rules narrator; LLM optional and off)
1. Each event becomes one message in the user's language (mr/hi/en).
   - Message parts: what changes and when (date span), what it means for this chart, and what to do.
   - Content comes from the existing guidance and factor-card libraries (PROMPT 12/15).
   - Classical citations as in the reports.
   - Never use fear words, "100% guaranteed" claims or paid-remedy offers.
   - Every interpretive sentence carries its classical citation; every message ends with the one-line disclaimer from the language files (guidance, not a guarantee).
   - If the birth time is marked uncertain, or an event depends on a lagna or house cusp within the configured margin, the message says so and the event uses Moon-based houses only.
   - The full-sentence validator (PROMPT 15 K1) must pass on every message.
2. **Two lengths.**
   - Short: WhatsApp and push, at most 600 characters, with a link to the full in-app page.
   - Full: in-app page and email.
3. **Privacy.** Health and relationship details never go into WhatsApp, push or the email subject; they stay in the app page.
4. **Cap.** At most `max_messages_per_month` (default 4) per profile. Events closer than 7 days apart merge into one message. Order by importance.
5. **Monthly digest** on the 1st: the month's sub-periods, transits and a short "what to focus on" section. Delivered by email and in-app.
6. **Birthday:** a varshaphal summary plus a month-by-month outline, from the existing `varshaphal` module. Delivered as an email PDF and in-app.
7. **Owner review gate.**
   - Every new message template goes into `docs/review/subscription_templates/` (all three languages) and stays `review_pending` until the owner approves it in the admin panel.
   - Unapproved templates are never sent. Log this as an owner task.

## S3. Delivery channels
1. **In-app inbox and push.** Reuse the existing ones. Implement an FCM `PushProvider` behind the `push` flag; keys come from the owner.
2. **Email.** Add an Amazon SES provider (SMTP or API) behind `email_notices`.
   - SPF, DKIM and DMARC setup steps go in `docs/OPS_EMAIL.md`.
   - RFC 8058 one-click unsubscribe header on every non-account mail.
   - Bounce and complaint handling: SES notifications disable the address after a hard bounce or complaint.
3. **WhatsApp.** Implement a Meta WhatsApp Cloud API provider behind the `whatsapp` flag, with no BSP. Keep a provider interface so a BSP can be swapped in by config.
   - Messages outside the 24-hour window use approved templates only. One template per event kind × language, with variables (name, dates, lord, a 1–2 sentence meaning, link). Store the template definitions in `config/whatsapp_templates.yaml`, plus a script that submits them.
   - Category: renewal, report-ready and payment notices are `utility`; dasha/transit content is `marketing` (budget at that rate). Never word marketing content as utility.
   - Opt-in: a separate explicit WhatsApp consent (purpose `whatsapp_updates`), recorded with time and wording version.
   - The words STOP / थांबवा / रोको turn off WhatsApp at once and send a confirmation.
   - Inbound messages inside the 24-hour window are routed to the question-answer service (S5). Service replies are free only up to the monthly free allowance per number, then charged; track the count in admin.
   - Per-user marketing limits: Meta caps marketing templates per user (in India at most 2 per 24 hours unless the user replies) and blocks some sends to low-engagement users (error 131049). On that error, never retry within 24 hours; deliver the same content in-app and by email and mark the send as `fallback`.
   - Webhooks: delivery status, failures, quality-rating changes. If quality drops to low, pause marketing sends and alert admin.
   - Messaging-tier awareness: respect the daily unique-user limit; queue the excess.
   - Billing must be in INR (owner task: Meta business verification, INR billing, phone number).
4. **Channel order.** Use the user's chosen channels. On failure, fall back to in-app plus email; never fall back to SMS (no DLT setup).
5. **Phone sign-in OTP** (resolves the open SMS question): use a WhatsApp authentication template (utility/authentication rate) behind the `signin_phone` flag; SMS OTP stays off until the owner completes DLT registration.

## S4. Plans and billing
1. Fill `config/billing.yaml` plans (prices in paise, GST inclusive):

   | Plan | Yearly | Monthly | Grants |
   |---|---|---|---|
   | `seva` | 49900 | 4900 | app + email updates, monthly digest |
   | `seva_plus` | 99900 | 9900 | `seva` + WhatsApp, birthday varshaphal, 6 written questions/year, muhurta |
   | `family` | 179900 | 17900 | `seva_plus` for up to 4 profiles in one account |

   Gateway, Play and Apple product IDs are owner inputs and stay empty until given. The sale check stays as is.
2. **Recurring payments** follow the RBI e-mandate rules.
   - Gateway mandates (Razorpay subscriptions / UPI AutoPay).
   - A pre-debit notice at least 24 hours before each debit (the gateway's notice plus our own in-app/email notice with amount, date and plan).
   - A post-debit receipt with a GST invoice (existing `invoices.py`).
   - The user can skip one renewal or cancel from the account page in two taps.
3. **Renewal reminder** 7 days before the end of a yearly plan (utility category on WhatsApp).
4. **Free sample month.** One per account, with no payment method required. Implement it as an entitlement the backend grants itself, never as a Play or App Store trial offer. At the end, ask; never auto-convert.
6. **Store fees and channel choice.** Play (15% on auto-renewing subscriptions, less under India user-choice billing) and Apple (15% only with Small Business Program enrolment) take their fee; the web gateway takes ~2%. Show the yearly plan first everywhere; the web checkout page must be reachable from the public site. In-app purchase flows follow each store's rules exactly; never steer users away from store billing inside the app where the store forbids it. Record the channel of every sale so the admin dashboard shows net revenue per channel.
5. **No dark patterns.** No false urgency, no hidden charges, no pre-ticked boxes. Cancel is as easy as buying. Prices are shown with GST.

## S5. Written questions inside the plan
1. **Quota per plan year:** 6 for `seva_plus`, shared across profiles for `family`. Unused questions do not carry over.
2. **Answering.**
   - Answers come from the existing user-context answer engine (PROMPT 11/13) with the PROMPT 15 rules.
   - Each answer says whether it is engine-written or reviewed by an astrologer.
   - Route to an astrologer review queue only when the `consult_chat` flag is on and an astrologer is assigned.
3. **Delivery.** In-app; a WhatsApp notice that the answer is ready (utility).

## S6. Settings, consent and privacy
1. **Subscription settings page.**
   - Topics: career/job, trade/business, money, family, health routine, education, property.
   - Channels: app, email, WhatsApp.
   - Language.
   - Quiet hours (existing).
   - Max messages per month (1–4).
   - Pause for 30 days.
2. **Consents, each separate and withdrawable as easily as given:** `storage` (birth data), `email_updates`, `whatsapp_updates`, `marketing`.
   - Family profiles: each adult member is a separate data principal. The account holder confirms permission, and the member gets an invitation link to give their own consent; updates for that member start only after it. For a member under 18, record parental consent and the parent's identity (verifiable parental consent rules apply from mid-2027).
   - Age gate at sign-up: users under 18 cannot hold an account; their profile is held by a parent's account.
3. **Notice text** describing the data, purpose, retention, grievance contact and rights. Keep it in the language files; the lawyer reviews it (owner task). The structure must meet the DPDP Rules notice requirements.
4. **Deletion.** When a subscription ends and the user asks, delete the data after a 48-hour notice. Keep send logs 1 year.

## S7. Admin
1. A dashboard showing:
   - subscribers by plan;
   - messages sent / delivered / failed by channel;
   - WhatsApp quality rating and tier;
   - opt-outs;
   - questions used.
2. A template review screen.
3. A per-user send history (for support).
4. A kill switch per channel.

## S8. Tests and review
1. **Unit tests:**
   - every event kind on fixed fixture charts;
   - lead times;
   - importance filter;
   - merging and cap;
   - STOP handling;
   - consent gates;
   - quota;
   - pre-debit notice timing;
   - template variable filling in 3 languages.
2. **Simulation.** Run 12 months for 50 dummy profiles. Report:
   - messages per profile per month (must not exceed the cap);
   - share of PD messages filtered out;
   - a sample of 30 messages per language into the review pack.
3. **WhatsApp and email providers** are tested against recorded fixtures; no live calls in CI.
4. **Validators** (PROMPT 15 full-sentence, specificity) run on all generated messages.

## Output of this change
- One PR: code, config, tests, `docs/OPS_EMAIL.md`, `docs/OPS_WHATSAPP.md` (Meta setup steps for the owner), the template review pack and an updated `PROGRESS.md`.
- The flags `subscriptions`, `email_notices`, `whatsapp` and `push` stay off until the owner supplies keys, IDs and approvals.
- Owner tasks go in a list at the end of the PR description: Meta verification, INR billing, WhatsApp number, SES domain, FCM keys, gateway plan IDs, template approval, lawyer notice review, CA advice on GST.
