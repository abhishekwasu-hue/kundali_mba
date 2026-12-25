# Report audit (change order 10, after the fixes)

Written by `python tools/report_audit.py --out docs/review/REPORT_AUDIT_AFTER.md`; do not edit by hand. Checks: `backend/narrator/audit.py`. Regression set: `tests/regression_set.py`.

Scanned: 397 births x 3 languages = 1191 kundli reports, plus the ten A8 question types for each (11910 answers). Groups: combust 30, dummy 5, golden 67, high_latitude 40, lagna_boundary 35, moon_sign_boundary 20, nakshatra_boundary 20, near_midnight 30, near_sunrise 30, near_sunset 30, retrograde 30, uniform 40, unknown_time 20.
A paid report is a subset of the kundli report's sections (same composition), so it has the same instances. Matching, panchang, muhurta, festivals and varshaphal were not composed per chart; their fixed texts are in the last section.
Instances are occurrences, so one cause repeats across reports. 'questions' counts come from the ten-type answers, each composed on its own.

## Summary

| Class | mr instances | hi instances | en instances | births affected | report text (free, paid) | questions | chart data (PDF, web, app) | PDF tables |
|---|---|---|---|---|---|---|---|---|
| A1 Truncated periods | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A2 Dasha level names | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A3 One source of truth for windows | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A4 Report-date correctness | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A5 Internal scoring stays internal | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A6 Dignity wording | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A7 Explainable scores | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A8 Question-specific answers | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A9 Section discipline | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| A10 Narrator quality | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |
| B Part B sections (B1-B10) | 0 | 0 | 0 | 0 of 397 | 0 | 0 | 0 | 0 |

## Quality score (A10)

Threshold: 90 of 100 (`REPORT_QUALITY_MIN`). Score = 100 - 100 x (repetition + factor reuse + off-topic share of sentences) - 20 x (bracket share + share of sections with bad connectors + share of over-long sections).

| Language | min | 10% | median | 90% | max | below threshold | mean parts |
|---|---|---|---|---|---|---|---|
| mr | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0 of 396 | repetition 0.00, factor_reuse 0.00, off_topic 0.00, brackets 0.00, connectors 0.00, long_sections 0.00 |
| hi | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0 of 396 | repetition 0.00, factor_reuse 0.00, off_topic 0.00, brackets 0.00, connectors 0.00, long_sections 0.00 |
| en | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0 of 396 | repetition 0.00, factor_reuse 0.00, off_topic 0.00, brackets 0.00, connectors 0.00, long_sections 0.00 |

## A1 Truncated periods

Detection: Table rows are compared exactly. Text is printed by month, so a clipped end that falls in the same month as a real boundary passes, and pratyantar boundaries are not accepted as real (too dense to tell apart). Ranges include the report's favourable and patient windows, not only astrological periods; 'text_end_not_computed' is an end that is neither a period boundary nor a known window edge, so read those before fixing.

No instance found.

## A2 Dasha level names

Detection: Every 'X dasha' / 'X-Y dasha' in text and every bare lord pair in the PDF tables. A level named by other words than महादशा/अंतर्दशा/प्रत्यंतर would be reported. The Flutter app's own rows are not rendered here.

No instance found.

## A3 One source of truth for windows

Detection: Windows are recognised from the current templates (phrases.yaml, qa_phrases.yaml). Windows of different topics may differ by design; only the same label twice and clashes with the plan's tone are counted.

No instance found.

## A4 Report-date correctness

Detection: Header, current flags and month plan are structural. 'Current' claims made in free prose are not parsed.

No instance found.

## A5 Internal scoring stays internal

Detection: Score table, app data, the astrologer breakdown's labels and the two engine labels in brackets. Other internal wording is not sought.

No instance found.

## A6 Dignity wording

Detection: The vague phrase is searched as text; the planet table's dignity is compared with engine.positions.

No instance found.

## A7 Explainable scores

Detection: Structural. A house is counted when another with fewer bindus scores higher and no key line is printed.

No instance found.

## A8 Question-specific answers

Detection: Each answer's factor set is read from its qtype, and every sentence must match a template filed under that type or serving every type (qa_phrases.yaml). Whether a condition of QUESTION_MAP.md is the right astrology is not checkable.

No instance found.

## A9 Section discipline

Detection: Every library sentence has topic tags (sentence_tags.yaml); a keyword rule reads the text as a second check. The tags themselves come from that rule over the three languages, not from a person.

No instance found.

## A10 Narrator quality

Detection: Repetition, connectors, factor reuse (basis lines), length, brackets, basis lines and lifestyle words are counted. Not detectable: whether a sentence follows from its factor and whether it reads as one voice. A person has to read the samples.

No instance found.

## B Part B sections (B1-B10)

Detection: Banned words, lifestyle tips, vague wording, unlevelled dasha names, a sentence printed twice, dasha table dates, D9/D10 readings and blocks that need a birth time. Whether the astrology is right is not checkable.

No instance found.

## Charts that could not be reported on

A birth at the last day of the supported range has no report date inside the ephemeris, so it cannot be scanned (outside the 1900-2050 scope).

- `golden_2149-12-31_delhi` mr: EphemerisRangeError at jpl.py:45
- `golden_2149-12-31_delhi` hi: EphemerisRangeError at jpl.py:45
- `golden_2149-12-31_delhi` en: EphemerisRangeError at jpl.py:45

## Fixed texts (all charts)

| Class | lang | file:line | text |
|---|---|---|---|
