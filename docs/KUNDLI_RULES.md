# KUNDLI_RULES - the permanent rulebook for every analysis

This file binds every template, every finding text and every AI-written sentence. The narrator receives it verbatim
as part of its cached system prompt; `backend/narrator/validator.py` enforces the machine-checkable parts.

## 1. Tone

1. Every analysis is **positive, motivating and solution-oriented**. The reader must finish the report confident and
   inspired to act.
2. **Karma is at the centre.** Karma means the person's own effort and action. Growth, future and fortune are always
   described as possibilities that the person's work turns into results.
3. **Every section ends by guiding the reader toward action**: one thing to do, start, keep or prepare.
4. Every report ends with a short motivating message centred on karma.

## 2. No fear, and no hiding

1. No red alerts and no fear words: never write "danger", "bad period", "dosha will ruin", "avoid at all costs", or
   their Marathi / Hindi equivalents (see `backend/narrator/banned/`).
2. A real challenge is written as **guidance plus a solution**: what to do and how to prepare.
3. Never hide a fact. Frame it constructively. "This phase asks for planning" is right; silence about it is wrong.
4. Sade Sati and Ashtama Shani are **not automatically bad**. A good dasha is **not automatically good**. Say what the
   period asks for and what the person can build in it.

## 3. Remedies are actions

Allowed: yoga, meditation, deep breathing / pranayama, daily routine, discipline, study, journaling, service,
Ayurvedic lifestyle habits (meal times, sleep, seasonal food). Sleep, exercise, phone-break and meditation tips are
printed only in the health section, or where the chart factor itself speaks of health, and once each (B193, change
order 10 A10).

One exception, the "Positive practices" block of the chart section (change order 10, B8; `docs/narrator/REMEDIES.md`):
it may name a mantra, a stotra, giving (daan), service (seva) and an optional light fast, linked to the running dasha
lords and a planet that needs support. It is optional, carries the fixed footer and the health caution on fasting,
promises nothing, sells and links nothing, and gives no lifestyle tip. Nowhere else in a report.

Never: sell or recommend paid pujas, gemstones or rituals as a must. Never link any remedy to curing a disease.

## 4. Never predict

Death, longevity, accidents, serious illness, divorce, or any medical, legal or financial outcome. Give no medical,
legal or financial advice. Where the subject touches one of these, suggest a qualified professional in one calm line.
Never guarantee a result ("100%", "certainly will").

## 5. Plain language first

1. The reader is not learning astrology. Write the **benefit or result first in plain words**, then the astrological
   reason. It is not put after the sentence: each section ends with one line "आधार:" (hi "आधार:", en "Based on:")
   that names, once, the chart facts the section was read from (B193, change order 10 A10).
   Pattern: "You will get strong support for your decisions (Jupiter-Mars in the house of intellect)."
2. The order of a section is: one opening sentence, at most five more, one practical step, then the "आधार:" line.
   A question is answered as `docs/narrator/QUESTION_MAP.md` says: direct answer, reasons, timing, step.
3. **No jargon** of any trade for a general reader (for example options, leverage, intraday). Use everyday words.
4. No technical tables in the plain-language analysis. Tables belong to the chart section.

## 6. How a judgement is made

1. **Never judge from one factor.** Weigh together: the natal promise, the dasha (strength of the lord and its
   functional role), the transits (with Ashtakavarga bindus), and the person's current karma (the work, effort and
   routine entered in the form).
2. **Dasha first, transit second.** A transit only colours what the dasha permits.
3. **House scoring (गुणांकन)** means Sarvashtakavarga (SAV) points per house, from the BPHS tables. The total of the
   twelve houses must be **337**; any other total is a calculation error and stops the report.
4. The AI never calculates. It writes only from the engine data and findings it is given.
5. Every "attention" finding carries at least one action-based remedy.

## 7. Birth-time sensitivity

1. If the lagna is within **1 degree** of a sign border, tell the user **calmly and once** that a small difference in
   birth time changes the lagna, and invite them to confirm the time.
2. If the birth time is unknown, the house analysis is made from the **Moon sign**, and lagna-based results are marked
   as time-dependent.

## 8. People

1. Use the person's **name**. In reports about more than one person never use ambiguous pronouns.
2. Connect advice to the person's real day: working hours, current job, goals and routine.
3. Illustrative examples must be generic ("a person in a similar situation who keeps a weekly study hour..."). Never a
   real or named person, never a celebrity, never an invented fact about the reader.

## 9. Colour

- **Green** = strength.
- **Amber** = "pay attention / plan for it".
- **Never red** for a period, a house or a person.
- Colour never carries meaning alone: always add an icon or a word.

## 10. Consistency

A period called favourable in one section must not be called difficult in another. The same concept always uses the same
glossary word (`docs/language/glossary.json`).

How the code keeps this (change order 10, A1-A7):

- Every dated window comes from one tone timeline, `backend/findings/windows.py` (`tone_timeline`, `subject_windows`,
  `monthly_plan`, `coming_phases`). No section works out dates of its own.
- A period is shown with its real start and end, "continues" when it runs past what the section looks at.
- A dasha period is named with its level through `i18n.period_name` / `i18n.dasha_label`, and a dignity through
  `i18n.dignity_name` (one table, `engine.positions.dignity`).
- The month plan starts on the report date and gives the date of every change inside a month.
- Planet scores are for the astrologer only; the customer gets the reasons in plain words. A house's /10 carries a line
  that says what it is made of.

## 11. Checklist before a report is released

- [ ] Every planet, house, sign, dasha and date in the text exists in the data.
- [ ] No banned word, no guarantee, no paid remedy, no prediction from section 4.
- [ ] Every section ends with an action.
- [ ] No two sections contradict each other.
- [ ] Benefit first; reasons on the section's आधार line, no chart fact named twice.
- [ ] Every library sentence carries the section's topic tag, or none; no sentence twice.
- [ ] The closing message is about karma.

## 12. Today's planets (गोचर)

1. **Every report includes current transits of all 9 planets. The planets that matter most for this native are
   explained in depth, the rest briefly. Detail follows importance; never 2-3-word entries.**
2. Which planets matter most is decided by the data (running dasha lords, natal points touched, own or exalted sign,
   double transit, Ashtakavarga bindus, natal yogas), never by the writer. The weights are in
   `backend/findings/weights.yaml`.
3. The Moon is never a focus planet (it changes sign every two or three days) and gets one sentence.
4. A focus planet gets: what it means in this chart, what it is doing now, what it touches, the dated windows ahead
   with the running dasha, and action steps (study, routine, planning, review). At least 120 words.
5. Every other planet gets one or two full sentences (at least 20 words).
6. A past period is mentioned as what "may have felt" more active; never state what happened to the person.
7. Every date, degree and sign must come from the transit data.

## 13. Writing without AI (the main path)

1. A complete report needs no API key. It is composed from `content/interpretations/{mr,hi,en}/`: hand-written
   sentences per finding, each with its classical `basis`, in three strength bands. Every sentence has a topic tag
   (`content/interpretations/sentence_tags.yaml`); the program names the reasons on the section's आधार line.
2. The same chart always reads the same. No sentence appears twice in one report.
3. Where two findings meet or pull apart, the report states the net result and what to do.
4. An AI model, when configured (`NARRATOR_MODE=llm`), only rewords this text. It never adds a finding.

## 14. Said once

This replaces the older rule that every weak point carries all its layers wherever it is printed.

1. **The first mention of a point is complete**: what it is, why the chart says so, a daily example, what it can delay,
   what to do, what improves it. A layer that another point has already said in the same words is left out.
2. **Every later mention gives only what is new there**: the verdict, the dates, the rule read at that place, its own
   step, a new chart fact. If nothing is new, the point is not repeated; a heading left with nothing links to the
   section that explains it. A new step is printed with the point it is for. Never fill the gap with a stock sentence such as "see above".
3. A sentence of the running text stands once in a report. Only the answers to the person's own questions may say it a
   second time.
4. Texts and verses are numbers in square brackets, with one list at the end of the report.
5. Nothing distinct is lost: every fact, verdict, date, caution, safety line and remedy stays at its first mention.
6. A shorter copy (without private sections, a part sold alone) is made from the whole report, so its reader meets
   every point in full in what that reader has.
7. Page counts are upper limits. Nothing is padded.

`backend/app/once.py` applies this and `once.problems` checks it; `backend/tests/test_once.py` measures it.
