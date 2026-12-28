# PROMPT 18 — Change Order: complete patrika (~100 pages), the premium report

Read fully before starting. The working rules of PROMPT 10–17 apply:
- multiple agents as the work needs;
- non-stop work, with open questions logged with provisional defaults;
- minimum tokens;
- general rules only (no names, dates or single charts in rule text; cases go in answer keys);
- one PR, with an independent review before merge (PROMPT_RUNNER).

Branch from main after PROMPT 17 is merged.

**Purpose.** Add a third report type, the **complete patrika**, of 95–105 A4 pages. It keeps every section of the detailed patrika (PROMPT 14) and the karma/personality rules (PROMPT 15). It adds the life-question chapters customers actually ask about:
- career and foreign settlement
- income streams, business and trading
- marriage and family
- wealth and investment timing
- their own questions
- a 15-year timeline

It is written so a reader understands their own life and what to do: full sentences, guidance under every weak factor, no fear, no guarantees.

The three report types stay side by side, chosen by the user or the plan:
- standard (existing)
- detailed (PROMPT 14)
- complete (this)

## C1. Inputs added to the order form (all optional, saved to the profile)
1. Education, profession, years of experience, and current role and employer type (job / business / both).
2. Family business, if any (type, who runs it), and whether the native wants to join or expand it.
3. Country of residence and whether the native lives, or plans to live, abroad.
4. Marital status, spouse's profession, children (count and birth years).
5. Trading or investing experience: none / learning / practising / active, with years.
6. Up to five past life events with month and year (for example first job, marriage, move abroad, a child's birth, a business start). They are used for method validation (C5).
7. Up to five questions in the user's own words.

## C2. Structure and page budget (fixed order; each top-level section starts on a new page)
The page budget is per section and stored in `config/report_complete.yaml`, so the owner can tune it.

| # | Section | Pages |
|---|---|---|
| 1 | Cover and clickable contents | 2 |
| 2 | **At a glance**: one table of verdicts with key dates (career, promotion, foreign settlement, income, business, trading, marriage, children, property, health routine, current and next dasha) | 2 |
| 3 | Basic details: panchang and avakahada (PROMPT 14 D1.2) | 2 |
| 4 | Main charts and planet table | 2 |
| 5 | Shodashvarga: 16 charts plus summary table, with varga lagna birth-time sensitivity | 3 |
| 6 | Friendships and aspects | 2 |
| 7 | Strength: shadbala with graha yuddha, bhava bala, ishta/kashta | 2 |
| 8 | Ashtakavarga: BAV, SAV and prastara, showing both the BPHS-text table and the common table where they differ | 3 |
| 9 | Yogas and doshas: formed / partly formed / broken rows in full; all "not formed" yogas merged into one row; later-tradition items labelled | 3 |
| 10 | Dashas: Vimshottari MD/AD, pratyantar of the current MD, Yogini, Chara | 4 |
| 11 | Dasha phala: every AD from 20 years before the current age to age 85, with BPHS antardasha-chapter conditions checked | 4 |
| 12 | Jaimini | 1 |
| 13 | Sade sati and ashtama shani table | 1 |
| 14 | Transits now (all nine planets) | 2 |
| 15 | Varshaphal | 1 |
| 16 | **Personality chapter**: PROMPT 15 K3A in full, with factor cards | 11 |
| 17 | **Career, promotion and foreign settlement** (C3.1) | 6 |
| 18 | **Income streams, business and trading** (C3.2) | 8 |
| 19 | **Marriage and family** (C3.3) | 5 |
| 20 | **Wealth, property and investment timing** (C3.4) | 3 |
| 21 | Health, mind and daily routine: Ayurvedic lifestyle, yoga, pranayama; no medical claims | 2 |
| 22 | Life areas by house: 12 houses, two-sided analysis | 10 |
| 23 | Planet by planet: nine planets | 8 |
| 24 | **Your questions** (C3.5) | 4 |
| 25 | **15-year timeline** (C3.6) | 2 |
| 26 | Remedies (C4.4) | 3 |
| 27 | KP (separate system, can be switched off) | 2 |
| 28 | Lal Kitab (separate system, paraphrase only, can be switched off) | 2 |
| 29 | Method, sources and glossary | 1 |

## C3. New chapters: content rules
1. **Career, promotion and foreign settlement.**
   - **Career strength:** the 10th house and its lord, the D10, the karakamsha, A10, the livelihood planet (Brihat Jataka ch.10 and Phaladeepika ch.5), and the strongest planets.
   - **Promotion windows:** dated AD/PD windows. A window needs AD+PD lords signifying 10/11/6/2, plus the Jupiter–Saturn double transit on the 10th or its lord's sign.
   - **Foreign settlement yoga:** strength STRONG / GOOD / MODERATE / WEAK, with every factor listed (12th lord in 10th/9th/lagna, 4th lord and 4th house afflictions, Rahu's house and dispositor, 9th/12th links, the dasha sequence).
   - **Dated windows** for going abroad, settling (permanent-residence-type windows) and possible return. Duration of stay is stated as a dasha-based tendency.
   - **Comparison:** whether money grows more in the homeland or abroad.
   - **Never** discuss visa or immigration rules.
2. **Income streams, business and trading.**
   - **Every income stream the chart supports, ranked.** Each comes with its reason and timing: profession, family business (and its expansion), own practice or consultancy, trading as trade, property/rent, and others the chart shows.
   - **Business yoga:**
     - which kind of business;
     - partnership or own business; a partnership always means sharing skills and roles in writing, never pooling money;
     - learning → small start → scale phases, with dates.
   - **Stock-market trading.** Treat it as व्यापार (KUNDLI_RULES 3A). Phases: learning → practice → results. Weak factors (for example the Moon with Rahu, a combust Mercury, inconsistency) each carry a factor card. Wording is scale-neutral ("a sudden increase in position size beyond your current level").
   - **Income timeline** for the next 15 years.
3. **Marriage and family.**
   - **Spouse and marital happiness:** the 7th house and lord, upapada and 2nd from UL (BPHS 30), darakaraka, the D9, Venus/Jupiter, and A7 against AL. Write it respectfully; friction points are framed as what to manage (money, family, communication).
   - **Spouse's career support:** judged from the native's chart, saying so.
   - **Children:** the 5th house, D7, the 5th lord, Jupiter.
   - **Family moves and home.**
   - **Not in the printed report:** extramarital or "outside the home" content. If the user asks such a question, answer only in C3.5 as a tendency with verses. Never give a count. Never put it in the At-a-glance table. Keep it out of shared or family views.
4. **Wealth, property and investment timing.**
   - **Asset types the chart suits**, with planet/house reasons: own skill, long-term saving, property and land, gold, business capital, market as trade.
   - **Dated windows** for property purchase and investments, and consolidation periods (for example ashtama shani).
   - A fixed note that this is astrological guidance, not financial advice, and that a licensed adviser should be consulted.
5. **Your questions.** Each user question gets:
   - the direct answer first;
   - the chart reasons (verses);
   - dated windows;
   - what to do.
   Questions outside astrology are answered by what the chart can say, with that limit stated. No laws or rules of any government.
6. **15-year timeline.** One table merging every dated window from C3.1–C3.4 and the dasha phala. Each row is marked as opportunity, plan ahead or care. No fear words.

## C4. Quality rules (validators run on every complete patrika)
1. **Language rules.** Full-sentence rule (PROMPT 15 K1). Factor-card coverage (K2). Personality before verdicts (K3). Scale-neutral wording.
2. **Method validation.**
   - If the user gave past events, check each against the timing method (AD/PD lords plus double transit) and show a small "your life events" table: event, period running, factors that fired.
   - Apply forward only the factors that fired on the past events; log which ones.
   - If none fired, say so and lower confidence on forward dates.
3. **Birth-time sensitivity.** Compute the minutes to the next varga lagna change for D9, D10, D7, D24 and D60. Give a varga lower weight when it changes within ±5 minutes, and say so once.
4. **Remedies.**
   - Only remedies a cited classical text gives, plus yoga, pranayama and routine.
   - Add a weekday only when the cited verse itself names one (BPHS 84 names none).
   - No gem selling inside the report.
   - Low-cost options first.
5. **Dates.** Every date in DD-MM-YYYY with a source period (AD/PD or transit). No invented dates.
6. **Page budget.** Render the PDF and count its pages.
   - If it is outside 95–105, adjust content, never font size: cap list lengths in houses/planets, filter far-past and far-future dasha rows, and merge not-formed yogas, by section priority from config.
   - The body font stays at the house size.
   - The page count is a CI check on the answer-key charts.
7. **Cross-check fields.** Include an optional "compare with another provider" input for the user's other report values (lagna degree, Moon nakshatra, dasha balance). Show matches or differences with the reason (for example dasha year length or ayanamsa).

## C5. Architecture
1. **New report builder** `report_complete`. Reuse the PROMPT 14 sections, the PROMPT 15 personality and guidance libraries, and the PROMPT 13 career/trade engine. Do not fork them.
2. **Chapter generators** for C3.1–C3.6. Each is a pure function from the chart, profile inputs and the date to structured content (verdict, reasons with citations, windows, actions, factor cards). The narrator renders them in mr/hi/en.
3. **Window engine.** One shared function lists AD/PD windows filtered by the target houses plus double-transit confirmation. C3.1, C3.2, C3.4 and C3.6 all use it; do not reimplement it per chapter.
4. **Cost.**
   - Rules mode works fully without an LLM key.
   - The LLM mode stays optional and off by default.
   - Generation time is under the existing report time limit; queue the job if needed.
5. **Plans:** the complete patrika is a paid item. Price and plan mapping come from config (owner decides). It is available to the Seva Plus and Family subscriptions at a discount set in config.

## C6. Tests and review
1. **Answer-key charts.** Six fixtures:
   - job in homeland;
   - lives abroad;
   - family business;
   - active trader;
   - married with children;
   - birth time near a varga cusp.

   For each, the expected verdict direction per chapter and the expected windows (±1 PD) go in `tests/fixtures/complete/`.
2. **Validator tests** for C4.1–C4.7, including the page-count check (95–105) on all six fixtures.
3. **Privacy tests.** Extramarital content never appears outside C3.5. The At-a-glance table never carries it.
4. **Review pack.** Put in `docs/review/complete_patrika/`:
   - full PDFs of the six fixtures in Marathi;
   - one fixture in Hindi and one in English;
   - screenshots of the order form on phone and desktop.

## Output of this change
- One PR: `report_complete` builder, chapter generators, shared window engine, order-form inputs, config, validators, tests and the review pack. Update `PROGRESS.md`.
- Flag `report_complete` (default off).
- Owner tasks: price and plan mapping; review of the six fixture PDFs.
