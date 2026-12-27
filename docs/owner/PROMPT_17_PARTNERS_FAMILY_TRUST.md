# PROMPT 17 — Change Order: unified service-partner registration (astrologer / purohit / both), family services, wellbeing referral, second opinion, chat safety

Read fully before starting. The working rules of PROMPT 10–16 apply:
- multiple agents and non-stop work;
- open questions go in `docs/OPEN_QUESTIONS.md` with provisional defaults;
- minimum tokens;
- general rules only (no names, dates or single charts in rule text);
- one PR, merged by you after CI is green and review passes.

Branch from main after PROMPT 16 is merged.

**Purpose.** The app serves the customer for life, not only with a kundli. This change adds three things:
1. One way for service partners to join. A partner can be an astrologer, a purohit, or both; one person may do both.
2. Low-cost family services that no one offers today:
   - ancestors' shraddha tithi reminders
   - a personal family panchang
   - baby names by birth nakshatra
3. Trust features:
   - a wellbeing referral
   - a second opinion and a prediction diary
   - chat safety

Every text follows the PROMPT 15 rules:
- full sentences
- guidance under each weakening factor
- no fear, no guarantees, and no paid remedy pushed

**What exists (reuse; do not rebuild).**
- Astrologer onboarding in `backend/app/consult/onboarding.py`: application, a 3-chart test, interview, agreement, profile, rates, availability, bank/UPI, PAN, KYC, admin approve/reject/suspend, public listing.
- Puja partners in `backend/app/store/partners.py` and `store/models.py`, plus `PujaSlot`, `StoreOrder`, partner earnings and payouts. These are staff-created only.
- Chat moderation in `backend/app/consult/moderation.py`. It already flags phone numbers, email, UPI handles and links.
- Profiles with `relation` and `permission_confirmed_at`.
- `engine/lunar.py` `tithi_span`, `engine/festivals.py` observance rules, `engine/partb/panchang.py` birth panchang (avakahada), and the muhurta module.
- `notify.py` and the PROMPT 16 delivery channels.
- Public site pages in `backend/app/site.py`.

## Part A. One service-partner registration with roles

**Scope: all India from day one.** Any person, astrologer or purohit, from any district or taluka in the gazetteer can register at any time. Marketing and ads will bring partners from everywhere, so there is no pilot district, no waitlist and no regional gate. Every screen, filter and payout works for any location.

### A1. Data model
1. Generalise the partner identity.
   - Add `ServicePartner`: one per user. It holds display name, photo, languages, experience, bio (mr/hi/en), KYC status, bank/UPI, PAN, agreement version and public-listing consent. Move these fields from `Astrologer`.
   - Add `PartnerRole` with one row per role: `astrologer` | `purohit`. Each row has its own `status` (applied → checks → approved / rejected / suspended), `verified_at`, `commission_bps` override and rating sum/count.
   - Write a migration that turns every existing `Astrologer` row into a `ServicePartner` plus an `astrologer` role, with no behaviour change.
   - Keep the existing astrologer API working; it reads and writes through the new tables.
2. Link `PujaPartner(kind="pandit")` to a `ServicePartner` when the pandit registers. Staff-created temple partners stay as they are.
3. Approval, suspension and payouts work per role. Shared identity checks (KYC, bank, PAN, agreement) are done once and count for every role.

### A2. Purohit role: what the applicant gives and what staff check
1. **Rites offered.** Choose from a catalogue in `config/rites.yaml`. Each rite has:
   - a key, and names in mr/hi/en;
   - a short neutral description of the rite (tradition, no promised result);
   - a typical duration;
   - a place: home | temple | online-sankalp;
   - whether it needs a muhurta (bool), and which muhurta rule from the existing module;
   - the samagri the family provides, and the samagri the purohit brings.

   The owner reviews the catalogue in `docs/review/rites_catalogue.md`.
2. **Rate per rite.** The purohit sets it as a dakshina amount within an admin min–max per rite. Samagri can be included or listed separately. The customer sees each part separately:
   - dakshina
   - samagri
   - travel (if any)
   - the platform service fee, which carries GST
3. **Tradition.** Shakha / sampradaya from a list (e.g. Rigvedi, Yajurvedi, others). The list is open: add new entries through review.
4. **Service area.**
   - Districts and talukas from the gazetteer.
   - Home-visit radius.
   - Whether online sankalp is offered.
5. **Availability calendar.** Weekly hours plus blocked dates. Muhurta-day demand is shown to the purohit.
6. **References.** Two references (name, phone, relation such as temple trust, guru, regular client). Staff call them and record notes. Approval needs at least one positive reference plus completed KYC.
7. **Temple-location rites.** A rite stated to be performed at a named temple can be listed only after the trust's written authorisation is uploaded and staff verify it. Without that the temple name is never shown.

### A3. Astrologer role
Unchanged steps (test, interview, rates, availability). Additions:
- **Intro sessions.**
  - The astrologer can opt in to offer first sessions to new customers at `intro_price_paise` (config, default 100 = ₹1) for at most `intro_minutes` (default 5). The astrologer earns nothing for intro minutes; the platform pays nothing.
  - Show the customer how many intro sessions they have left (one per customer across the platform).
  - Not built in this change: platform-paid free minutes.
- **AI disclosure.** Any AI-answered chat is labelled "AI" in the list and in the session header; it is never shown as a human astrologer.

### A4. One public "join as a service partner" page
1. **Page and languages.** Route `/join`, with `/mr/join` and `/hi/join` as the site's language pattern requires. The page is listed in the site navigation when the flag `partner_signup` is on. One page for all roles.
2. **Page content.**
   - **Who can join:** astrologer, purohit, or both.
   - **Benefits, from config, not hard-coded:** commission per role, weekly payout, customers come to you, fixed published rates, no remedy-selling pressure.
   - **Steps per role:** a short timeline.
   - **What we check:** KYC, references, test.
   - **Agreement summary and FAQ.**
3. **Form.** Role checkboxes (astrologer / purohit / both), then the shared identity steps once, then each chosen role's steps. Progress is saved so the applicant can stop and resume.
4. **Same flow in the app.** There is an entry point in the app menu, "Join as a service partner".
5. **Referral code per partner.** Who referred whom is recorded for marketing reports. Rewards are off until the owner sets them.

### A5. Purohit booking (home and online-sankalp)
1. **Customer flow.**
   1. The customer chooses a rite.
   2. The muhurta engine suggests dates when the rite needs one; the customer may also pick a date.
   3. The app shows approved purohits whose area, availability, rite and language match. They are sorted by distance, rating and price, with no paid placement.
   4. The customer books.
   5. Payment goes through the gateway (physical service; never store billing).
   6. The purohit accepts within `accept_hours`; otherwise the booking is offered to the next purohit or refunded.
2. **Contact and address.** Masked contact until the booking is confirmed. After confirmation the purohit sees the address and phone needed for the visit.
3. **Completion.** The purohit marks the booking done.
   - For online-sankalp and NRI bookings, a video or photo with the family's name and gotra sankalp is required, uploaded within 48 hours.
   - For home visits, the customer confirms completion.
4. **Rating and refunds.** The customer rates the booking. Refunds are in full if the rite was not performed or proof is missing. Cancellation follows rules shown before payment, and the platform carries the same charge when it cancels.
5. **NRI booking.** Payer and family address may differ. Times are shown in both the payer's time zone and the family's.
6. **Money.**
   - Commission per role comes from config (default 30%).
   - Dakshina is shown and paid out separately from the platform fee.
   - GST applies to the platform fee only.
   - TDS/TCS are config values with these defaults (approved by the owner; the CA confirms before launch):
     - TDS on e-commerce payouts: 0.1% (Income-tax Act 2025, s.393, formerly 194-O); no deduction for an individual partner with PAN whose yearly payouts stay within ₹5 lakh; 5% when no PAN is given.
     - GST TCS: 0.5% (CGST s.52), collected only when the company is registered as an e-commerce operator; otherwise 0.
     - Apply the same values to `config/consult.yaml` payout keys (`tds_bps`, `tds_no_pan_bps`, `tds_threshold_paise`, `tcs_bps`).

### A5A. Area marketplace: "service partners near me"
1. **One tab in the app and on the site:** "Astrologers and purohits in your area".
   - **Area.** The user picks a district/taluka. The default is the city of their profile; the device location is used only with permission.
   - **List.** Approved partners serving that area, with role filters (astrologer / purohit / both), rite, language, tradition, price range, rating and availability.
   - **Order.** Rating, distance and price. No paid placement until the owner decides, and any future paid placement must be labelled "sponsored".
2. **Partner card and profile page.** Show:
   - photo, roles, languages, experience, tradition, rites offered with prices, area, rating and reviews
   - verified badges (KYC, references, test passed): only the checks actually done, never "certified"
3. **Ways to connect, all inside the app** so the commission applies:
   - chat / voice / video session (astrologer role, existing flow)
   - appointment booking
   - **in-person consultation at the astrologer's place.** This is a new appointment type: the address is shown after booking, payment goes through the gateway as a physical service, and the commission per role applies.
   - puja / home-visit booking (A5)
4. **No direct contact before booking.** Phone numbers and addresses are shown only after a confirmed booking, and only what that booking needs. Chat moderation (Part E) blocks sharing them earlier.
5. **Public district pages for search engines.** For example `/astrologers/<district>` and `/purohits/<district>`, listing only partners who consented to a public listing. They are generated from the same data, with no fake or placeholder profiles. If a district has no partners, show "coming soon" and a "join as a service partner" link (A4).
6. **Commission per booking type** is set in config, default 30%. The partner dashboard shows it before the partner accepts.
7. **Admin:**
   - partners per district
   - unserved districts, i.e. searches with no results (used to target partner ads)
   - conversion from profile view to booking

### A6. Partner dashboard (one for both roles)
The dashboard shows:
- chat/call sessions and appointments
- puja bookings and the calendar
- earnings per role
- payouts
- ratings
- documents and agreement

## Part B. Family services

### B1. Ancestors' tithi and shraddha reminders
1. The user adds a deceased family member. Fields:
   - name and relation
   - either date, time and place of death, or a known tithi + paksha + lunar month
2. The annual shraddha tithi is the tithi prevailing at the time of death, observed in the same lunar month each year.
   - **Day rule.** The observance day is the day on which that tithi prevails during the Aparahna kala. Aparahna is the fourth of five equal parts of the daytime between local sunrise and sunset.
   - **Tithi in two days' Aparahna, or in neither.** Handle it as the Dharmashastra observance rules in `engine/festivals.py` do for Aparahna-vyapini tithis. If those rules do not cover the case, log an open question and show both candidate days with a note.
   - **Month system.** Configurable: amanta default, purnimanta selectable.
   - **Adhika masa.** Log an open question. Provisional default: observe in the nija (regular) month and show a note.
3. Mahalaya / Pitru Paksha day is the same tithi in the Pitru Paksha. Offer it only from the first anniversary onward. If the tithi is unknown, offer Sarva Pitru Amavasya.
4. **Reminders** go out 7 days and 1 day before, through the user's channels. Each one has a one-tap "book a purohit for shraddha" link (A5). The tone is respectful and calm, and the wording is reviewed by the owner.
5. **Testing.** Cross-check the computed dates against an independent panchang for at least 30 fixture cases. Store expected dates in an answer key under `tests/fixtures/`.

### B2. Family panchang and family board
1. **Per family member (profiles):**
   - chosen vrats and festivals from `engine/festivals.py`
   - tithi birthday (janma tithi each year, by the same lunar-month rule)
   - city / time zone, so each member's dates are computed for where they live (NRI members included)
2. **Family board.**
   - **One card per member:** current MD/AD/PD with dates, sade sati / ashtama shani status, the next change, and the next vrat and tithi birthday.
   - **Linking:** each card links to that member's full report.
   - **Privacy:** health and relationship details never appear on the board.
3. **Calendar view and reminders.**
   - A month view combining all members.
   - Reminders follow each member's settings and the PROMPT 16 caps.
4. **Consent.** Each adult member's own consent comes first (PROMPT 16 S6).

### B3. Baby name by birth nakshatra
1. From the baby's birth chart (`birth_panchang` avakahada), take the nakshatra pada and its traditional starting syllables.
2. **Names list.** Store it in `data/names/` (mr/hi/en). Each entry has the name, its meaning in Marathi and Hindi, its starting syllable, gender, and a source column.
   - Use only the team's own curated list or a source with a licence allowing reuse.
   - Never copy third-party name websites.
   - The owner reviews the list before release: `docs/review/names_list.md`.
3. **Shortlist screen.** Filters for syllable, gender and meaning. Shortlists can be shared with family by link. A "book a purohit for naming ceremony (barse)" link goes to A5.

## Part C. Wellbeing referral
1. **Detection.**
   - Scope: user messages in chat, question boxes and assistant input.
   - Method: a phrase list in mr/hi/en for acute distress or self-harm intent, in `config/wellbeing_phrases.yaml`. A qualified counsellor reviews it; log this as an owner task.
   - Matching: case and script tolerant; Devanagari and transliterated forms.
2. **On a match**, show a calm card. It holds Tele-MANAS 14416, emergency number 112, and a "talk to a counsellor" option when a counsellor partner is configured.
   - For that session, suppress all puja, gem and paid-remedy suggestions.
   - Show the astrologer a short note to respond with care and point to the card.
3. **What the app does not do.** It never diagnoses. It never stores the matched text outside the existing moderation log. It never sends marketing to that user for 7 days.
4. **Tests:** phrase matching in all three languages, suppression of remedy suggestions, and no marketing during the quiet period.

## Part D. Second opinion and prediction diary
1. **Second opinion.**
   - **Input.** The user pastes a claim another astrologer made (for example a named dosha, a yoga, a dasha prediction or a recommended remedy) and chooses the profile.
   - **Engine check.** The engine checks each named factor against the chart (mangal, kalsarpa, sade sati, named yogas, dasha periods, named house placements). For each it returns:
     - present / not present / depends on method;
     - the classical citation and the strength;
     - a full-sentence explanation.
   - **Paid remedies.** If the claim recommends a costly remedy, the answer explains which free practices the texts give for that factor. It never comments on the other astrologer as a person.
   - **Optional review.** A paid astrologer review is available when consultations are on; the price comes from config.
   - **Unrecognised claims.** Claims the engine cannot parse are shown as "not checked" with the reason. Never guess.
2. **Prediction diary.**
   - **Entry.** The user logs a prediction: source (this app, another astrologer, self), text, the window when it should happen, and the topic.
   - **Follow-up.** A reminder when the window ends asks "did it happen? yes / partly / no", with a note.
   - **Visibility.** The diary is private. The app's own predictions in the diary show the user how this app's guidance worked for them. Aggregate accuracy across users is computed only from opted-in, anonymised entries and is never published without owner approval.

## Part E. Chat safety and payment path
1. **Moderation.** Extend `moderation.py` for astrologer and purohit messages.
   - **Remedy-selling phrases.** Flag offers to sell or arrange pujas, gems, yantras or rituals for money outside the app. Flag them inside the app too, unless the customer asked first.
   - **Fear phrases.** Threats of harm, death or ruin unless something is bought.
   - **What happens.** A flagged message is held and sent to moderation. Repeat flags add strikes under the existing `strikes_to_suspend` rule.
   - **Phrase lists:** in `config/safety_phrases.yaml` (mr/hi/en), reviewed by the owner.
2. **Customer-side warning.** On the first session, show a short note: "Never pay anyone outside the app; report any pressure to buy remedies."
3. **Payment path for one-to-one real-time sessions.** Add a separate product `session_credit`.
   - **What it buys.** It can only pay for one-to-one real-time chat, voice or video sessions with a human. It is never usable for reports, subscriptions or any digital item.
   - **Routing.** Route it per platform in `config/billing.yaml`. Keep the current routes as the default.
   - **Owner switch.** Add a documented owner switch to send `session_credit` through the web gateway on Android (store policy for real-time services between two individuals) and on iOS (App Store guideline 3.1.3(d)). The owner has approved it: default **on** for Android and iOS. Keep the switch so it can be turned off at once if a store asks. Record the policy basis in `docs/STORE_BILLING.md`, and keep `session_credit` strictly limited to one-to-one human sessions so the exemption holds.
   - **AI chats.** AI-answered chats are never `session_credit`.
4. **Recording** stays off (`recording: false`). Refund decisions use the chat transcript (retention as configured).

## Part F. Admin
1. **Partner queues** per role: application, references (notes), test, KYC, temple authorisation, approve / reject / suspend per role.
2. **Rites catalogue editor** with min–max dakshina per rite.
3. **Booking monitor** for puja and home visits: acceptance, proof uploaded, disputes, refunds.
4. **Review screens** for the phrase lists (wellbeing, safety), the names list and the rites catalogue.
5. **Feature flags (all default off):**

   | Flag | Covers |
   |---|---|
   | `partner_signup` | partner registration and `/join` |
   | `purohit_booking` | purohit booking (A5) |
   | `area_marketplace` | area marketplace tab and district pages (A5A) |
   | `family_tithi` | ancestors' tithi reminders |
   | `family_board` | family panchang and board |
   | `baby_names` | baby names |
   | `second_opinion` | second opinion |
   | `prediction_diary` | prediction diary |
   | `wellbeing_referral` | wellbeing referral (default **on** once its phrase list is approved) |

## Part G. Tests and review
1. **Migration test.** Existing astrologer rows become partners with an astrologer role, and existing APIs return the same data.
2. **Role tests.** Approval per role; the "both" path; suspension of one role leaves the other active.
3. **Marketplace tests.** Area filter, no contact before booking, no listing without public consent, district page with zero partners.
4. **Booking tests.** Area, availability and language matching. Accept timeout and reassignment. Proof requirement for NRI/online. Refund rules. Masked contact before confirmation.
5. **Shraddha tithi answer key.** 30+ fixture cases including tithi in two days' Aparahna, tithi in neither, adhika masa, and an NRI time zone.
6. **Family board tests.** Per-member time zones, consent gating, no sensitive details on the board.
7. **Baby names tests.** Syllable mapping for all 108 padas against the traditional table, plus the source column present on every entry.
8. **Wellbeing and safety phrase tests** in three languages.
9. **Second opinion tests.** Each supported factor: present / not present / depends; unparsed claims are shown as not checked.
10. **Review pack.** In `docs/review/`: rites catalogue, names list, phrase lists, sample reminder texts in mr/hi/en, and screenshots of `/join` on phone and desktop.

## Output of this change
- **One PR:** code, migrations, config, tests, review pack, and an updated `PROGRESS.md`.
- **Flags stay off** except as stated.
- **Owner tasks** go at the end of the PR description:
  - rites catalogue and dakshina ranges
  - names list review
  - phrase list reviews (counsellor for wellbeing)
  - a lawyer's confirmation of the `session_credit` routing (already on by owner approval)
  - CA confirmation of the TDS/TCS defaults and of e-commerce operator GST registration
  - counsellor partner details
