# PROMPT 14 — Change Order: detailed patrika (full kundli report, 55-70 pages)

Read fully before starting. Same working rules as PROMPT 10–13 (multiple agents, non-stop, log questions with provisional defaults in `docs/OPEN_QUESTIONS.md`, minimum tokens, general rules only, one PR, merge yourself after CI green + review). Branch from main after PROMPT 13 is merged.

**Why.** Market leaders' downloadable patrikas run to 55-60 pages. Ours run to 10-15 because the report template shows only a curated subset. The engine already computes most of what a full patrika needs: 16 vargas, BAV/SAV, shadbala parts, Yogini and Char dasha, Jaimini, manglik, kalsarpa, panchang, varshaphal and sade sati. Those results are never printed. The aim is a full reference patrika that is at least as complete as the market leaders, while keeping what we already do better: source citations, two-sided verdicts, dated windows, no fear language.

**Scope rule.** Add a new report type, "Detailed patrika" (mr: विस्तृत जन्मपत्रिका, hi: विस्तृत जन्मपत्रिका, en: Detailed Birth Chart Report), next to the existing report. Do not shorten or replace the existing question-focused report.
- General rules for every chart, in all three languages.
- Every number in it comes from the engine, never from a narrator or LLM.
- Every interpretive sentence comes from the rule library: id, source chapter.verse, paraphrase, two-sided.
- Done means: engine additions, template, validator, tests, sample PDFs, and the PROMPT 08 dummies plus 300 random births regression.

## D1. Report structure (target 55-70 A4 pages; section order fixed; each section starts on a new page)
1. **Cover and contents.** Name, birth data, place with coordinates, ayanamsa value, report date, and a clickable table of contents.
2. **Basic details.** Birth panchang and avakahada chakra, per PROMPT 10 B1: vaar from local sunrise, tithi, nakshatra-pada, yoga, karana, varna, vashya, yoni, gana, nadi, paya, rashi and nakshatra lords.
   - Sunrise/sunset, local mean time, sidereal time and ayanamsa.
   - Ghatak chakra (unfavourable month, tithi, day, nakshatra, prahar, lagna for the Moon sign) only from a cited source.
   - A "favourable" table (numbers, days, colours, stones) only if a cited classical or traditional source exists, labelled "traditional". If no source can be found, log a question and leave it out.
3. **Main charts.** Lagna chart, Moon chart and Navamsa in the user's chosen style (north/south/east), plus a planet table:
   - sign and degree, nakshatra-pada, nakshatra lord and sub-lord, house, lordships, dignity, combust/retrograde, D9 sign;
   - the birth-time sensitivity note (existing).
4. **Shodashvarga.**
   - All 16 varga charts, four per page: D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60 (BPHS ch.6-7).
   - A summary table: planet × varga sign, and the count of own/exalted vargas per planet (vimshopaka). Each varga page has one line on what it signifies (BPHS ch.6).
   - Varga lagnas that change within ±5 minutes of birth time are marked.
5. **Friendships and aspects.**
   - Natural, temporary and five-fold (panchadha) maitri chakra (BPHS ch.3).
   - Graha drishti table, planet to planet and planet to house, with full and partial aspect values (BPHS ch.26).
6. **Strength.**
   - Shadbala table with all six parts and their sub-parts, total in rupas, required minimum, ratio and rank, plus a bar chart (BPHS ch.27).
   - **Bhava bala** for all 12 houses (BPHS ch.27): new engine work.
   - Ishta/Kashta (BPHS ch.28) and baladi/jagradadi avasthas (BPHS ch.45).
7. **Ashtakavarga.**
   - BAV for each planet as charts.
   - **Prastara tables**: contributor rows (each planet and lagna) × 12 signs, for each planet. This is new output; the BPHS method uses lagna, not Rahu, as the eighth contributor.
   - SAV chart and table; trikona and ekadhipatya shodhana and pinda (BPHS ch.66-69) if the engine has them, otherwise log the gap.
   - House-wise SAV verdicts (existing rule BPHS 72).
8. **Yogas and doshas.** Every yoga in the rule library, marked formed / partly formed / not formed with strength and source (PROMPT 10 B6, PROMPT 12).
   - Manglik with all cancellation rules and the house-counting convention used. If traditions differ (e.g. 2nd house counted or not), state both.
   - Kalsarpa; gandanta / abhukta mula and the other inauspicious-birth conditions with their remedies from BPHS ch.85-96. Tone stays positive and action-based, per KUNDLI_RULES.
9. **Dashas.**
   - Vimshottari: mahadasha table and full antardasha tables for all mahadashas.
   - Pratyantar tables for the running and the next two mahadashas.
   - Yogini dasha; Jaimini Char dasha, stating the method variant used.
   - **Dasha phala**: for every mahadasha and antardasha in the person's life span, the rule-library text (BPHS ch.52-60). Show supporting and weakening clauses side by side, with "met / partly / not met" (PROMPT 11 S2, PROMPT 13).
10. **Jaimini.**
    - Chara karakas, karakamsha, swamsha.
    - Arudha padas A1-A12 and upapada (BPHS ch.29-30).
    - Karakamsha results (BPHS ch.33) with the D9/D1 basis stated.
11. **Sade sati and Ashtama Shani table.** Every episode from birth to age 100: each phase with start and end dates including retrograde returns, and Saturn's BAV in each sign.
    - Text says plainly that sade sati is not bad by itself, and weighs dasha and BAV (KUNDLI_RULES).
12. **Transits now.** All nine planets: house from lagna and from Moon, BAV bindus, vedha, plus the next 12 months of ingresses.
13. **Varshaphal** for the current year (existing engine): muntha, year lord, mudda dasha.
14. **Life areas by house.** One page per house (12 pages):
    - house sign, lord and its placement, occupants, aspects, SAV, bhava bala, karaka;
    - the applicable rule-library results from BPHS ch.12-24 and the bhava-lord placement verses;
    - two-sided, with a net line.
    - This replaces the generic "lagna phal / nakshatra phal" pages of other products with chart-specific, cited text.
15. **Planet by planet.** One half-page per planet: sign and house results (BPHS, Phaladeepika ch.8, Saravali planets in signs/houses), dignity, avastha, functional nature for the lagna, and dasha periods it rules.
16. **Remedies.** Only cited remedies (BPHS ch.84 and the dasha-chapter remedies) plus yoga, pranayama and routine; positive wording.
17. **KP and Lal Kitab modules: owner decided to include both.** Both are ON by default in the detailed patrika. Each sits in its own section after Remedies, with its own heading saying it is a separate system, and both can be switched off in settings.
   - **KP (Krishnamurti Paddhati).**
     - Placidus cusps.
     - Each planet and cusp with sign lord, star lord and sub lord, using the 249 sub divisions in Vimshottari proportions.
     - Significators table: planet-wise and house-wise, four levels.
     - Ruling planets at the report time.
     - KP ayanamsa stored as a setting, and shown on the page.
     - The method follows K.S. Krishnamurti's KP Readers. The method itself is not copyrightable; write the rules in your own words and do not copy text.
     - Golden tests: compare cusps and sub-lords with an independent KP implementation for dummy charts. Write the tolerance in the test file.
   - **Lal Kitab.**
     - Source: the Lal Kitab volumes of Pt. Roop Chand Joshi (1939-1952; the 1952 edition is the final compilation). He died in 1982, so the text is under copyright in India until the end of 2042.
     - Never reproduce its verses or remedy text. Each rule is one record: own-words paraphrase, edition and page number, condition, result, remedy.
     - The owner will supply the source pages privately. Store them outside the public repo (never commit scans or text). Until the pages arrive, ship the engine part with rule records marked "pending source" and the section hidden. Log this as an owner input.
     - Engine part: the Lal Kitab chart, which is the lagna chart read with fixed houses (Aries = 1st house) per the method. Planet-in-house results; "sleeping" planets and houses; pakka ghar; debts (rin) conditions; varshphal table by age per the book's own year chart.
     - Remedies: only those the book gives, shown as optional, low-cost, positive actions; no fear wording. Never present a remedy as guaranteed, and never advise buying anything expensive.
18. **Glossary and method page.** Ephemeris, ayanamsa, node type, house system, dasha year length; sources list with editions.

## D2. Engine additions
1. Bhava bala (BPHS ch.27): bhavadhipati bala, bhava dig bala, bhava drishti bala, and the other parts the text gives, with unit tests.
2. Maitri chakra (natural, temporary, five-fold).
3. Prastara ashtakavarga contributor tables (store per contributor, not only totals).
4. Graha drishti values: planet to planet, and planet to house cusp (sputa drishti already exists in shadbala, so reuse it).
5. Nakshatra sub-lord (KP) and Placidus cusps, behind the optional module flag.
6. Ghatak chakra data table, only from a cited source.
7. Full sade sati / ashtama shani episode list from birth to age 100 (extend `transits.py`).
8. **Dig bala guard:** assert 0 ≤ dig bala ≤ 60 for every planet in every chart. A known oracle (PyJHora) returns 120 − x for some planets, so the golden comparison must keep the existing correction and add the assertion.

## D3. Presentation rules
1. Numbers first. Tables in a consistent style; the meaning colours are green = strong/favourable, amber = medium, red-orange = weak. Long explanations go into a collapsible block (web/app) or a smaller-font note (PDF).
2. Each section opens with a 2-3 line plain-language "what this page tells you" box, in the user's language.
3. Charts are SVG, readable when printed in black and white. Planet abbreviations and markers (retrograde, combust, exalted, debilitated) appear on every chart page with a legend.
4. A phone layout check is required: tables scroll horizontally, nothing is cut off, contrast is good.
5. No fear wording anywhere. The validator scans every phrase of the new texts in all three languages against the existing banned-phrase list.
6. Page count: report it per sample; warn if under 50 or over 80 pages for a full-life report.

## D4. Tests and review
1. Golden numeric tests for the new tables: maitri, bhava bala, prastara, drishti, sade sati episodes, KP cusps. Check them against an independent oracle (PyJHora or Jagannatha Hora exports for public test charts or dummy data only). Tolerances must be written in the test file.
   - Never commit any real person's birth data or report. Reference patrikas from other products, if any are used, stay outside the repo.
2. Section-completeness test: every D1 section is present, no table is empty, and every interpretive sentence carries a rule id.
3. Regression: the PROMPT 08 dummies and 300 random births render without error in all three languages. Record the page counts.
4. Review pack: 10 sample detailed patrikas per language in `docs/review/samples/detailed/`, with page screenshots of each section (desktop and phone), for the owner and an astrologer to review.

## Output of this change
- PR description: section-by-section page counts for the dummy samples, the new engine functions with tests, the optional-module flags and their defaults, and open questions.
