# PROMPT 13 — Change Order: career, job, profession and trade (vyapara) engine

Read fully before starting. Same working rules as PROMPT 10–12 (multiple agents, non-stop, log questions with provisional defaults in `docs/OPEN_QUESTIONS.md`, minimum tokens, general rules only, one PR, merge yourself after CI green + review). Branch from main after PROMPT 12 is merged.

**Why.** Most user questions are about career, job, profession and trade. Reviews showed that one-text, one-factor answers overstate or miss results. This engine must read every relevant classical rule, test each against the chart, show the supporting and the weakening rules side by side, and only then give a verdict and timing.

**Scope rule.** General rules for every chart, all three languages, all report types. Nothing tied to any one profile. Done = rule data + engine + validator/tests + full regression set (golden, PROMPT_08 dummies, 300+ random births).

## C1. Source acquisition and rule data
1. Collect public-domain or openly licensed English translations, store them in `docs/sources/` with licence notes, and cite chapter.verse for every rule: Brihat Parashara Hora Shastra (all chapters on bhavas, bhava lords, karakatwas, karakamsha, bhava padas, upapada, argala, yoga karakas, raja/dhana/penury yogas, avasthas, ishta/kashta, ashtakavarga results, all antardasha chapters); Brihat Jataka (Karmajiva chapter); Saravali (10th-house sign and planet results, planets in signs/houses, lunar yogas); Phaladeepika (livelihood, yogas, planets in houses, dasha results, combustion, functional results); Jataka Parijata (livelihood, 11th-house, dasha chapters); Uttara Kalamrita (house significations, karakas); Hora Sara (livelihood, dasha). If a text cannot be read, record it as unavailable; never fill it from memory.
2. Each rule is one record: id, text, chapter.verse, paraphrase in own words (no long quotes), condition (machine-checkable), effect domain (job, profession field, trade, wealth gain, wealth retention, partnership/clients, timing), polarity (supporting/weakening), and any cancellation the same text gives.
3. Record definitions as data too: which house signifies trade (the 7th per BPHS bhava indications), service (6th), profession (10th), gains (11th), wealth retention (2nd); karakas of trade and profession.

## C2. Engine checks (each produces rule hits with reasons)
1. **Livelihood planet**: navamsa lord of the 10th lord counted from lagna, Moon and Sun (all methods in C1 texts); report agreement across the three and the field list each text gives; strength of that planet (dignity, combustion, shadbala, avastha) decides how easily the field yields.
2. **10th sign rule** (Saravali): stronger of the 10th lords from lagna and Moon chooses the 10th sign; output its field indications.
3. **Trade house and karaka**: 7th house sign, lord, occupants, aspects, SAV; trade karaka state (combust, avastha, ishta/kashta).
4. **Karakamsha**: 10th from karakamsha in both D9 and D1 (store both, state which the report uses); benefic vs malefic clauses of the same verse.
5. **Arudha**: AL, A2, A7, A10, A11; 11th and 7th from AL; A7 relative to AL (including the 6/8/12 placements the text treats as adverse).
6. **Bhava damage rules**: SAV below the text's threshold; lord in weak avastha, not aspecting its house, with a malefic, or defeated in planetary war (BPHS bhava-damage verses) for houses 2, 6, 7, 10, 11.
7. **Functional nature** of every planet for the lagna (BPHS yoga-karaka chapter): yogakaraka, functional malefic, marakas; feed into dasha verdicts.
8. **Dignity across vargas**: flag planets exalted in D1 but debilitated in D9 (and the reverse) and apply the dasha rule a text gives for that case; never ignore it because the D1 dignity is good.
9. **Ishta/Kashta and avastha** per planet, and their effect on how much a promise delivers (texts' half/quarter result rules).
10. **Yogas**: dhana, raja, penury, lunar, nabhasa and trade-related combinations from all C1 texts, each with formed / partly / not formed and its strength (PROMPT 10 B6, PROMPT 12 C).
11. **Antardasha phala** for all MD/AD (PROMPT 11 S2) with the trade/business clauses tagged, including later-part clauses ("good at first, adverse later").

## C3. Verdict rules
1. For each domain (job/service, own business/trade, profession field, wealth gain, wealth retention, client/partnership dealings) output: supporting hits, weakening hits, net verdict (strong / moderate-good / moderate / weak) by the shared strength function, and the three strongest reasons each side.
2. A domain verdict may not be "strong" while a weakening rule of high weight in the same domain is met; the validator enforces this.
3. **Comparison question** ("job, business, farming or trade — where to focus?"): rank the domains by net verdict and by the dasha periods ahead; show the ranking table and reasons.
4. **Contrarian pass**: before any verdict is printed, a second pass lists every met weakening rule and every claim whose verse condition is only partly met; the narrator must mention the high-weight ones. Tests: a chart with a strong 11th and weak 2nd must produce "gains strong, retention weak", never a single "very favourable".
5. **Karma and learning phase**: every business/trade/career answer shows two phases: preparation (education, working with experienced people, practice, building own method) and results; map periods to them using dasha + transit windows. Where the user's form says they already have years of experience and results, the preparation phase is shortened accordingly and the answer says so.
6. **Market trading is trade**: questions about stock-market or options trading are answered with the trade rules (C2.3–C2.6, C3), not as speculation. For hedged option-selling users, hedging is treated as the given method; the answer is about suitability, timing, scale and retention, not "keep a hedge".
7. **Windows**: dasha-plus-double-transit windows stay labelled as a modern method (K. N. Rao) and are always shown together with the antardasha verdict for the same dates; a window inside an adverse antardasha must say so.

## C4. Practical output (no financial advice)
1. Retention advice when the 2nd is weak and the 11th is strong: a fixed share of profits moved to separate long-term assets (generic wording; no product names).
2. Scale/expand advice only in periods whose antardasha verdict is good; "hold size" in adverse ones.
3. Income-planning calculator (optional input: capital, user's own average monthly return, reinvest share, monthly top-up): month-by-month projection with period-dependent return scenarios set by the user; clearly marked as the user's own numbers, not a prediction.
4. Keep the existing disclaimers (no investment advice; registration needed for advisory businesses).

## C5. Tests and review
- Golden answer keys for the PROMPT_08 dummy profiles computed independently (PyJHora/Swiss Ephemeris oracle + hand-checked rule hits).
- Property tests: every verdict lists both sides; no partly-met rule printed as met; varga-dignity rule always applied; market-trading questions never routed to speculation wording.
- Export 10 career/trade sample reports per language for astrologer review.

## Deliverables
Rule data files with sources, engine C2, verdict layer C3, UI for the comparison question and calculator, tests C5, updated RESEARCH_LOG/OPEN_QUESTIONS, before/after samples and screenshots, short final report.
