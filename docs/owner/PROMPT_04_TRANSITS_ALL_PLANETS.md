CHANGE ORDER 3 — current transits of all planets, with focus planets explained in depth (work non-stop; log questions with a provisional default in docs/OPEN_QUESTIONS.md and continue)

1. Engine — transit snapshot: for the report date (default today; user may pick another date), compute for all 9 planets: sidereal sign and degree, nakshatra and pada, retrograde flag, house from lagna, house from Moon, BAV bindus of that planet in that sign (from the native's Ashtakavarga), and every natal point it conjoins (same sign, within 5°) or aspects by classical sign aspects (Parashari full aspects, including Mars 4/8, Jupiter 5/9, Saturn 3/10). Natal points = lagna degree, all 9 natal planets.
2. Engine — transit timeline for the next 18 months: sign ingress dates, retrograde and direct station dates (with degree), and exact-degree crossing dates over natal lagna, Moon, Sun and the current dasha lords, for Jupiter, Saturn, Rahu, Ketu and Mars; ingress dates only for Sun, Mercury and Venus.
3. Findings — focus-planet ranking: score each transiting planet for this native and pick the top 2 or 3 "focus planets". All weights live in a config file, never hard-coded. Defaults:
   - The Moon is never a focus planet (it changes sign every 2–3 days); give it one sentence only.
   - Running Mahadasha lord 3; Antardasha lord 3 (also counts when its Antardasha starts within the next 12 months); Pratyantar lord 1.
   - Natal hits (natal points = lagna degree, natal Moon, natal Sun, lagna lord, each running or upcoming dasha lord):
     - Slow planets (Jupiter, Saturn, Rahu, Ketu): whole-sign conjunction or classical sign aspect at any time in the next 12 months — 2 points per natal point, capped at 4.
     - Fast planets (Sun, Mercury, Venus: next 30 days; Mars: next 60 days): only by degree — conjunction or exact classical aspect within 5° — 1 point per natal point, capped at 2.
   - Exaltation or own-sign transit in a kendra or trikona from lagna or Moon: 2 (slow planets: any time in the next 12 months; fast planets: current sign only).
   - Part of a Jupiter–Saturn double transit on houses 1, 2, 7, 10 or 11: 1.
   - BAV bindus ≥ 5 or ≤ 2 in the transit sign: 1 (slow planets: any sign occupied in the next 12 months; fast planets: current sign only).
   - Planet forms a natal yoga in this chart (e.g. Raja yoga, Neecha-bhanga, Gajakesari): 1.
   - Planet is the natal lagna lord: 1.
   - Slow-planet bonus (effect lasts months): 2.
   - Tie-break: slow planet first, then dasha lord, then higher natal-hit points.
   - Store every score component with its reason, and show each focus planet's score breakdown in the technical part of the report.
   - Add golden fixtures for the ranking from two test charts with their expected top-3 lists.

4. Findings — past confirmation: for each focus planet, also find its most recent comparable transit in the last 12 months (same sign or same natal hit) and describe what that period meant, so the narrator can write "this is why the earlier period felt strong/active" and "this period comes again on <dates>".
5. Report — new section "Planets today and in the coming months", placed after the dasha section in Part 1 (technical table) and in Part 2 (plain language):
   - Part 1: a table of all 9 planets with every field from item 1.
   - Part 2: for each FOCUS planet, a detailed sub-section of 3–5 short paragraphs: what this planet means in the native's own chart (its lordships and natal placement, in plain words); what it is doing now and why it matters for this person; which houses and natal planets it touches and what that brings in daily life (work, money, partners, mind); the exact date windows ahead (ingress, stations, exact hits) and how this combines with the running dasha; what the native should do to use it well (action-based steps). Benefit first, astrological reason in brackets, per docs/KUNDLI_RULES.md.
   - For every other planet: 1–2 plain sentences each, never a few words.
   - Finish with "Key dates in the next 12 months": a short dated list.
6. Narrator and validator: add the new section to the JSON schema; the validator must check every date, degree and sign mentioned against the transit snapshot/timeline; length check — each focus-planet sub-section at least 120 words, each non-focus planet at least 20 words in the report language.
7. Rules docs: add to docs/KUNDLI_RULES.md — "Every report includes current transits of all 9 planets; the planets that matter most for this native are explained in depth, the rest briefly; detail level follows importance, never 2–3-word entries."
8. Tests: golden tests for transit snapshot values against the pyswisseph oracle (tests/tools only), ingress/station dates within 1 day, and a unit test for the focus-planet ranking using fixtures. Regenerate the 9 samples and the review pack in docs/review/.
9. Update docs/PROGRESS.md and report what changed.
