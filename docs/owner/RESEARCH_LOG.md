# Kundli app - research log

## Q: Free alternative to the Swiss Ephemeris commercial licence (CHF 700) - 22 Dec 2026
Findings:
- Swiss Ephemeris: licence choice (AGPL or Professional) must be made before distributing software or activating a public service; AGPL requires the whole project under AGPL/compatible. https://www.astro.com/swisseph/swephinfo_e.htm
- Skyfield: MIT licence. https://pypi.python.org/pypi/skyfield
- JPL DE440/DE440s: no copyright/usage restriction (public domain). https://ssd.jpl.nasa.gov/planets/eph_export.html
- openephem: MIT, built on Skyfield, validated to arcseconds vs Swiss Ephemeris, Lahiri sidereal support. https://pypi.org/project/openephem/
- ndastro-engine: MIT, Skyfield-based Vedic engine (lagna, Rahu/Ketu, 16 ayanamsas). https://pypi.org/project/ndastro-engine/
- VedAstro core credits SwissEphNet / Swiss Ephemeris (licence chain not clean for closed SaaS). https://sourceforge.net/p/vedastro/code
- vedic-astro-engine-lite: Skyfield-based but AGPL/commercial dual licence (not free for closed SaaS). https://pypi.org/project/vedic-astro-engine-lite/1.0.0/
Decision: production engine = Skyfield + JPL DE440s + own Vedic layer (optional MIT helper after licence check). pyswisseph/PyJHora only as offline test oracles. Accuracy target 0.01 deg vs Swiss Ephemeris.
Applied: MASTER_PROMPT_PHASE1.md section 1 (Ephemeris, Reference oracles), docs/LICENSES.md requirement, golden-test accuracy target.

## Q: Phase 2 scope — what astrology apps offer, store payment rules, Indian law for a consultation marketplace - 23 Dec 2026
Findings:
- Market features (AstroTalk, InstaAstro, Anytime Astro, AstroCaller, AstroTime, My Pandit listings): wallet recharge + per-minute chat/call/video with astrologers, live sessions, free kundli, kundli matching, panchang, daily/weekly/monthly/yearly horoscope, first consultation free or Rs 1, remedies store, pooja booking, AI astrologer, verified astrologers via interviews. https://apps.apple.com/in/app/theastrotalk/id1208433822 , https://apps.apple.com/us/app/-/id1547565515 , https://apps.apple.com/mw/app/anytime-astro-live-chat-talk/id1536125164 , https://apps.apple.com/in/app/astrocaller-online-astrologer/id1482630971
- AstroTalk iOS sells wallet recharges as in-app purchases. https://apps.apple.com/us/app/-/id1208433822
- Apple 3.1.3(d): real-time person-to-person services between two individuals may use payment methods other than IAP; one-to-few / one-to-many must use IAP. https://developer.apple.com/forums/thread/723322 . Apple treats asynchronous text consults (reply later) as digital, IAP required. https://origin-devforums.apple.com/forums/profile/satek/replies
- Google Play: Play billing required for in-app digital goods/services; not for physical goods/services; Play billing must not be used for peer-to-peer payments. https://support.google.com/googleplay/android-developer/answer/10281818 , https://support.google.com/googleplay/android-developer/answer/9858738 . No explicit live-consultation exemption found → treat consultation wallet as digital on Android unless legal review says otherwise (open question).
- Google Play user choice billing in India: alternative billing alongside Play billing, service fee reduced by 4%. https://support.google.com/googleplay/android-developer/answer/13306652
- Razorpay Route: split payments to Linked Accounts (marketplace one-to-many), deferred settlement, reversals and refunds. https://razorpay.com/docs/payments/route/
- DPDP Rules 2025 notified 13/14 Nov 2025; consent, notice, security, breach intimation, retention, data principal rights effective 13 May 2027. https://pib.gov.in/PressReleasePage.aspx?PRID=2190655 , https://sg.linkedin.com/in/rick-kuus
- Drugs and Magic Remedies (Objectionable Advertisements) Act 1954 prohibits advertising remedies claimed to have magic qualities for specified diseases/purposes. https://www.indiacode.nic.in/handle/123456789/1412
- GST: digital/online services in India at 18% (supplier and recipient in India: normal GST). https://www.charteredclub.com/?p=14514 . Exact tax treatment (TCS/TDS for marketplace) = accountant decision.
Decision: Phase 2 master prompt includes marketplace (chat/call/video, wallet, per-minute billing, payouts via Route), free astro features, paid reports, subscriptions, store as optional flag, admin, support, compliance; payment routing per platform rules with owner/legal open questions; no health-cure remedy claims; DPDP-ready consent.
Applied: MASTER_PROMPT_PHASE2.md

## Q: Can Vastu Shastra be added to the kundli app? - 24 Dec 2026
Findings: Brihat Samhita ch. 53 (Iyer 1884 tr., verified in text): 81-square grid with 45 deities (53.42-56), main-entrance effects by square (53.71-82), room placement NE deity room / SE kitchen / SW utensils / NW granary-treasury (53.118), level ground (53.116), pit soil test (53.92), auspicious hour by astrologer (53.98); no link to owner's nakshatra in ch. 53. Ayadi shadvarga (Manasara IX 63-73, via wisdomlib): aya L*8/12, vyaya B*9/10, riksha L*8/27, yoni B*3/8, vara P*9/7, tithi P*9/30, amsha P*4/9; riksha matched to owner's nakshatra (boloji). Market apps: VastuScan, CA Vastu, AI Vastu Compass, vastufy, Krish Vastu, Vastu Feng-Shui. Limits: no scientific evidence; classical fear statements (e.g. 53.119); Drugs and Magic Remedies Act 1954; Maharashtra Act 2013 (magic remedies for ailments criminalised; consulting astrologers exempt).
Decision: feasible as a module (compass, floor-plan check, Ayadi calculator, griha pravesh muhurta, paid PDF, expert category) with a rule library carrying basis + verified flag; positive wording; no structural advice.
Applied: Claude Doc https://claude.ai/artifact/QvGQBUhVgjTHv3hEnsujWi ; texts in trade-data research/books/vastu/.

## Q: PROMPT 10 A8/B4 - which factors answer each question type, from which texts - 25 Dec 2026
Findings (text read in the OCR copies):
- BPHS (Santhanam): 7.1-8 use of vargas (D4 fortunes, D7 sons, D9 spouse, D10 position, D24 learning); 11 house meanings (7th travel and trade, 10th profession and foreign residence, 3rd journey, 4th lands); 15, 16, 18, 21 house effects; 32.31-34 house karakas; 41 wealth; 46-47 dashas; 84 graha appeasement (mantra counts, charity). https://archive.org/stream/ParasharaHoraSastra/BrihatParasharaHoraSastraVedicAstrologyEbook_djvu.txt
- Phaladeepika (Sastri 1950): 2.28 grains, 2.29 gems, deities of planets; 5.1-8 profession (10th occupant, navamsa lord of the 10th lord); 10.13-14 timing of marriage; 12.25-28 timing of children; 26.2 good transit houses from the Moon. https://archive.org/details/phaladeepika-2nd-ed.-1950-by-v-subrahmanya-sastri
- Not found in the texts checked (marked secondary): D4 as property chart, 12th/9th and Rahu for foreign travel, Mars as land karaka, Mercury as trade karaka, weekday fasting, name mantras, "gomed"/cat's eye. Saravali and Jataka Parijata were not consulted.
Decision: docs/narrator/QUESTION_MAP.md (verdict thresholds and window scoring are our own conventions) and docs/narrator/REMEDIES.md (no animal, gold or weapon gifts; no fear results; gem line off by default).
Applied: docs/narrator/.
## Q: Rules for the Part B report sections (PROMPT 10) - 25 Dec 2026
"Secondary" = only secondary sources seen; chapter numbers of BPHS follow Santhanam and were taken from contents listings, verses not checked.
- Vaar from local sunrise; tithi, yoga, karana: Surya Siddhanta ch. 2 (already in the engine). Checked against Swiss Ephemeris.
- Varna, vashya, yoni, gana, nadi: the tables already used for guna milan (Muhurta Chintamani tradition, secondary). Yoni and gana agree with PyJHora.
- Paya: by the Moon's house from the lagna (1,6,11 gold; 2,5,9 silver; 3,7,10 copper; 4,8,12 iron). Secondary (astrology sites); no classical text found. A nakshatra-based method also exists; no agreed table found.
- Vimshottari: BPHS ch. 46, 51. D9, D10: BPHS ch. 6-7.
- Mangal dosha houses 1,2,4,7,8,12 from lagna, Moon, Venus, and the cancellations: secondary only. A Muhurta Chintamani verse is quoted by one site (Mars in 4th/7th in Aries/Cancer); not verified in a primary text. Lists differ widely between schools.
- Kalsarpa: later tradition, not in BPHS (owner's statement in PROMPT 10; no primary source found). Full/partial definitions: practitioner convention only. PyJHora's test (sign based, full only) agrees with `basis: sign`.
- Sunapha, Anapha, Durudhara, Adhi: Brihat Jataka ch. 13, BPHS ch. 36-37. Vesi, Vosi, Ubhayachari: BPHS ch. 38. Amala: BPHS ch. 36. Vasumati, Saraswati, Shakata: Phaladeepika ch. 6. All secondary (listings and transcriptions).
- Yoga strength points and thresholds: the factors are those of PROMPT 10 B6; the weights are our own, not classical.
Links: https://archive.org/download/BPHSEnglish/BPHS%20-%201%20RSanthanam.pdf ; https://jagannathhora.com/mangal-dosha-cancellation-rules/ ; https://www.drikpanchang.com/jyotisha/mangal-dosha/mangal-dosha-calculator.html ; https://www.anytimeastro.com/blog/astrology/meaning-of-paya-in-astrology/

## Q: PROMPT 11 rule data (bhava lords, nakshatra, Jaimini, avastha) - 26 Dec 2026
Read in OCR copies (results paraphrased, translators' wording not copied):
- BPHS (Santhanam): 24.1-144 lord of each house in each house, 24.145-148 strength and contrary results; 33.2-8 karakamsha signs; 45.3-4 Baladi avasthas and their share of results; 6.24-26 nakshatra deities. 29, 30, 32 read for Arudha, Upapada and karaka definitions. https://archive.org/stream/ParasharaHoraSastra/BrihatParasharaHoraSastraVedicAstrologyEbook_djvu.txt
- Brihat Jataka 16.1-14 (V. Subrahmanya Sastri translation): Moon in the 27 asterisms. https://archive.org/details/BrihatJataka2ndEd.ByVSubrahmanyaSastri
- Not found: results by house for Arudha Lagna, Upapada, A7, A10; results by planet for Amatyakaraka and Darakaraka; lagna or Sun nakshatra results. These records are `unverified` or absent.
Applied: content/rules_classical/{bhava_lords,nakshatra,jaimini,avastha}.yaml.
## Q: PROMPT 11 S2 - antardasha and pratyantar results - 26 Dec 2026
Findings (text read in full): BPHS (Santhanam translation, OCR copy) ch. 52-60, antardasha results for all 81 mahadasha/antardasha pairs, and ch. 61 verses 2-82, pratyantar results by antardasha lord and pratyantar lord. https://archive.org/stream/ParasharaHoraSastra/BrihatParasharaHoraSastraVedicAstrologyEbook_djvu.txt
- Verse ranges stored per record are those of the whole pair's passage; verse numbers are as printed in that copy (OCR).
- Ch. 52 v.12-13 of Venus/Surya is noted by the translator as wrongly worded; not used as a condition.
- The text's remedies (japa, donations, worship) and death predictions are not carried over; 2nd/7th lordship is worded as a health-care point.
- Where one result has several alternative conditions, the data holds one record per condition with the same text.
Applied: content/rules_classical/antardasha.yaml, pratyantar.yaml.

## Q: PROMPT 12 B - verification of the 64 unverified Jaimini rules - 26 Dec 2026
Read in the OCR copy of BPHS (Santhanam translation): ch. 29 v.1-37 (Bhava Padas), ch. 30 v.1-43 (Upa Pad), ch. 31 v.1-18 (Argala), ch. 32 v.1-37 (Karakatwas), ch. 33 v.1-99 (Karakamsha); also searched the rest of the text (ch. 39, 40 mention Arudha and Amatya Karaka). https://archive.org/stream/ParasharaHoraSastra/BrihatParasharaHoraSastraVedicAstrologyEbook_djvu.txt
- Verified: 0 of 64. No rule was corrected, since the text states no result for these conditions.
- Arudha Lagna, Upapada, A7, A10 by house from the lagna (48 rules): not given. Ch. 29 reads houses counted from the Arudha Lagna (29.8-29) and the Darapada relative to it (29.30-37); ch. 30 reads the 2nd and other houses from the Upapada; 40.11 speaks of the 9th house's pada only.
- Amatyakaraka and Darakaraka by planet (16 rules): not given. 32.13-17 defines the karakas; 40.1-6 reads the Amatyakaraka by conjunction, dignity and kendra/kona, not by planet.
- The engine's pada exceptions agree with 29.4-5.
- Effect: the 64 stay `unverified`; engine/depth lists them in `unverified_rule_ids`, shown only in the astrologer's consultation view. The 12 karakamsha sign rules (33.2-8) are the only Jaimini rules in customer reports; their guidance is in content/guidance/jaimini.yaml.
Applied: engine/depth/natal.py, backend (consultation workspace), content/guidance/jaimini.yaml.

## Q: PROMPT 12 - repeated-sentence score with the condition clause taken out - 26 Dec 2026
Measured with tools/interchangeability.py on 50 random charts, one fictional person. Stripped = bracketed reason and leading clause removed; numbers, months, names, planets, signs, nakshatras and houses marked. A sentence is shared when more than 20% of charts print it.
- Before (origin/main): stripped mr 63.2%, hi 64.3%, en 63.3%; raw 0.3%, 0.4%, 0.3%.
- After: stripped mr 11.9%, hi 13.9%, en 13.0%; raw 1.2%, 3.1%, 1.7%. Counted clause by clause (B383): 27.7%, 29.8%, 29.5%.
Applied: backend/narrator, content/guidance, config/depth.yaml (`max_stripped: 15`). Open points: B370 to B378.

## Q: PROMPT 13 C1 - BPHS rules for career, trade and wealth - 26 Dec 2026
Read in the OCR copy of BPHS (Santhanam translation): ch. 11, 13 (part), 21-24, 28, 29-34, 35-42, 44 (v.1-6), 45, 47, 48, 70, 72; ch. 52-60 clauses on trade, profession, employer and parts of a period. https://archive.org/stream/ParasharaHoraSastra/BrihatParasharaHoraSastraVedicAstrologyEbook_djvu.txt
- 338 records in content/rules_career/bphs.yaml, definitions in content/rules_career/definitions.yaml. Paraphrases only: the translation is under copyright (docs/sources/career/README.md).
- 7th = trade (11.8), 10th = livelihood (11.11), 11th = income (11.12), 2nd = wealth (11.3). Service is not named under the 6th (B400).
- Karakamsha: 33.2-8 and 13-18 give trades by sign and planet; 33.57-60 reads the 10th from karakamsha (benefic gains, malefic harm, Mercury and Venus business). The text does not say which chart to count in (B401).
- No rule found for exalted in the rasi chart but debilitated in navamsa (B402).
Applied: content/rules_career/, backend/tests/test_rules_career_bphs.py.
## Q: PROMPT 13 C1 - career and trade rules from the texts other than BPHS - 26 Dec 2026
Read in OCR/e-text copies on archive.org (table and licence notes: docs/sources/career/TEXTS.md): Brihat Jataka ch. 10; Saravali ch. 13, 22-27 (trade clauses), 30, 33, 34; Phaladeepika ch. 5, 6, 8, 16, 19, 20; Jataka Parijata ch. 15, 18; Uttara Kalamrita kanda 1 sections 4-6; Hora Sara ch. 10, 12, 18, 22, 23.
- 192 records in content/rules_career/{brihat_jataka,saravali,phaladeepika,jataka_parijata,uttara_kalamrita,hora_sara}.yaml. Many are simplified to one of the text's alternative conditions.
- Verse numbers are as read from OCR; Hora Sara numbers are inferred from the verse markers before each translation.
- The texts agree on the method: navamsa lord of the 10th lord, counted from lagna, Moon and Sun.
- Harsh, caste-based and death predictions were not carried over; adverse results are worded as care points.
Applied: content/rules_career, docs/modules/career.md (added condition keys). Open points: B420 to B424.
## 2026-12-26: KP and Lal Kitab for the detailed patrika (PROMPT 14)
- Question: can both be included, and under what source rules?
- Findings: Lal Kitab = five volumes, 1939-1952, by Pt. Roop Chand Joshi (1898-1982); 1952 edition 1,173 pages is the final compilation; vol. 3 (1941) is on archive.org (Wikipedia "Lal Kitab"; Wikipedia "Pandit Roop Chand Joshi"). Indian copyright = author's life + 60 years, so protected to end of 2042: paraphrase only, no text reproduction. KP: method by K.S. Krishnamurti (KP Readers); methods are not copyrightable, so the rules are written in own words.
- Decision: owner approved both, ON by default, switchable off. Lal Kitab source pages to be supplied privately by the owner (not committed). Applied in PROMPT_14 item 17.

## 2026-12-27 — Subscription service: periodic dasha/transit updates (WhatsApp, email)
Question: can paid/annual subscribers get personalised dasha/transit updates by WhatsApp and email; delivery cost, rules, competitors, what the app already has.
Findings:
- WhatsApp Cloud API: per-message billing since 1 Jul 2025; India marketing ~Rs 0.8631, utility/auth ~Rs 0.115 (+18% GST) (Meta pricing page via Interakt/MyOperator rate pages); INR billing mandatory by 31 Dec 2026; explicit opt-in; limits 250 → 2,000 (verified) → auto-scaling; astrology not a restricted category. Periodic horoscope/dasha content likely categorised marketing; renewal/report-ready notices can be utility. Sources: developers.facebook.com/docs/whatsapp/pricing, .../new-template-guidelines/, business.whatsapp.com/policy.
- Email: Amazon SES $0.10/1,000; Brevo free 300/day; Gmail bulk-sender rules (SPF, DKIM, DMARC, one-click unsubscribe, spam <0.3%).
- Payments: RBI e-mandate framework (21 Apr 2026): no AFA up to Rs 15,000, pre-debit notice ≥24 h; Razorpay 2% + GST; Cashfree UPI AutoPay Rs 7.5 + Rs 5/15 per debit. GST on astrology 18% (SAC 999799) — confirm with CA.
- DPDP Rules 2025 notified 14 Nov 2025; notice/rights/retention rules apply ~May 2027; separate consent per purpose/channel.
- Competitors (AstroSage, Astrotalk, AstroYogi, Clickastro, GaneshaSpeaks): per-minute chat, pujas, gems; no proactive own-chart dasha subscription found. Closest: align27 ($79.99/yr, English). Common complaints: wallet pressure, generic readings, undisclosed AI, hard cancel.
- Repo: accounts, money/ (Razorpay, Play), notify.py outbox, alerts.py (MD/AD/transits, no pratyantar), consent routes exist; WhatsApp/push only log; plan prices null; flags off.
Decision: proposed plans Rs 499 / 999 / 1,799 per year (owner to decide); phases: engine+app+email → WhatsApp → payments → growth.
Applied: owner report (Claude Doc "Kundli app subscription service"); future PROMPT_16 after owner decisions.

## 2026-12-27 — Astrologer chat/call, puja booking, gemstone store as services
Question: how to offer per-minute consultation, online puja and certified gems ethically.
Findings: Astrotalk FY26 revenue Rs 1,823 cr (consults Rs 1,657 cr, store Rs 166 cr, ads Rs 823 cr) (openthemagazine.com); per-minute Rs 10–200 (inc42.com/?p=424056); no public commission %; refund models (astrotalk.com refund policy; astroyogi.com/moneyback-guarantee); closed-system PPI needs no RBI authorisation (rbi.org.in FAQ 126) — wallet paying third-party astrologers to be checked by CA; TDS 194-O 0.1%. Puja: Sri Mandir 50+ temples, pooled pujas, ~25% platform share (inc42 AppsForBharat); CCPA fined Amazon over unauthorised temple prasad (inc42.com/?p=569454). Gems: labs GII/IGI/GIA/IIGJ, synthetic-as-natural fraud (rapaport.com), fake rudraksha (hinduismtoday.com); GST 3% polished / 0.25% rough (tallysolutions, confirm CBIC). Rules: E-Commerce Rules 2020, Dark Patterns Guidelines 2023, Drugs and Magic Remedies Act 1954, ASCI/CCPA penalties, Maharashtra anti-black-magic Act 2013 (fear and miracle claims).
Decision (defaults, owner to confirm): 30% commission on chat and puja, 3 free minutes, pay-per-session first, own-network priests/temples with written consent, gems later (rudraksha/mala first), only lab-certified stones. App already has consult/ and store/ modules (flags off).
Applied: owner report Claude Doc https://claude.ai/artifact/RjKiycQQT6FYBiffd42DoC ; future PROMPT_17.

## 2026-12-27 — Deep review of the subscription and chat/puja/gems reports + new-services market gaps
Review findings (applied to both owner reports and PROMPT_16):
- Store fees were missing: Google Play 15% on auto-renewing subs (user-choice India −4 pts) — support.google.com/googleplay/android-developer/answer/112622, /13306652; Apple 15% only with Small Business Program — developer.apple.com/app-store/small-business-program/. Net per Rs 999 plan: web ~785, Android ~655–675, iOS ~678.
- Annual renewal median 25% (revenuecat.com); astrology paid install median Rs 112 (attributionbenchmarks.com/benchmarks/astrology/); Astrotalk ads 45% of revenue.
- WhatsApp: per-user marketing caps (India 2/24h, error 131049) — developers.facebook.com .../marketing-templates/per-user-limits/; service replies charged after 1,000/month from 1 Oct 2026.
- DPDP: Rules 3, 5–16 from 13 May 2027; family members separate consent; verifiable parental consent for minors.
- Apple 4.3(b) fortune-telling saturated category.
- Chat: Android wallet recharge routed to Play would pay 15% on the astrologer share; Play exempts 1:1 services between two individuals (support.google.com/googleplay/android-developer/answer/10281818), Apple 3.1.3(d). Free minutes not built and cost Rs 90/user; recording off; LiveKit already used; TDS now s.393 IT Act 2025; GST TCS 0.5%; puja facilitation fee taxable (Maharashtra AAR); GIA coloured-stone report from Rs 7,110.
- Safety: block phone/UPI in chat, no off-app remedy selling (Divine Talk Rs 12.21 lakh case); temple pujas only with trust authorisation (Trimbakeshwar complaints).
New-service gaps (owner proposal doc https://claude.ai/artifact/DvcKzCeVNapCkcpgPfFakc): family shraddha/tithi reminders, personalised Marathi family panchang, nakshatra baby names, mental-health referral (Tele-MANAS 14416), second-opinion + prediction diary, verified purohit network with fixed prices, NRI remote puja for parents, krishi panchang (nakshatra + IMD), career = kundli + aptitude + counsellor; later vastu for rentals, senior mode, Ayurveda routine, pilgrimage planning, funeral-rites partners, marriage counselling, courses. Avoid: temple ticket resale, matrimony marketplace, holding donations, certification claims.

## 2026-12-27 — Shraddha tithi observance rule (for PROMPT 17 B1)
Finding: annual shraddha is kept on the tithi of death in the same lunar month; the observance day is the one where that tithi prevails during Aparahna (afternoon, 4th of 5 day parts), not the sunrise tithi; calendars show "tithi dwayam" and "sunya tithi" cases; Pitru Paksha shraddha only after the first year; unknown tithi → Sarva Pitru Amavasya. Sources: onlinejyotish.com/astrology-tools/shraddha-tithi.php ; drikpanchang.com/utilities/tithi/hindu-shraddha-tithi-calculator.html ; drikpanchang.com shraddha tithi pages. Adhika masa handling not verified — logged as open question in PROMPT 17.
Decision: unified service-partner registration (astrologer/purohit/both, owner's idea), area marketplace with in-app booking and commission (owner's idea). Applied: PROMPT_17_PARTNERS_FAMILY_TRUST.md.
