# PROMPT 15 — Change Order: karma-centred guidance, weak-factor remedies, full-sentence explanations

Read fully before starting. The working rules of PROMPT 10–14 apply: multiple agents, non-stop work, open questions logged in `docs/OPEN_QUESTIONS.md` with provisional defaults, minimum tokens, general rules only, one PR, and merge yourself after CI is green and review passes. Branch from main after PROMPT 14 is merged.

**Purpose (the product's reason to exist).** The report's purpose is to move the reader towards right action: sincere effort, good deeds and sensible care. After reading, the reader should understand their own chart and know what to do. Reviewers found two problems:
1. Explanations are written as 2–3 word keywords (e.g. "retention weak", "Mercury combust", "Saturn mrita"), which a lay reader cannot understand.
2. Weakening factors are listed without telling the reader what to do about each one.

Verdicts are also drawn from planetary positions alone. They ignore the person's character, resilience, track record and growing experience.

This change fixes all of this for every chart, in all three languages, across all report types: the existing report, the detailed patrika and question answers.

## K1. Full-sentence explanation rule (applies to every interpretive text)
1. Every interpretive item is written as complete, plain sentences in the user's language, with no unexplained jargon. Minimum structure for each item:
   - **What it is**, in everyday words.
   - **Why the chart says so**: the factor, translated, with the source tag kept short and in brackets.
   - **What it means in daily life**: one concrete example.
2. A table cell may hold a short label only if the same item is explained in full sentences directly below the table, or in a detail block that opens on tap (web/app) or appears in the PDF.
3. Technical words (combust, debilitated, avastha names, SAV, bhava, dasha names) are translated the first time they appear on a page, e.g. "Mercury is combust, i.e. too close to the Sun, so its results come mixed".
4. **Validator rule:** reject any interpretive bullet or cell under 6 words in mr/hi/en, or one made only of technical terms, unless it is a label with a full explanation attached. Report counts per section in the PR.

## K2. Every weakening factor carries its guidance directly beneath it
1. For each weakening factor (in yogas, houses, planets, dashas, trade, career, health and relationship answers), render a **factor card**:
   - **What is weak**: plain sentence.
   - **What it can reduce or delay**: plain sentence. Never "will destroy", never fear wording.
   - **What you can do**: 2–4 concrete, practical actions tied to the factor's meaning in this chart (habit, method, system, timing, study, care, discipline).
   - **Supporting traditional practice**: optional, only cited remedies (BPHS ch.84 and the dasha chapters), low-cost, never guaranteed, never pressure to buy anything.
   - **What improves it over time**: e.g. practice, experience, a better dasha, maturity age.
2. The action list comes from a new **guidance library**. Each entry has: factor id, domain, action text in mr/hi/en, rationale, and source where applicable. Examples of factor-to-action mapping:
   - Weak 2nd house → an automatic savings and retention system.
   - Combust Mercury → decisions written down and based on data.
   - Lagna lord weak → routine, health, steady effort.
   - Mars defeated in planetary war → avoid sudden jumps in position size or business volume, and grow in small steps after experience at each level.
   Write at least one entry per weakening rule id that the engine can emit. A validator fails the build if any emitted weakening factor has no guidance entry.
3. Placement: the card sits immediately under the factor, never in a separate remedies chapter only. The remedies chapter may summarise, but must not be the only place the guidance appears.
4. **Universal wording.** Never use scale-dependent words ("big lot", "large capital", "small business"). Their meaning differs for a reader with ₹1 lakh, ₹50 lakh or ₹5 crore. Phrase every caution relative to the reader's own current level, e.g. "a sudden increase in lot size or business volume beyond your current level raises the chance of loss, partly because the mind is not yet prepared for the new scale". Pair it with the remedy: growth is necessary, so grow in small steps after experience at each level. The validator flags a list of such scale words in mr/hi/en.
5. Tone: motivating and respectful. The reader is an adult capable of change. Speak in the second person ("you can …"), and end each card with a constructive line.

## K3. Personality, resilience and growing experience before any verdict
1. New engine block `capacity` (computed, not narrated):
   - **Personality** from lagna, lagna nakshatra, Moon sign and Moon nakshatra. Sources: Phaladeepika ch.9 (lagna results), Brihat Jataka ch.16–18 (Moon sign and nakshatra), Brihat Samhita ch.15 (nakshatra-vyuha). Adverse classical traits are stated gently, and only when the chart supports them.
   - **Resilience indicators**: lagna SAV and lagna lord strength; Moon strength (the mind); 3rd house (courage and effort); 6th house (overcoming obstacles); neechabhanga and other recovery yogas; Atmakaraka.
   - **Track record**: from the user's input form (years in the field, past results, systems in place, how past difficult periods went). Add optional form fields if they are missing. If no input is given, say so and do not assume.
   - **Experience curve**: for each future period, the years of practice the user will have by then (years in field + years until the period starts).
2. **Verdict tempering rule.** Each dasha/transit verdict passes through `capacity`.
   - An adverse period for a user with strong resilience and/or a strong track record is relabelled. Instead of "adverse" it reads "challenging: a period to consolidate and grow slowly", with the conditions stated, e.g. "if position size is held and rules are followed".
   - Classical cautions are never deleted. They are shown together with how much the capacity offsets them.
   - The rule is general and data-driven. Thresholds are documented in `docs/` and tested.
3. **Weak-planet rule (BPHS 24.145-148):** a planet gives results in proportion to its strength. A weak planet's results come reduced, late or after more effort; they are not denied. Every weak-planet statement must say this and point to its factor card.
4. **Age and maturity.**
   - Show the current **naisargika dasha** phase (Saravali / Brihat Jataka): Moon 1, Mars 2, Mercury 9, Venus 20, Jupiter 18, Sun 20, Saturn 50 years, in that order from birth.
   - Show the popular **planet maturity ages** (Jupiter 16, Sun 22, Moon 24, Venus 25, Mars 28, Mercury 32, Saturn 36, Rahu 42, Ketu 48), clearly labelled "traditional practice — no BPHS verse".
   - For each weak planet, say whether its maturity age has passed relative to the user's current age.

## K3A. Personality chapter (the core of every report)
A reader cannot plan their way forward until they understand their own nature. Every report therefore opens its interpretive part with a detailed **personality chapter**, synthesised from the whole chart. It is not a single lagna paragraph. Compute and narrate each of the following as its own sub-section, in full sentences, with sources:
1. Lagna sign and the lagna lord's placement, dignity and strength (Phaladeepika ch.9; BPHS ch.24 lagna-lord placements).
2. Lagna nakshatra and pada (Brihat Samhita ch.15; Brihat Jataka ch.16).
3. Moon sign and Moon nakshatra; Moon strength and paksha (the mind and emotions).
4. Sun sign, Atmakaraka and Karakamsha (the soul's aim).
5. Planets in the lagna and planets aspecting it, with their dignity, combustion, avastha and strength.
6. Special conditions that shape temperament, explained as character, e.g.:
   - neechabhanga, which means growth after early difficulty and wisdom through experience;
   - a planet defeated in planetary war: what its nature makes risky, and which planet's way brings success instead;
   - combustion: decisions are best made on written data;
   - vargottama planets and parivartana yogas;
   - nodes in kendras.
7. D9 lagna and the D9 condition of the lagna lord and Moon (inner nature).
8. Arudha lagna (how the world sees the person).
9. Birth panchang (vaara, tithi, yoga, karana, gana, yoni, nadi), only where a cited source gives character results.
10. **Synthesis**: core strengths, natural working style, decision style, stress response, relationship style, learning style and money attitude, one short paragraph each.
11. **Personality aspects to manage**, as K2 factor cards (what the trait is, how it can hurt, what to do, traditional support, what improves with time).
12. **How to move forward**: one practical paragraph tied to the person's own nature and track record (K3).

Rules:
- Adverse classical traits are stated gently, and only when the chart supports them. When the user's stated track record contradicts a textual trait, say so.
- Never judge from one factor: every trait in the synthesis must cite at least two supporting chart factors, or be labelled "a tendency".
- Engine: a `personality` block that lists the factors and their rule ids. Narration comes only from the rule and guidance libraries.
- Tests: section completeness, the two-factor rule, and the short-text validator.

## K4. Report placement
1. New section after the summary page: **"Your nature, strengths and capacity"**. It contains the K3A personality chapter, followed by resilience, track record and the experience curve. Any domain verdict (career, trade, health, relationships) appears only after it.
2. In every domain section the order is: verdict, then strengthening factors, then weakening factors, each with its factor card directly beneath (K2), then the timeline with experience-curve notes, then the action plan.
3. Detailed patrika (PROMPT 14): house and planet pages also use factor cards for every weakening point.

## K5. Tests and review
1. Unit tests for the `capacity` block, the tempering rule, maturity-age statements and the naisargika phase.
2. The guidance-library coverage validator (K2.2) and the short-text validator (K1.4) run in CI.
3. Regression: the PROMPT 08 dummies plus 300 random births in all three languages. Record before/after counts of short items, factor cards and tempered verdicts.
4. Review pack: 10 samples per language in `docs/review/samples/karma_guidance/`, with before/after screenshots (desktop and phone) of one domain section per sample, for the owner and astrologer review.

## Output of this change
- PR description: the validator counts, the guidance-library size per language, the tempering thresholds, the new form fields and open questions.
