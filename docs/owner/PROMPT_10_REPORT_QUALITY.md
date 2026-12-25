# PROMPT 10 — Change Order: report correctness, narrator quality, new report sections

Read this whole file before starting. Work non-stop with multiple agents; log any question in `docs/OPEN_QUESTIONS.md` with a provisional default and continue. Use minimum tokens (Section 0A of MASTER_PROMPT_PHASE2.md applies). One PR for Part A, one PR for Part B; merge each yourself after CI green + review pass.

**Scope rule (most important).** Every item below is a GENERAL rule for every chart, every language (mr/hi/en) and every report type (free, paid, questions, PDF, web, app). Do not special-case any profile. A fix counts as done only when:
1. a validator check or test enforces it for all charts;
2. it passes on the full regression set — all golden profiles, the PROMPT_08 dummy profiles and edge cases, plus at least 300 randomly generated births (dates 1900–2050, many latitudes incl. high latitudes, births near sunrise/sunset/midnight, near sign/nakshatra boundaries, during retrogression and combustion);
3. it holds in all three languages.

Before fixing, write `docs/review/REPORT_AUDIT.md`: scan the regression set and list every instance of each defect class below, so the fix is shown to cover all of them, not one example.

---

## Part A — Fix these defect classes

A1. **Truncated periods.** No period (mahadasha, antardasha, pratyantar, sade sati, transit window) may show the report window's edge as its end date. Always show the period's real start and end; if it runs past the window, show the real end and mark "continues". Test: for every period in every report, the displayed end equals the computed end.

A2. **Dasha level names.** Every period must be named by its full level: महादशा / अंतर्दशा / प्रत्यंतर दशा (and hi/en equivalents), written as "शनी महादशा – बुध अंतर्दशा", never just "बुध दशा" when it is an antardasha. Applies to tables, the "coming years" section, the monthly plan and question answers. Validator: any dasha mention must carry its level.

A3. **One source of truth for windows.** Favourable / initiative / caution windows are computed once per report by one function and every section reads from that result. No section may compute or print a different version of the same window. Validator: the same window label never appears with two different date ranges in one report.

A4. **Report-date correctness.** Anything described as "current" (dasha, pratyantar, transit, sade sati phase) must be the state on the report date. Month-by-month plans: the first month starts at the report date, and if a period changes inside a month, show both with their change date (no "majority of the month" labelling).

A5. **Internal scoring stays internal.** Focus-planet scores, point breakdowns, weights and engine labels are not printed in customer reports. If a "why this planet matters" line is shown, write it in plain language from those factors (e.g. "it rules the running mahadasha and is transiting over your Moon"). Keep the breakdown in the astrologer/debug view only. Fix the breakdown labels there too: mahadasha lord and antardasha lord must be separate labels; any dignity point must name the sign it refers to (current sign vs a coming ingress).

A6. **Dignity wording.** Never write "own or exalted sign" — state the actual dignity (own / exalted / moolatrikona / friend / neutral / enemy / debilitated) for the actual sign, computed from one dignity table.

A7. **Scores must be explainable.** Any score shown to the customer must be monotonic with its stated basis or must show the basis it uses. If a house's "/10" score blends several factors, show a one-line key; otherwise show only the bindu-based label. Test: no two houses where a higher bindu count gets a lower score without a stated reason.

A8. **Question answers must be question-specific.** Each question type maps to its own factor set, written in `docs/narrator/QUESTION_MAP.md` with sources. Minimum types: career direction, job change/promotion, business (start or not, when), money, marriage/partnership, education, health habits, property, foreign travel, children. For each type define the houses, lords, karakas, divisional chart (D10 career, D9 marriage, D4 property, D7 children, D24 education), dashas and transits used to build the answer and its time windows. Answers must:
   - open with a direct answer to the asked question (e.g. for "should I start a business?" state what the chart supports and the conditions), then reasons, then timing, then practical steps;
   - use only sentences tagged for that question type — a library sentence tagged for job, health or travel may not appear in a business answer, and so on;
   - give windows derived from that question's factors, so different question types normally get different windows; if they truly coincide, say why.

A9. **Section discipline.** Every library sentence carries a topic tag; a section may only use sentences whose tag matches the section. Partnership/marriage gets its own heading, separate from family. Validator: no off-topic sentence in any section.

A10. **Narrator quality (largest item).** Rewrite the rules narrator so the report reads like one astrologer wrote it, not stitched templates:
   - Per section: one opening summary sentence, at most 5 body sentences, one practical step. Total report length is a setting.
   - Each chart factor is used once in the whole report with one meaning; if it is relevant to two sections, the second section refers back briefly instead of giving a new, different interpretation.
   - Sources/factors are shown once at the end of each section as a short "आधार:" line, not in brackets after every sentence. Book citations stay in the yoga section and in the appendix.
   - Connector words come from a varied pool, maximum one connector per two sentences, never the same connector twice in a section.
   - Generic lifestyle tips (sleep, exercise, phone breaks, meditation) appear only in the health/routine section and only once each per report.
   - Sentences must follow from the chart factor they cite; remove library entries whose advice has no link to the factor's classical meaning (record removals in the library changelog).
   - Add an automatic quality score per report (repetition, connector density, factor reuse, off-topic tags, sentence count) and fail CI below a threshold set in settings. Export 20 random reports per language to `docs/review/samples/` for the owner to read.

---

## Part B — New report sections (all charts, all languages)

Research every rule from the classical texts already in the library sources (BPHS, Phaladeepika, Saravali, Jataka Parijata, Muhurta Chintamani for panchang) and log each in `docs/owner/RESEARCH_LOG.md`. Where schools differ, make it a setting and show the chosen school in the astrologer view. Add golden tests against PyJHora/Swiss Ephemeris (test oracle only) for every computed value.

B1. **Birth panchang and avakahada chakra:** vaar (Vedic day changes at local sunrise), tithi, nakshatra-pada, yoga, karana, plus varna, vashya, yoni, gana, nadi, rashi lord, nakshatra lord, paya (if sourced). Table on the first data page; one plain-language line each in the appendix glossary.

B2. **"एका नजरेत" summary page** after the cover: lagna, Moon sign/nakshatra, 3 strengths, current mahadasha/antardasha/pratyantar with end dates, next notable window (from A3), sade sati status, and 3 actions. Every item is pulled from the same computed results as the body (no separate wording that can contradict it).

B3. **Full life mahadasha table:** all mahadashas from birth to 120 years with start/end dates; current mahadasha, antardasha and pratyantar highlighted; antardashas of the current and next mahadasha listed in full.

B4. **Divisional chart readings:** D9 (marriage, inner strength, dignity confirmation of each planet) and D10 (career) read, not only drawn: D9/D10 lagna and its lord, planets in kendras, vargottama planets, D1 dignity vs D9 dignity changes. Feed these into A8 question answers. Any divisional chart printed in the report must have at least a short reading; otherwise do not print it.

B5. **Mangal dosha and Kalsarpa statements:**
   - Mangal dosha: houses checked from lagna, Moon and Venus as a setting (default: as researched); list each cancellation rule with its source; state result as present / not present / present with cancellation.
   - Kalsarpa: label it a later-tradition concept (not in BPHS); define full vs partial as a setting; report present / not present.
   - Wording: factual, no fear, no remedy selling; follow the existing no-fear rules.

B6. **Yoga strength.** For every detected yoga report strength (strong / moderate / weak) from documented modifiers: combustion, debilitation or enemy sign in D9, involved planet's shadbala ratio, house of placement, aspects from benefics/malefics, and whether its planets' dashas occur in the native's life. Also re-check the yoga list for completeness against the library (e.g. Budhaditya, Gajakesari, Chandra-Mangala, Adhi, Kemadruma with cancellations, Parivartana); every yoga has a source. Weak yogas are worded modestly; never present a weak yoga as a major promise.

B7. **Birth-time sensitivity check.** Recompute the chart at ± a settings-defined number of minutes and list what changes: lagna sign, D9 lagna, D10 lagna, Moon nakshatra/pada, dasha start dates (shift in days), house of any planet. If anything important changes, print a short note asking the user to confirm the birth time, and lower the confidence of conclusions that depend on the changed item. Also flag charts where birth is near sunrise/sunset or where lagna is within a settings-defined distance of a sign edge.

B8. **Positive remedies section:** only sourced, non-commercial practices — mantra/stotra, daan, seva, fasting, routine — linked to the running dasha lord and weak/afflicted planets. Gemstones only as information with "consult an expert", never as a purchase prompt. No promises of cure, wealth or removal of problems; comply with the Drugs and Magic Remedies Act rules already in the app and the no-fear language rules.

B9. **Reader help:** glossary appendix (each term used in the report, one plain sentence, all three languages) and a house-meaning key next to the first chart.

B10. **Vastu link:** when the Vastu module is enabled, add a short section with direction suggestions that come only from the Vastu module's sourced rules and the chart factors it defines; link to the Vastu report/booking. If the module is off, hide the section.

---

## Deliverables
- `docs/review/REPORT_AUDIT.md` (before) and `docs/review/REPORT_AUDIT_AFTER.md` (same scan after fixes, showing zero remaining instances per class).
- New validator checks for A1–A10 and tests for B1–B10; regression run on the full set described in the scope rule.
- 20 sample PDFs per language in `docs/review/samples/` plus before/after page screenshots of the changed sections.
- Updated `QUESTION_MAP.md`, library changelog, research log, OPEN_QUESTIONS.md.
- Final report to the owner: what changed, test counts, quality-score distribution before/after, open questions.
