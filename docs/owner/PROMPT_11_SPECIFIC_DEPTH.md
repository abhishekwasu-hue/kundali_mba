# PROMPT 11 — Change Order: chart-specific depth (astrologer feedback: "too general")

Read fully before starting. Same working rules as PROMPT_10 (multiple agents, non-stop, log questions in `docs/OPEN_QUESTIONS.md` with a provisional default, minimum tokens, one PR, merge yourself after CI green + review). PROMPT_10's scope rule applies unchanged: every item is a GENERAL rule for all charts, all three languages, all report types; nothing may be special-cased to one profile; done = validator/test + full regression set (golden, PROMPT_08 dummies, 300+ random births).

**Problem.** Professional astrologers reviewed app reports and found them too general: statements could fit almost anyone. A report is specific when each statement is derived from a named, computed condition of THIS chart and a cited classical rule, and when timing is given per period with the reason. Build the engines below so the narrator has chart-specific material; the narrator must not add generic filler to reach length.

Every classical rule below must be encoded as data (condition → result) from the source text, with the source and verse range stored per rule, and logged in `docs/owner/RESEARCH_LOG.md`. Results are paraphrased under the existing no-fear / no-cure / positive-framing language rules: a negative classical result is stated as a care point with an action, never dropped silently and never quoted in fear language. Texts are never applied literally from one factor: every result carries a strength weight (see S7) and is softened or strengthened by it.

## S1. Bhava-lord engine (12 lords × 12 houses = 144 rules)
- Encode the classical "lord of house X placed in house Y" results (BPHS chapter on effects of bhava lords) as 144 rule records, plus the text's own guidance on contradictory results (benefic/malefic relation, strength).
- For every house of every chart output: sign, SAV bindus, occupants, planets aspecting it (graha drishti rules as already defined), lord's house/sign/dignity/combustion/avastha, the matched rule's result, and a strength verdict computed from S7.
- Report section "बारा स्थानांचे सविस्तर विश्लेषण": one row per house + a 2–3 sentence reading for the houses that matter most for the user's questions.

## S2. Antardasha-phala engine
- Encode the antardasha-result chapters for all nine mahadashas (BPHS antardasha chapters) as condition → result rules. Conditions include: antardasha lord in own/exaltation/debilitation sign, in kendra/trikona/3rd/6th/8th/11th/12th from lagna AND from the mahadasha lord, combust, associated with or aspected by benefics/malefics, lord of 2nd/7th, association with lagna lord or yogakaraka, waxing/waning Moon, favourable transit of Jupiter/Saturn during the period; and the period split (beginning/middle/end) where the text gives it.
- For the running mahadasha and the next one, output one row per antardasha: dates (real end dates), the conditions that matched in this chart, the resulting themes, and one action. Where conditions conflict, show both and the weighted verdict.
- Same engine for pratyantar dashas of the next 12–24 months (text chapter on pratyantar effects), at shorter length.

## S3. Nakshatra engine
- Moon nakshatra results (nakshatra-jataka verses, e.g. Brihat Samhita ch. 100 / Brihat Jataka), plus deity, pada and pada-navamsa sign. Optional (setting): lagna and Sun nakshatra with their source if one exists; if no classical source, do not print.

## S4. Jaimini layer
- 7-karaka (setting: 7 or 8) Chara Karakas with degree-in-sign; flag ties within a setting threshold (e.g. 0.1°) as birth-time sensitive.
- Karakamsha (Atmakaraka's D9 sign), Arudha Lagna, Upapada, A7, A10 with the BPHS exception rule (pada in 1st or 7th from the house → 10th from it). Each with a short sourced meaning; Amatyakaraka feeds career answers, Darakaraka and Upapada feed partnership answers.

## S5. Avasthas
- Baladi avastha for each planet (odd/even sign rule) and its effect on how much a planet delivers; feed into S7 strength. Other avastha schemes only if sourced and set in settings.

## S6. Year-by-year timeline (next 10 years)
- One row per year: antardasha(s) with change dates; Jupiter and Saturn sign changes with house from lagna and from Moon and their own BAV bindus; sade sati / ashtama / kantaka phase; returns and transits over natal lagna, Moon, lagna lord, dasha lords; question windows from PROMPT_10 A3 active that year; one key theme derived from these (not generic).

## S7. Strength weighting (one shared function)
- Inputs: dignity (D1 and D9), combustion, avastha, shadbala ratio, house type (kendra/trikona/upachaya/dusthana), aspects/association with benefics/malefics, SAV of the house, whether the planet's dasha occurs in the native's life.
- Output: strong / moderate / mild with the list of factors shown in the astrologer view. Used by S1, S2, yogas (PROMPT_10 B6) and question answers. Weights are settings with researched defaults.

## S8. Past-period verification (rectification aid)
- From birth to the report date, list the antardashas whose lords carry strong significations (lagna, 4th, 5th, 7th, 9th, 10th lords, yogakaraka, Atmakaraka) and output "the chart points to X in this period — did it happen?" questions.
- In the app, let the user (or astrologer) answer yes/no; store answers; when birth-time sensitivity (PROMPT_10 B7) is flagged, use the answers to rank the candidate birth times and show which divisional-chart readings become available. Never change the birth time automatically.

## S9. User context in answers
- Use the input form's current-work/karma fields and the user's questions: answers must refer to the user's stated situation (job/business/student, stated goal) and say what in the chart supports or challenges that specific plan. If a field is empty, the answer says what extra detail would make it more specific.

## S10. Specificity checks (validator)
- Every sentence in interpretive sections must be linked to at least one computed chart condition ID (and a rule ID where a text is used); sentences without a link fail CI.
- "Interchangeability test": generate reports for 50 random charts; any sentence that appears in more than a set percentage of reports (setting, default 20%) outside fixed headings/disclaimers fails CI.
- Export 10 sample reports per language for astrologer review in `docs/review/samples_specific/`, each with an appendix listing condition IDs and rule IDs per sentence.

## Deliverables
- Rule data files with sources; engines S1–S7; S8 UI + storage; validator checks S10; tests (golden answer keys for the PROMPT_08 dummy profiles computed independently with PyJHora/Swiss Ephemeris as oracle).
- Before/after sample PDFs and screenshots; updated RESEARCH_LOG, OPEN_QUESTIONS; final report with test counts and the interchangeability score before/after.
