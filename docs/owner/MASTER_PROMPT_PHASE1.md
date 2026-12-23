# MASTER PROMPT — Kundli App, Phase 1 (Free Kundli: Web + Mobile)

Paste this whole message into the code session as ONE message. Do not split it.

---

## 0. Who you are and how you must work

You are building a production-quality Vedic astrology (kundli) application: a **web application** and a **mobile application (Android first, iOS-ready)** that share one backend. Phase 1 = the **free kundli**: the user enters birth details, current work/karma details and personal questions, and receives an accurate kundli with charts plus a positive, practical, easy-to-read analysis in **Marathi, Hindi or English**.

**WORK NON-STOP.** Carry this whole prompt through end-to-end, Step 1 to the final self-review, without stopping. Do not pause to ask the owner anything, do not wait for approval between steps, and do not end your turn with a question. Whenever you have a question or a decision you cannot take from this prompt: write it in `docs/OPEN_QUESTIONS.md` (the question, the provisional default you chose, and why), apply that default, and immediately continue with the next task. While tests, builds or installs run, work on the next independent task. Stop only when the definition of done in Section 13 is fully met; then report what was done and list the open questions.

Work rules (binding — follow every one, do not assume anything that is not written here):

1. Read this whole prompt before writing any code. Then create the documents listed in Section 2 FIRST, commit them, and only then start coding.
2. Never guess. If something is not specified, choose the safest reasonable default, write it in `docs/OPEN_QUESTIONS.md` (question + the default you chose + why), and continue working. Do not stop and wait for answers.
3. Do not add features, rules or astrology logic that are not written here or in the classical sources named here. Every astrology rule in code must name its classical source in a comment (e.g. `# BPHS ch. 7`).
4. All calculations are done by deterministic code. The AI (LLM) NEVER calculates anything — it only writes text from data you give it.
5. Self-review every diff before committing. Run all tests before every commit. Never commit secrets (API keys go in `.env`, which is git-ignored; ship `.env.example`).
6. Prove UI work with screenshots (desktop width 1280 and phone width 390) saved in `docs/screenshots/` with every UI commit. Numbers alone are not proof.
7. Keep a running log in `docs/PROGRESS.md`: what was built, what is tested, what is pending.
8. Use small, clear commits with English messages. Code, comments, docs and UI string keys are in English; user-visible text comes only from the translation files (Section 9).
9. When a step's acceptance criteria (written under each step) are not all met, the step is not done. Do not move on silently.

---

## 1. Technology stack (fixed — do not change without writing the reason in OPEN_QUESTIONS)

| Layer | Choice |
|---|---|
| Backend API | Python 3.12, FastAPI, Pydantic v2, Uvicorn |
| Calculation engine | Separate Python package `engine/` (no web code inside it) |
| Ephemeris | **Skyfield (MIT licence) + NASA JPL DE440s ephemeris file (public domain, ~32 MB, covers 1849-2150)** behind an **adapter interface** (`engine/ephemeris/`). The owner does NOT have a Swiss Ephemeris commercial licence, so **Swiss Ephemeris / pyswisseph must never be used in production code** (both are AGPL; using them in a public web service would force the whole app to be open-sourced). You write the Vedic layer yourself on top of Skyfield: Lahiri ayanamsa (and the other ayanamsas), sidereal conversion, ascendant, house cusps, mean/true lunar nodes, sunrise. You may use an MIT-licensed helper such as `openephem` or `ndastro-engine` ONLY after reading its LICENSE file and confirming it does not itself wrap Swiss Ephemeris; record the check in `docs/LICENSES.md`. Keep the adapter so a licensed engine can replace Skyfield later without touching other code. |
| Reference oracles (tests only) | `pyswisseph` and `PyJHora` as **dev/test dependencies only** (in `requirements-dev.txt`), used offline to produce expected values for the golden tests. They must never be imported by production code, never be in the production Docker image, and never run on the server. Add a CI check that fails if `swisseph` or `jhora` is imported anywhere outside `tests/` and `tools/`. |
| Database | PostgreSQL 16 (SQLAlchemy 2 + Alembic migrations) |
| Client apps | **Flutter** (one codebase for Web + Android; iOS build must compile but is not published in Phase 1). State management: Riverpod. Routing: go_router. |
| PDF | Server-side HTML → PDF with Playwright (Chromium). Templates in `backend/report_templates/` (Jinja2). |
| AI narration | Anthropic API (Claude). Model names are **settings**, not hard-coded: `LLM_MODEL_ANALYSIS` (default the Opus model), `LLM_MODEL_SIMPLE` (default the Sonnet model). Use prompt caching for the static rules block. |
| Deployment | Docker Compose on one Linux VPS (2 vCPU, 8 GB RAM, 100 GB disk): services `api`, `db`, `web` (Flutter web build served by Nginx), `nginx` (reverse proxy + Let's Encrypt). |
| CI | GitHub Actions: lint (ruff, flutter analyze), tests (pytest, flutter test), the AGPL-import check. |

Repository layout (create exactly this):

```
/engine            calculation package + its tests
/backend           FastAPI app, report generation, LLM layer, PDF
/app               Flutter app (web + android)
/docs              all documents (Section 2)
/deploy            docker-compose.yml, nginx conf, scripts, backup script
/tests/golden      golden test charts (JSON) and comparison tools
```

---

## 2. Documents to create FIRST (in `/docs`)

Create these files with the full content described. They are the permanent rulebook of this product; every later prompt and every AI output must follow them.

1. `docs/KUNDLI_RULES.md` — the analysis rules. Write all of the following points into it:
   - **Tone:** every analysis is positive, motivating and solution-oriented. The reader must finish the report confident and inspired to act. Karma (the person's own effort and action) is at the centre of growth, future and fortune; every section ends by guiding the reader toward action.
   - **No fear:** no red alerts, no fear words ("danger", "bad period", "dosha will ruin", "avoid at all costs"). A real challenge is written as guidance plus a solution (what to do, how to prepare). Never hide a fact; frame it constructively.
   - **Remedies are action-based:** yoga, meditation, deep breathing / pranayama, daily routine, discipline, study, journaling, service, Ayurvedic lifestyle habits. Never sell or recommend paid pujas, gemstones or rituals as a must. Never link any remedy to curing a disease.
   - **Never predict:** death, longevity, accidents, serious illness, divorce, or any medical/legal/financial outcome. No medical, legal or financial advice; suggest a qualified professional where relevant.
   - **Plain language first:** the reader is not learning astrology. Write the benefit / result first in plain words, then the astrological reason **in brackets**, short. Example pattern: "You will get strong support for your decisions (Jupiter-Mars in the house of intellect)."
   - **No jargon** of any trade (e.g. trading terms like options, leverage, intraday) for a general reader; use everyday words.
   - **Never judge from one factor.** Weigh together: natal promise, dasha (lord strength, functional role), transits (with Ashtakavarga bindus), and the person's current karma (work, effort, routine entered in the input form).
   - Sade Sati / Ashtama Shani are not automatically bad; a good dasha is not automatically good.
   - Dasha first, transit second.
   - House scoring ("गुणांकन") = Sarvashtakavarga (SAV) points per house (BPHS tables; total must be 337).
   - Birth-time sensitivity: if the lagna is within 1° of a sign border, tell the user calmly and once that a small time difference changes the lagna.
   - Use the person's name, never ambiguous pronouns in multi-person reports.
   - Colour meaning in reports: green = strength, amber = "pay attention / plan for it". Never red for a period or a person.
   - Every report ends with a short motivating message centred on karma.
2. `docs/language/MARATHI_STYLE.md`, `docs/language/HINDI_STYLE.md`, `docs/language/ENGLISH_STYLE.md` — one style guide per language, each containing:
   - Register: warm, respectful, simple, logical sentences; short sentences (under 25 words); one idea per sentence.
   - Address form: Marathi "तुम्ही/आपण" respectful plural; Hindi "आप"; English "you".
   - Purity rules: Marathi text must not mix Hindi words or Hindi grammar (e.g. use "आहे" not "है", "करा" not "करो", "मिळेल" not "मिलेगा"); Hindi must not mix Marathi forms; avoid unnecessary English words in Marathi/Hindi except well-known terms (PDF, app).
   - Numerals: Marathi and Hindi use Devanagari digits (०-९) in report text; English uses 0-9. Dates in the local format (e.g. २३ मार्च १९८९).
   - A **glossary table** of at least 80 astrology terms with the exact word to use in each language (planets, signs, nakshatras, houses with their meaning-names, dasha, antardasha, transit, yoga names, lagna, rashi, Shadbala, Ashtakavarga, retrograde, combust, exalted, debilitated, own sign, etc.). The same concept must always use the same word.
   - 10 good and 10 bad example sentences per language showing the rules (benefit first, reason in brackets, no fear, no jargon).
   - Logical consistency checks: no contradiction between sections; a period called favourable in one section must not be called difficult in another.
3. `docs/ARCHITECTURE.md` — the layout of Section 1, data flow, and why each choice was made.
4. `docs/DESIGN_SYSTEM.md` — the visual rules of Section 8.
5. `docs/PRIVACY.md` — what personal data is stored, why, for how long, and how the user deletes it (Section 10).
6. `docs/LICENSES.md` — every third-party library, font and data file used, with its licence and a one-line note that it is allowed in a closed-source commercial web service. Anything AGPL/GPL is allowed only in tests/tools and must be marked so.
7. `docs/OPEN_QUESTIONS.md`, `docs/PROGRESS.md` — empty templates.

**Acceptance:** all files exist, are complete (no "TODO" placeholders in KUNDLI_RULES or the style guides), and are committed before any code.

---

## 3. Step 1 — Calculation engine (`/engine`)

Build a pure Python package with typed inputs/outputs (Pydantic models) and no network calls. Implement:

1. **Time and place**
   - Input: civil date, civil time, place (name + latitude + longitude), optional explicit UTC offset.
   - Time-zone resolution: IANA zone from coordinates (`timezonefinder`) + `zoneinfo`. Add an **override table** for historical Indian civil time: Bombay Time (UTC+4:51) used in Bombay region until it was discontinued, Calcutta Time in Calcutta region until it was discontinued, and Indian **war time** (IST + 1 hour) during the Second World War period; take the exact switch dates from published references (cite them in code comments). When a birth falls in an ambiguous case, the API returns a flag so the app can ask the user which time standard was used.
   - Birth-time accuracy input: `exact`, `approximate_15min`, `unknown`. For `unknown`, compute the chart for 12:00 local and mark every lagna/house-based result as "time-dependent" (the report then uses Moon-sign-based analysis for houses).
2. **Positions:** sidereal longitudes of Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu (mean node by default; true node as a setting), Ketu; speed; retrograde flag; combustion (with the classical orb per planet, separate orbs when retrograde where classical sources give them); nakshatra and pada; sign; degree in sign.
3. **Ayanamsa:** Lahiri (default), plus KP, Raman, True Chitra as settings.
4. **Lagna and houses:** ascendant; whole-sign houses (default for analysis); Sripati / Bhava Chalit as a secondary view (cusps and which planets shift).
5. **Divisional charts:** D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60 (Parashari methods, BPHS).
6. **Dashas:** Vimshottari to 3 levels (Mahadasha, Antardasha, Pratyantar) with start/end dates; year length is a setting (365.25 default; 360 optional). Balance at birth from the Moon's nakshatra.
7. **Strength:** Shadbala (all six components + total in rupas + ratio to required rupas) and Baladi avastha. Implement from BPHS; compare with the oracle (Section 3, item 12).
8. **Ashtakavarga:** Bhinnashtakavarga for 7 planets (8 contributors including lagna) using BPHS tables, and Sarvashtakavarga per house. Assert total SAV = 337.
9. **Yogas:** a data-driven rule file (`engine/yogas/rules.yaml`) where each yoga has: name in 3 languages, condition, classical source, and whether it is present / absent / cancelled. Phase 1 set: Raja yogas (kendra-trikona lord combinations), Dhana yogas, Pancha Mahapurusha (from lagna and Moon), Gajakesari, Budha-Aditya, Neecha-bhanga, Vipareeta Raja, Kemadruma and its cancellation, Parivartana (with type), Chandra-Mangala.
10. **Jaimini basics:** Chara karakas (7-karaka scheme), Atmakaraka, Amatyakaraka, Karakamsa, Arudha Lagna and A2–A12.
11. **Transits:** current positions; Saturn and Jupiter transit relative to lagna and Moon; Sade Sati / Ashtama Shani status with dates; BAV bindus of the transiting planet's sign; double transit (Jupiter + Saturn touching the same house by occupation or aspect) for houses 7, 10, 11 and 2.
12. **Panchang** for the birth moment: tithi, vara, nakshatra, yoga, karana (sunrise-based day).
13. **Validation (mandatory):**
    - Build `tests/golden/` with at least 50 charts spread across eras (1900–2025), latitudes (south India to north India, plus 5 foreign cities), DST and war-time cases, and lagna-near-border cases. Generate expected values offline with the pyswisseph and PyJHora oracles (tests/tools only) and store them as JSON; production code is then checked against these stored values.
    - Tests compare: planet longitudes (≤ 0.01°), ascendant (≤ 0.01°), nakshatra/pada (exact), D9/D10 signs (exact), Vimshottari dates (≤ 1 day), SAV per house (exact), Shadbala total (≤ 2% — PyJHora's own docs say its Shadbala differs from Jagannatha Hora; record every difference in `docs/OPEN_QUESTIONS.md` rather than forcing a match).
    - The owner will later add charts verified by hand in Jagannatha Hora to `tests/golden/manual/`; the test suite must pick them up automatically.

- Accuracy target for the Skyfield engine vs the Swiss Ephemeris oracle: planets and ascendant within 0.01° (36 arc-seconds) for 1900-2100; Lahiri ayanamsa within 0.001°. Any case outside the target is listed in OPEN_QUESTIONS with the cause.

**Acceptance:** `pytest engine` passes; coverage of engine ≥ 90%; a CLI `python -m engine.cli --date ... --time ... --lat ... --lon ...` prints a readable summary; the AGPL-import CI check passes.

---

## 4. Step 2 — Rule-based findings (`/backend/findings`)

Convert engine output into a list of **findings** — small structured facts the narrator will use. Each finding:

```json
{ "id": "career_rajayoga_10th", "area": "career", "strength": 0.8,
  "polarity": "strength | attention", "plain_key": "career.rajayoga",
  "basis": {"planets": ["Jupiter","Mars"], "houses": [10], "rule_source": "BPHS ch. 41"},
  "timing": [{"from": "YYYY-MM-DD", "to": "YYYY-MM-DD", "dasha": "Jupiter-Mars"}] }
```

Areas: personality, career, money, learning/education, family, relationships, health-mind-routine (lifestyle only), each user question, and the 12-month plan. Rules:
- A finding is produced only when at least two independent factors agree (natal + dasha, or natal + strength, or dasha + transit). Single-factor observations are stored with low strength and may only be used as supporting detail.
- House strength for any area combines: SAV points of the house, house-lord placement and dignity, Shadbala ratio of the lord, occupants and aspects, D9 support. Write the exact formula and weights in `docs/ARCHITECTURE.md` and make the weights a config file, not hard-coded.
- Every "attention" finding must carry at least one action-based remedy key from `backend/findings/remedies.yaml` (yoga, meditation, pranayama, routine, study plan, journaling, etc.), never a paid ritual.

**Acceptance:** unit tests with fixed charts; every finding has a source; no finding without a remedy when polarity is "attention".

---

## 5. Step 3 — Input form (what the app asks the user)

Build a 4-step guided form (progress bar on top, back/next buttons, values kept if the user goes back, auto-save draft locally):

**Step A — Birth details**
- Full name (required).
- Gender (optional: male / female / prefer not to say) — used only for grammar in Marathi/Hindi.
- Date of birth (date picker + manual typing; day-month-year order in all languages).
- Time of birth (hour-minute with AM/PM or 24-hour per user preference) + accuracy selector: exact / approximately (±15 min) / I don't know.
- Place of birth: search box with autocomplete that accepts Marathi, Hindi and English names (city, town, taluka, village). Show the resolved place, district, state, latitude/longitude and time zone for confirmation. Use a local gazetteer table (GeoNames India dump + aliases) stored in the database; no paid geocoding API in Phase 1.
- After calculation, show: "Your lagna is ___ (__°)" and, if within 1° of a sign border, a calm note asking the user to confirm the birth time.

**Step B — Your work and daily life (karma profile)** — explain in one friendly line why we ask: "Your kundli shows possibilities; your daily work decides results. This helps us give practical guidance."
- Current main activity (single choice): job – government / job – private / business / farming / profession (doctor, lawyer, etc.) / student / homemaker / retired / looking for work / other (text).
- Field or job title (free text, optional).
- Working hours per day (slider 0–16) and days per week (1–7).
- Main responsibilities in one or two lines (free text, optional).
- Other regular activities (multi-select): side business, study/learning, farming, social work, sports/fitness, arts, spiritual practice, caring for family, other.
- Current goals (multi-select + text): career growth, new skill, business start, financial stability, education, health and fitness, family harmony, inner peace, other.
- Daily routine (optional): wake-up time, exercise/yoga habit (none / sometimes / daily), meditation habit (none / sometimes / daily).

**Step C — Your questions**
- Up to 5 questions (number is a setting), each with a category chip (career, money, education, family, marriage, health-lifestyle, business, other) and a free-text box (max 300 characters). Show 6 example questions in the selected language as tappable suggestions.
- Explain: "Each question gets its own detailed section in your kundli."

**Step D — Language, consent, generate**
- Report language: मराठी / हिंदी / English (default = app language).
- Consent (required checkboxes): I am 18 or older; I agree to the privacy notice (link) for storing my details to prepare the kundli; optional separate checkbox: "Use my anonymised data to improve the service" (unchecked by default).
- Disclaimer line: guidance for self-reflection and action; not medical, legal or financial advice.
- "Generate my kundli" button; then a friendly progress screen with 4 stages (calculating positions → studying strengths → writing your analysis → preparing PDF) and an estimated time.

Validation: clear inline messages in the chosen language; no submission with impossible dates/times; handle 29 February, midnight and noon correctly.

Users can save several profiles (self, family members) under one account; each profile has its own karma details and questions.

---

## 6. Step 4 — The kundli output (screen + PDF)

The result has two parts, in this order, both on screen (tabs or a long scroll with a sticky section menu) and in the PDF.

**Part 1 — Chart section (technical, kept accurate and clean)**
1. Header card: name, birth date/time/place, lagna, rashi, nakshatra-pada, current dasha, report language, generation date.
2. **North Indian lagna chart** (SVG; diamond layout; sign numbers in each house; planet abbreviations in the chosen language with markers for retrograde, combust, exalted). Toggle to South Indian chart. Also D9 and D10 charts, and Moon chart.
3. Planet table: planet, sign + degree, nakshatra-pada, house, lordships, dignity, strength note.
4. **SAV chart**: North Indian layout with the SAV points of each house in a circle — green ≥ 30, amber 25–29, light grey < 25 (never red); total 337 shown.
5. Shadbala bar chart (ratio to required; green ≥ 1, amber < 1).
6. House scores: 12 rows, each with SAV points, a 10-point score (from the config formula), and one plain line.
7. Yogas present (name + one plain line + source in brackets).
8. Dasha timeline (next 10 years) as a horizontal bar with the current period highlighted; Pratyantar list for the next 12 months.
9. Current transits table (Saturn, Jupiter, Rahu, Ketu) from lagna and Moon, with Sade Sati / Ashtama status written calmly.

**Part 2 — Plain-language analysis (the larger part)** — written by the AI narrator from the findings, following `docs/KUNDLI_RULES.md` and the language style guide:
1. Personality and strengths.
2. Career and work direction — connected to the karma profile (current job, hours, goals). Example: if the user works long hours in a government job, advice must fit that reality (what can be done in the time available).
3. Money and financial growth — habits and practical steps.
4. Learning and education (if relevant to goals).
5. Family and relationships.
6. Health, mind and daily routine — lifestyle only (yoga, meditation, pranayama, sleep, food habits), no diagnosis.
7. **Your questions** — one full section per question: a direct answer first (2–3 sentences), then detailed explanation, best and slower periods (with dates), practical steps, and **one or two real-life style examples** (Section 7, rule 6).
8. **Your next 12 months** — a month-by-month action plan timed by Pratyantar dasha and transits: what to focus on, what to prepare, one habit per phase.
9. Coming years — 4–6 phases up to 10 years ahead, one line each.
10. Closing motivational message centred on karma.

Format rules for Part 2: every point = benefit/result first in plain words → what to do → (astrological reason in brackets). Short paragraphs. No technical tables in Part 2.

**PDF:** A4, Devanagari-correct shaping (Chromium), fonts: Mukta or Noto Sans Devanagari / Noto Serif Devanagari (OFL licences; do not use any font without a licence that allows embedding — note: a Sakal Marathi option may be added later only after its licence is confirmed; record this in OPEN_QUESTIONS). Body text 15 pt bold for Devanagari, 13 pt for English; white background by default with multi-colour section headings; an optional "dark" PDF theme (deep navy background, light text) selectable by the user. Paragraphs justified, table cells left-aligned. Replace em/en dashes with "-" in Devanagari text. Page header: app name + person's name; footer: page number + short disclaimer. File name: `<Name>_Kundli_<lang>.pdf` (ASCII-safe).

---

## 7. Step 5 — AI narrator (`/backend/narrator`)

1. Input to the LLM (JSON only): engine summary, findings list, karma profile, the user's questions, language code, the relevant style-guide excerpt and glossary, and KUNDLI_RULES. Put the static parts (rules, style guide, glossary) first and mark them for **prompt caching**.
2. Output: strict JSON matching a schema (`sections[]` with `id`, `title`, `paragraphs[]`, each paragraph with `text` and `basis_refs[]` pointing to finding ids). Reject and retry once (with the validation error) if the JSON is invalid.
3. **Validator (code, mandatory):**
   - every planet, house number, sign, dasha name and date mentioned in the text must exist in the engine/findings data; otherwise regenerate that section;
   - banned-content check per language (fear words, death/disease/accident predictions, guarantees like "100%", paid-remedy pushing, medical/legal/financial advice) — lists stored in `backend/narrator/banned/<lang>.txt`;
   - language purity check (Marathi text must not contain listed Hindi-only words, and vice versa);
   - no contradiction: the same period may not be both "favourable" and "difficult".
4. Model routing: Part 2 sections 2, 3 and 7 (career, money, questions) and section 8 (12-month plan) use `LLM_MODEL_ANALYSIS`; the rest use `LLM_MODEL_SIMPLE`. Both are settings.
5. Real-life examples: the narrator may add short **illustrative** examples ("For example, a person in a similar situation who keeps a weekly study hour…"). They must be generic and clearly illustrative — never claim to be a real named person, never invent facts about the user, never use celebrities.
6. Cost and logging: record per report the model, input/output/cached tokens and cost in INR (exchange rate is a setting) in a `report_costs` table; show totals in the admin page.
7. Fallback: if the API fails, deliver Part 1 immediately and show "Your detailed analysis will be ready shortly"; retry in a background job (simple Postgres-backed job queue; no extra service).
8. Which parts are free and which are paid is an **owner setting** (`FREE_SECTIONS` list). Phase 1 default: everything free; do not build payments yet, but keep the setting and a placeholder "Premium" badge component.

---

## 8. Design — beautiful, friendly, attractive (Flutter app + Flutter web)

Write these rules into `docs/DESIGN_SYSTEM.md` and follow them exactly:

1. **Theme:** "calm night sky". Dark theme default: deep indigo-to-navy background gradient (#0F1226 → #1B1F4A) with a very subtle, slow-twinkling star field (max 60 stars, low opacity, turned off when the OS asks for reduced motion). Light theme available: warm white (#FBF8F3) with the same accents. Accent colours: saffron/gold (#E07A1F / #FFB74D) for primary actions, teal (#4DD0E1), soft green (#7BC67E) for strengths, amber (#E0A21F) for "attention". No red anywhere in astrology results.
2. **Typography:** Devanagari — Mukta (body) and Tiro Devanagari Marathi / Tiro Devanagari Hindi (headings); Latin — Inter. Minimum body size 16 sp on phone, 17 px on web; line height 1.5–1.6; a "larger text" toggle in settings (+20%).
3. **Layout:** mobile-first; content max width 1100 px on web with comfortable side margins; cards with 16 px rounded corners, soft shadow, 16–24 px padding; generous spacing; one primary action per screen.
4. **Home screen:** a hero card with a softly glowing lagna-chart illustration, one line of promise ("Your kundli, in your language, with clear guidance for action"), a big "Create free kundli" button, and below it "My kundlis" (saved profiles) and today's panchang card.
5. **Navigation:** bottom navigation on phone (Home, My Kundlis, Panchang, Settings); top navigation bar on web. Language switcher (मराठी / हिंदी / English) always visible in the top bar.
6. **Charts:** drawn as crisp SVG/CustomPainter, readable on a 360 px wide phone, pinch-zoom on phone, tap a planet to see a short explanation sheet.
7. **Micro-interactions:** smooth page transitions, skeleton loaders, the 4-stage progress screen with a gentle animated mandala; all animations ≤ 300 ms and disabled under reduced motion.
8. **Accessibility:** WCAG AA contrast in both themes, screen-reader labels on every icon and chart, tap targets ≥ 48 px, no information carried by colour alone (add icons/labels).
9. **Empty, error and offline states** designed and translated (friendly illustration + one clear action).
10. Before each UI commit: screenshots at 390 px and 1280 px, both themes, all three languages for at least the home, form and result screens; check overflow, cut-off text and contrast.

---

## 9. Languages (Marathi, Hindi, English)

1. Flutter: `flutter_localizations` + ARB files `app_mr.arb`, `app_hi.arb`, `app_en.arb`. Every visible string comes from ARB. Backend report templates use the same keys (`backend/i18n/{mr,hi,en}.json`).
2. Missing-key test: CI fails if any key exists in one language and not in the others.
3. Planet, sign, nakshatra, house and yoga names come only from the glossary (Section 2, item 2), shared by app and backend from one source file (`docs/language/glossary.json`) — generate code from it; never type these names by hand elsewhere.
4. Number and date formatting per language (Devanagari digits for mr/hi report text).
5. The narrator receives the matching style guide; the validator applies the matching banned/purity lists.

---

## 10. Privacy, security, accounts

1. Accounts: sign-in with phone OTP or email OTP (use a provider-agnostic interface; implement email OTP via SMTP in Phase 1; phone OTP provider is an OPEN_QUESTION). Guest mode allowed: guest kundlis are kept on the device and deleted from the server after 7 days (setting).
2. Data stored: name, birth details, karma profile, questions, generated report. Encrypt birth details and questions at rest (application-level encryption with a key from `.env`).
3. "Delete my data" button in Settings: deletes all profiles and reports for the account immediately and confirms on screen.
4. Privacy notice page in 3 languages (plain words): what we collect, why, how long, how to delete, contact email (setting).
5. Do not send personal identifiers to the LLM: send first name only (for grammar) and no phone/email.
6. Rate limiting on generate endpoint; input size limits; HTTPS only; secure headers; no secrets in the repo.

---

## 11. Backend API (FastAPI) — minimum endpoints

- `POST /api/v1/places/search?q=` — gazetteer autocomplete (mr/hi/en names).
- `POST /api/v1/charts/preview` — birth details → lagna, rashi, nakshatra, time-zone flags (fast, no LLM).
- `POST /api/v1/kundli` — full input → job id.
- `GET /api/v1/kundli/{id}` — status + Part 1 data + Part 2 sections when ready.
- `GET /api/v1/kundli/{id}/pdf?theme=light|dark` — PDF.
- `GET /api/v1/panchang/today?lat=&lon=` — today's panchang card.
- Auth endpoints; profile CRUD; delete-my-data.
- `GET /api/v1/admin/stats` (admin only) — report counts, average generation time, LLM cost totals.
OpenAPI docs enabled in development only.

---

## 12. Deployment (`/deploy`)

1. `docker-compose.yml` with `api`, `db`, `web`, `nginx`; health checks; restart policies; volumes for Postgres data and generated PDFs.
2. `deploy/setup_vps.sh`: one script that installs Docker, sets the firewall (22, 80, 443), creates the `.env` from `.env.example` (prompts for values), obtains Let's Encrypt certificates and starts the stack. It must be one consolidated script the owner can paste once.
3. Nightly backup script for Postgres (keep 14 days) + PDF folder.
4. Android: build a signed release AAB (keystore path/passwords from `.env`, never committed); document the Play Console upload steps in `docs/RELEASE.md`. Flutter web build served by Nginx at the root domain; API at `/api`.
5. Resource target: the whole stack must run on 2 vCPU / 8 GB RAM; limit Chromium PDF workers to 2 concurrent.

---

## 13. Order of work and definition of done

1. Docs (Section 2) → commit.
2. Engine + golden tests (Section 3) → commit.
3. Findings (Section 4) → commit.
4. Backend API skeleton + DB + auth + gazetteer (Sections 10, 11) → commit.
5. Flutter app: design system, home, 4-step form, result screens with charts (Sections 5, 6 Part 1, 8, 9) → commit with screenshots.
6. Narrator + validator + PDF (Sections 6 Part 2, 7) → commit with a sample PDF in each language saved in `docs/samples/`.
7. Deployment scripts (Section 12) → commit.
8. Final self-review: run every test, generate 3 sample kundlis per language from the golden set, read them against `docs/KUNDLI_RULES.md` and the style guide, fix anything that breaks a rule, update `docs/PROGRESS.md` with what is done, what is tested and what remains.

Phase 1 is done only when: all tests pass in CI; web and Android builds run; a user can complete the form in each language and receive the full kundli on screen and as PDF; the validator passes on all sample reports; screenshots and sample PDFs are in `docs/`; and OPEN_QUESTIONS lists every decision the owner must take.
