# PROMPT 12 — Follow-up to PROMPT 11 (PR #28): owner decisions and next work

Same working rules as PROMPT 10/11 (multiple agents, non-stop, log questions with provisional defaults, minimum tokens, general rules only, one PR, merge after CI green + review). Let PR #28 merge first; branch from main.

## Decisions
1. **B302 / B341: Option A approved.** Write distinct guidance per chart condition instead of one template per section.
2. **Specificity metric.** The repeated-sentence score must be computed after removing the leading condition clause (and any other templated prefix). Report both numbers (raw and stripped) in CI. Fail CI when the stripped score exceeds a settings value; default 15%, logged in OPEN_QUESTIONS for owner review. A sentence counts as repeated if its stripped text (normalised for numbers, names and planet/house tokens) is identical across more than the set share of the 50-chart sample.

## Work items
A. **Condition-specific guidance library (Option A).**
- For every condition the engines emit (bhava-lord rule, antardasha rule, transit condition, yoga with strength, avastha, arudha), the library holds the meaning plus at least 3 alternative phrasings and 1 to 3 actions specific to that condition, in mr/hi/en, each tagged with its source rule ID and topic.
- The narrator picks phrasings deterministically per report (seeded by the chart) so reruns are stable but different charts read differently.
- No sentence may start with the condition clause by default; lead with the meaning for the reader, put the reason after it in brackets (the owner's existing plain-language rule).
- "Planets now" section: one short paragraph per focus planet (top 2–3 by the existing ranking) and a table for the rest; remove the repeated "गुरू सध्या तुमच्या … स्थानात:" opener; vary sentence structure through the library.

B. **Jaimini rule verification (64 rules).**
- Verify each rule against the public-domain BPHS text: chapters on Bhava Padas (29), Upapada (30), Argala (31), Karakatwas (32), Effects of Karakamsha (33). Archive.org source used by the owner's overseer: `archive.org/stream/ParasharaHoraSastra` (djvu text). Record chapter/verse per rule.
- Rules not found in a verifiable public text: mark `unverified`, keep them in the astrologer view only, and hide them from customer reports until verified.

C. **Strength weights — replace own weights with classical measures where they exist.**
- Use BPHS-based measures already computed or computable: Shadbala ratio (ch. 27), Ishta/Kashta phala (ch. 28), Vimshopaka bala for varga dignity (divisional considerations, ch. 7), avastha (ch. 45), combustion, aspects (ch. 26).
- Combine them by a documented rule; remaining weights stay as settings with the research note explaining each default. Show the factor breakdown in the astrologer view.
- Regression: verdict changes vs current weights on the 300+ chart set must be listed in the PR.

D. **Native-language and astrologer review pack.**
- Export all new mr/hi library entries and 10 sample reports per language to `docs/review/language_pack/` (CSV + PDF) with columns: rule ID, source, English meaning, Marathi/Hindi text, reviewer comment. The owner will give it to a native speaker and an astrologer; their comments are imported back by a script.

E. **Privacy notice sentence.** Add it to `docs/legal/LAWYER_REVIEW.md` with context; keep the current approved wording live until the lawyer clears the new one.

## Deliverables
PR with A–E, CI showing raw and stripped repetition scores before/after, before/after screenshots of the "Planets now" and question sections in all three languages, updated RESEARCH_LOG and OPEN_QUESTIONS, final short report.
