# CHANGE ORDER — Vastu Shastra module (complete, detailed)

Build a complete Vastu Shastra module inside the kundli app, end to end, with multiple agents. Work non-stop: never wait for the owner; when something is not specified, choose the safest reasonable default, record it in `docs/OPEN_QUESTIONS.md` (question, default chosen, why, what it blocks) and continue. Do web research whenever a fact, rule, source, law or platform policy is needed; record every research item (question, findings with sources, decision, where applied) in `docs/RESEARCH.md`. Follow all standing rules: Section 0 and 0A of the Phase 2 master prompt (contracts first, tests, screenshots, feature flags, minimum tokens), `docs/KUNDLI_RULES.md`, the language style guides, the validator. Finish the whole module, then report.

Owner research behind this order: `docs/owner/RESEARCH_LOG.md` (entry "Can Vastu Shastra be added to the kundli app?") and the Claude Doc linked there.

---

## 0. Order of work and agents

1. **Lead agent** (you): write `docs/modules/vastu.md` (contract: API, DB, screens, flags, rule-library schema), split the work, own integration, run the full suite, write PROGRESS, open the PR and merge it when CI is green and review findings are fixed or logged.
2. **Source agent** (runs first, others wait for its rule list): builds the Vastu rule library from the texts (Section 2). Uses web research for translations, commentaries and Sanskrit verses.
3. **Engine agent:** geometry, mandala, compass maths, Ayadi, rule evaluation, scoring (`/engine/vastu`).
4. **Backend agent:** APIs, storage of plans and reports, PDF generation, marketplace category, flags.
5. **App agent:** all Flutter screens (web + Android), compass, floor-plan editor.
6. **Content agent:** Marathi, Hindi, English texts for every rule and screen, per the style guides.
7. **QA agent:** tests, answer keys, screenshots, end-to-end.
8. **Review agents** (fresh context, after build): astrology/vastu-source reviewer (every rule against its source), language reviewer, UI reviewer (1280, 390, 360, light/dark), security and privacy reviewer.
At most 5 agents at once; one owner per file path (AGENT_BOARD); agents return short results.

---

## 1. Sources (only these; nothing from memory)

Primary texts (public domain; OCR text in `docs/sources/vastu/`; PDFs on archive.org):
- Brihat Samhita of Varahamihira, English tr. N. Chidambaram Iyer (1884), chapter 53 "On House-building" — `docs/sources/vastu/Brihat_Samhita_Chidambaram_Iyer_1884.txt`; https://archive.org/details/bihatsahitvarah00iyergoog
- Mayamata, Sanskrit, ed. T. Ganapati Sastri, Trivandrum Sanskrit Series 65 (1919) — `docs/sources/vastu/Mayamata_Ganapati_Sastri_TSS65_1919.txt`; https://archive.org/details/in.ernet.dli.2015.552465
- Samarangana Sutradhara of Bhoja, Sanskrit, ed. T. Ganapati Sastri, GOS (vol. 1 1924, vol. 2 1925), vastu mandala chapters 11–15 — https://archive.org/details/in.ernet.dli.2015.486377 , https://archive.org/details/in.ernet.dli.2015.553641
- Manasara (P. K. Acharya's translation, read online only; do not copy its text into the repo — copyright status unknown): https://www.wisdomlib.org/hinduism/book/manasara-english-translation ; Ayadi shadvarga formulas Manasara IX 63–73 as summarised at https://www.wisdomlib.org/definition/ayadishadvarga

Rules:
1. Every rule in the library cites `text`, `chapter`, `verse` and a short quote of at most one line from the public-domain source; `verified: true` only when the verse was found and read in the source file or a scan; otherwise `verified: false` and the rule is shown with "traditional guideline" wording and never as a classical citation.
2. Where translations or texts disagree, record both readings in the rule (`variants`) and use the reading of the oldest primary text by default; log the disagreement.
3. OCR of the Sanskrit editions is poor: quote Sanskrit only after checking the scan page; record the page number.
4. Modern Vastu-book rules (popular 16-zone colour rules, mirrors, crystals, pyramids, "remedy products") are not classical: either leave them out or mark them `source_type: modern` behind a separate flag that is OFF by default.

---

## 2. Rule library (data, not code)

`content/vastu/rules/*.yaml`, one entry per rule:
```
id, category (site | slope | soil_test | shape | mandala | entrance | room_placement | water | trees | ayadi | muhurta | construction_order),
inputs (which plan facts it needs), condition (machine-readable), result_band (favourable | neutral | needs_attention),
text_id (per-language text key), basis {text, chapter, verse, page, quote, verified, variants[]}, source_type (classical | traditional | modern),
fear_rewrite (the positive, action-based wording that replaces any fear statement in the source)
```
Minimum coverage, from Brihat Samhita 53 (verified in the 1884 translation): 81-square (9×9) grid with 45 deities — 32 outer, 13 inner, Brahma on the central 9 squares (53.42–50); 64-square alternative (53.55–56); deity-to-body-part mapping (53.51–54); marma points and diagonals (53.57–58, 63–65); main-entrance effects for each of the 32 outer squares, 8 per side (53.71–75); obstructions opposite the entrance and door faults (53.76–81); corners and trees (53.83–87, 120–123); site tests — pit refill and water tests (53.92–93), lamp/flower and soil colour/smell tests (53.94–97); start of work at an auspicious hour (53.98); level of ground and slope (53.115–117); room placement — deity room NE, kitchen SE, utensil store SW, granary/treasury NW (53.118); water bodies by direction (53.119). Then add the matching chapters of Mayamata and Samarangana Sutradhara (mandala types 9/16/25/36/49/64/81, Brahmasthana, door positions, room order) with their verses.
Ayadi shadvarga (Manasara IX 63–73): aya = L×8 mod 12; vyaya = B×9 mod 10; riksha (nakshatra) = L×8 mod 27; yoni = B×3 mod 8; vara = P×9 mod 7; tithi = P×9 mod 30; amsha = P×4 mod 9 (L length, B breadth, P perimeter, in the chosen unit). Research and record: the meaning of each remainder value (12 aya results, 10 vyaya, 27 nakshatras, 8 yonis = directions, 7 weekdays, 30 tithis, 9 amsha), which are favourable, the rule "aya greater than vyaya", how the riksha must relate to the owner's (or spouse's) janma nakshatra, how a remainder of 0 is counted (provisional default: 0 = the last value of the cycle, logged), and the unit (hasta/kishku/prajapatya; length per text — a setting).

Fear statements in the sources (for example water in the east linked to "death of sons", 53.119) are never shown as predictions. Each gets a `fear_rewrite`: what to check and a practical, safe step, in the KUNDLI_RULES tone. The validator rejects death, disease, accident, poverty or "dosha will destroy" wording in any Vastu output.

---

## 3. Features (all behind `features.vastu.*` flags; free parts on, paid parts off until prices exist)

### 3.1 Property profile
- Property types: house, flat (apartment), plot, shop, office, factory/godown. Fields: name, address/city (geocoded lat/long for sunrise and magnetic declination), owner profile (link to an existing kundli profile for janma nakshatra; spouse optional), year built or planned, floor, facing of main entrance.
- Multiple properties per account; edit history; data export/delete like other profiles.

### 3.2 Direction (compass)
- Live compass from the phone magnetometer (Android) with calibration prompt (figure-8), accuracy indicator, warning near metal/electrical appliances, and "measure at 2–3 points and average" flow.
- True north vs magnetic north: apply magnetic declination for the location (World Magnetic Model; research the current model and its licence; record it). Show both values.
- Manual entry for web users (degrees or by marking north on the plan) and a "use map orientation" option from a satellite map tile provider only if its licence allows (research; else off).
- Zones: 8, 16 and 32 directions (32 = the 32 outer padas) with degree ranges documented in the contract.

### 3.3 Floor-plan input
- Upload an image or PDF of the plan, or draw a simple plan: outer boundary polygon, rooms as rectangles/polygons, labels from a fixed list (entrance, kitchen, puja room, master bedroom, bedrooms, toilet, bathroom, living, dining, store, staircase, water tank overhead, underground tank/borewell, septic tank, balcony, open space, parking, office/study, guest room).
- Mark the plan's north arrow; the app rotates the grid accordingly.
- Irregular plots: compute the centroid (Brahmasthana) of the polygon and show missing or extended corners against the bounding rectangle; record the method and its source.
- Multi-floor: one plan per floor; staircase and overhead tanks per floor.

### 3.4 Vastu Purusha Mandala overlay
- Draw the 9×9 (81) grid and the 8×8 (64) alternative over the plan, with the 45 deity names (Marathi/Hindi/English) per Brihat Samhita 53.42–56, the Brahmasthana, marma points and diagonals; the user can toggle layers.
- Compute which squares each room and the main entrance fall in.

### 3.5 Checks and report
- Evaluate every rule whose inputs exist; list "not checked — missing input" for the rest.
- Result per rule: favourable / neutral / needs attention, with the source citation in the technical part.
- Suggestions ladder, always in this order: (1) no-cost changes of use or arrangement (which room is used for what, furniture placement, keeping an area clean and open), (2) low-cost non-structural changes, (3) structural changes — only "consult a qualified architect/engineer and follow local building rules"; the app never advises breaking walls itself.
- No product selling inside Vastu suggestions; no claim that any remedy cures disease or guarantees wealth, children, marriage or success.
- Summary screen: counts by band, top 3 strengths first, then up to 5 things to look at, each with a practical step.

### 3.6 Site-selection and soil-test guide
- Interactive guide for plot buyers from BS 53.92–97 (pit test, water test, soil colour/smell, vegetation) and slope (53.115–117), as a checklist with the classical basis and plain-language "what this traditionally means"; marked as tradition, not geotechnical testing; add a line advising a soil test by a civil engineer before building.

### 3.7 Ayadi calculator
- Inputs: length, breadth (and height if a text uses it), unit (hasta / feet / metres with conversion to the chosen traditional unit), owner's janma nakshatra auto-filled from the linked kundli.
- Output: all seven values with their names, meanings, favourable/neutral flags, the aya > vyaya check and the riksha–janma nakshatra relationship.
- "Find dimensions": search nearby lengths/breadths (±10% in steps of the unit) that satisfy all favourable conditions; show a ranked list.

### 3.8 Muhurta for building
- Bhoomi puja / foundation, door fixing, griha pravesh (new, after renovation): reuse the existing muhurta module with the rules for these events from the sources it already uses (Muhurta Chintamani etc.); add BS 53.98 "start at an auspicious hour fixed by an astrologer" as the classical link; owner's kundli used for tara bala/chandra bala as the muhurta module already does.

### 3.9 Combined with the kundli (only where a source supports it)
- Owner's janma nakshatra in Ayadi (3.7) and muhurta (3.8).
- Any "favourable direction by lagna/dasha" logic is not classical (owner research found no source); do not build it unless research finds a classical source; if found, add it with citations behind its own flag, off by default.

### 3.10 Paid Vastu report (PDF)
- Sections: property details; plan with grid overlay image; compass reading and declination; rule results by category; Ayadi; muhurta windows; suggestions ladder; technical appendix with citations; disclaimer.
- Marathi, Hindi, English; same PDF design system and fonts as the kundli report; Devanagari checked on every page.
- Flag off until the owner sets a price.

### 3.11 Vastu experts in the marketplace
- New astrologer specialisation "Vastu"; the user can share a property (plan + results) with an expert in a session after consent; expert notes; same billing, moderation and refund rules as consultations; flag off with the rest of paid consultations.

### 3.12 Learn section
- Short original articles (3 languages): what Vastu is, the main texts, the mandala, the eight directions, Ayadi, how to use the app, its limits.

---

## 4. Wording, law and safety (enforced by validator and tests)

1. KUNDLI_RULES tone: benefit first, reason in brackets, positive, action-based; no fear.
2. Disclaimer on every Vastu screen and PDF: traditional guidance, not engineering, medical, legal or financial advice; not a guarantee.
3. Drugs and Magic Remedies (Objectionable Advertisements) Act 1954 and the Maharashtra anti-superstition and black magic Act 2013: no claim of curing or preventing illness, no magic remedies; research both texts and record what the app must never say (in `docs/COMPLIANCE.md`).
4. Building safety: structural suggestions only as "consult an architect/engineer"; respect local building bye-laws.
5. Privacy: floor plans and addresses are personal data — consent, export, delete, retention period setting; plans never shown to experts without per-session consent.

---

## 5. UI

- Entry from the home screen ("वास्तु" / "वास्तु" / "Vastu"), property list, property detail with tabs: Plan, Compass, Mandala, Checks, Ayadi, Muhurta, Report.
- Floor-plan editor usable on a 360-px phone: pinch-zoom, snap-to-grid, undo/redo, room label picker, autosave.
- Colours by meaning (green favourable, amber needs attention, grey not checked); numbers first; details behind expanders.
- Accessibility: font scaling to 130%, contrast AA, screen-reader labels for grid squares and rooms.
- Screenshots of every screen at 1280, 390, 360, light and dark in `docs/screenshots/vastu/`.

---

## 6. Tests and answer keys

1. Unit tests for: grid generation (81 and 64), square numbering and corner squares as BS 53.43 describes (verify the numbering in the text and record it), Brahma's central squares (BS 53.46–47 lists 31, 32, 33, 40, 41, 42, 49, 50, 51 in the 81 grid — verify), entrance square detection, centroid of irregular polygons, compass zone boundaries, declination correction, every rule condition, the validator's Vastu wording checks.
2. Ayadi answer keys (L, B in the chosen unit; P = 2(L+B); provisional rule remainder 0 = last value of the cycle — confirm from the source and update the key if the text says otherwise):
   - L 24, B 16, P 80 → aya 12, vyaya 4, riksha 3, yoni 8, vara 6, tithi 30, amsha 5.
   - L 25, B 17, P 84 → aya 8, vyaya 3, riksha 11, yoni 3, vara 7, tithi 6, amsha 3.
3. Sample properties (fictional) for end-to-end tests and the review pack: (a) 30×40 ft east-facing house in Pune with kitchen SE, puja NE, master bedroom SW; (b) 2BHK flat facing north-west with kitchen in NE; (c) L-shaped plot with the NE corner cut; (d) shop facing south. Owner profile: use the dummy profiles from the independent-review prompt (Rohan Deshpande for (a)).
4. End-to-end: create property → compass/north → draw plan → mandala → checks → Ayadi → muhurta → PDF (3 languages) → share with a dummy Vastu expert (demo mode).
5. Save outputs in `docs/review/vastu/` (PDF, Markdown, screenshots).

---

## 7. Review and finish

1. Run the four review agents (Section 0.8); every defect logged with ID, steps, expected vs actual, severity; fix critical and major ones with regression tests.
2. Update `docs/PROGRESS.md`, `docs/OPEN_QUESTIONS.md`, `docs/COMPLIANCE.md`, `docs/LICENSES.md` (magnetic model, map tiles, any new library), `docs/RESEARCH.md`.
3. Open the PR "Vastu module", merge it when CI is green.
4. Report to the owner in a short table: features built, rule counts (verified / unverified / by text), test counts, review defects found/fixed, open questions, PR link, screenshots folder.
