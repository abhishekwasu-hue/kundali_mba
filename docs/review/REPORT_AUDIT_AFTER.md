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
| A8 Question-specific answers | 17178 | 15552 | 16370 | 396 of 397 | 0 | 49100 | 0 | 0 |
| A9 Section discipline | 6275 | 5202 | 4688 | 396 of 397 | 16165 | 0 | 0 | 0 |
| A10 Narrator quality | 71610 | 57614 | 61001 | 396 of 397 | 152253 | 37972 | 0 | 0 |

## Quality score (A10)

Threshold: 75 of 100 (`REPORT_QUALITY_MIN`). Score = 100 - 100 x (repetition + factor reuse + off-topic share of sentences) - 20 x (bracket share + share of sections with bad connectors + share of over-long sections).

| Language | min | 10% | median | 90% | max | below threshold | mean parts |
|---|---|---|---|---|---|---|---|
| mr | 31.8 | 38.5 | 43.3 | 47.9 | 56.1 | 396 of 396 | repetition 0.06, factor_reuse 0.18, off_topic 0.09, brackets 0.49, connectors 0.04, long_sections 0.69 |
| hi | 42.1 | 48.1 | 52.2 | 55.7 | 60.3 | 396 of 396 | repetition 0.04, factor_reuse 0.13, off_topic 0.08, brackets 0.44, connectors 0.00, long_sections 0.69 |
| en | 37.9 | 43.1 | 48.5 | 52.5 | 58.2 | 396 of 396 | repetition 0.07, factor_reuse 0.14, off_topic 0.08, brackets 0.46, connectors 0.01, long_sections 0.69 |

## A1 Truncated periods

Detection: Table rows are compared exactly. Text is printed by month, so a clipped end that falls in the same month as a real boundary passes, and pratyantar boundaries are not accepted as real (too dense to tell apart). Ranges include the report's favourable and patient windows, not only astrological periods; 'text_end_not_computed' is an end that is neither a period boundary nor a known window edge, so read those before fixing.

No instance found.

## A2 Dasha level names

Detection: Every 'X dasha' / 'X-Y dasha' in text and every bare lord pair in the PDF tables. A level named by other words than महादशा/अंतर्दशा/प्रत्यंतर would be reported. The Flutter app's own rows are not rendered here.

No instance found.

## A3 One source of truth for windows

Detection: Windows are recognised from the current templates (phrases.yaml, connectives.yaml). Windows of different topics may differ by design; only the same label twice and clashes with the plan's tone are counted.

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

Detection: PARTIAL. Library sentences carry no topic tags, so 'other subject' is a keyword rule (subjects.yaml); whether the answer's factors and timing are right for the question cannot be checked until QUESTION_MAP.md exists (it does not).

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| other_subject_sentence | 9236 | 7610 | 8428 | `backend/narrator/composer.py:474` |
| no_direct_answer_first | 3960 | 3960 | 3960 | `backend/narrator/composer.py:441` |
| divisional_chart_not_used | 2772 | 2772 | 2772 | `backend/narrator/composer.py:271` |
| type_has_no_own_factor_set | 792 | 792 | 792 | `backend/narrator/composer.py` |
| same_windows_for_other_topic | 412 | 412 | 412 | `backend/narrator/composer.py` |
| no_timing | 6 | 6 | 6 | `backend/narrator/composer.py` |

Examples:

- `other_subject_sentence` - `dummy_rohan` (mr, question_1:career), cause `backend/narrator/composer.py:474`: [lord_10_in_12 -> travel] दूरच्या ठिकाणांशी किंवा संस्थांशी जोडलेले काम तुम्हाला उत्तम जमू शकते (कर्म स्थानाचा स्वामी व्यय स्थानात).
- `no_direct_answer_first` - `dummy_meera` (hi, question_1), cause `backend/narrator/composer.py:441`: काम और करियर के बारे में आपकी कुंडली और आने वाला समय यह बताते हैं।
- `divisional_chart_not_used` - `dummy_arjun` (en, question_1), cause `backend/narrator/composer.py:271`: career: no D10
- `type_has_no_own_factor_set` - `dummy_sara` (mr, question_2), cause `backend/narrator/composer.py`: asked job_change, answered as career
- `same_windows_for_other_topic` - `golden_1850-01-01_pune` (hi, question_10), cause `backend/narrator/composer.py`: question_10:children has the windows of question_5:marriage

## A9 Section discipline

Detection: PARTIAL. No topic tags yet: the same keyword rule, applied to library sentences only.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| off_topic_sentence | 5879 | 4806 | 4292 | `backend/narrator/composer.py:271` |
| partnership_without_heading | 396 | 396 | 396 | `backend/narrator/composer.py:645` |

Examples:

- `off_topic_sentence` - `dummy_rohan` (mr, career), cause `backend/narrator/composer.py:271`: [lord_6_in_4 -> home,health] घरात शिरण्यापूर्वी एखादी छोटी सवय पाळून कार्यालयाचा ताण दाराबाहेरच ठेवा (सेवा स्थानाचा स्वामी सुख स्थानात).
- `partnership_without_heading` - `dummy_meera` (hi, family), cause `backend/narrator/composer.py:645`: जीवनसाथी या साझेदार का भरोसा जीतने की आपमें अच्छी क्षमता है (बुध-शुक्र - साझेदारी भाव)।
- `off_topic_sentence` - `dummy_arjun` (mr, career), cause `backend/narrator/composer.py:271`: [lord_10_in_2 -> home] वक्तृत्व, अर्थकारण, खाद्यपदार्थ किंवा घरचा उद्योग यांत चांगले भवितव्य असलेले काम मिळू शकते (कर्म स्थानाचा स्वामी धन स्थानात).
- `partnership_without_heading` - `dummy_sara` (hi, family), cause `backend/narrator/composer.py:645`: जीवनसाथी या साझेदार का भरोसा जीतने की आपमें अच्छी क्षमता है (शुक्र-गुरु-शनि - साझेदारी भाव)।
- `off_topic_sentence` - `dummy_rohan_unknown_time` (mr, career), cause `backend/narrator/composer.py:271`: [lord_6_in_3 -> health] ताण कमी करण्यासाठी आणि निश्चय वाढवण्यासाठी रोज भरभर चाला (सेवा स्थानाचा स्वामी पराक्रम स्थानात).

## A10 Narrator quality

Detection: PARTIAL. Repetition, connectors, reused bracket factors, length, brackets and lifestyle words are counted. Not detectable: whether a sentence follows from its factor, one-voice reading, one opening summary.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| factor_in_brackets_after_sentence | 45907 | 38788 | 39492 | `backend/narrator/composer.py:157` |
| factor_used_again | 16461 | 11405 | 11786 | `backend/narrator/composer.py:271` |
| section_too_long | 3562 | 3563 | 3562 | `backend/narrator/composer.py:47` |
| lifestyle_tip_outside_health_or_twice | 3692 | 2035 | 4741 | `backend/narrator/composer.py:261` |
| repeated_sentence | 1795 | 1800 | 1352 | `backend/narrator/composer.py:658` |
| connectors | 193 | 23 | 68 | `backend/narrator/composer.py:342` |

Examples:

- `factor_in_brackets_after_sentence` - `dummy_rohan` (mr, personality), cause `backend/narrator/composer.py:157`: Rohan, तुमच्या स्वभावात चांगला आत्मविश्वास आणि पुढाकार घेण्याची ताकद आहे (बुध-रवी - व्यक्तिमत्त्व स्थान).
- `factor_used_again` - `dummy_meera` (hi, health_mind), cause `backend/narrator/composer.py:271`: (व्यक्तित्व भाव का स्वामी व्यय भाव में) x2: अकेले का समय पढ़ने, प्रार्थना या ध्यान में लगाएँ, इससे आपको बहुत कुछ मिलेगा (व्यक्तित्व भाव का स्वामी व्यय भाव में)।
- `section_too_long` - `dummy_arjun` (en, personality), cause `backend/narrator/composer.py:47`: 11 sentences (limit 7)
- `lifestyle_tip_outside_health_or_twice` - `dummy_sara` (mr, health_mind), cause `backend/narrator/composer.py:261`: meditation: रोज वेळेवर झोपा, १० मिनिटे प्राणायाम करा; तब्येतीच्या तक्रारीसाठी डॉक्टरांचा सल्ला घ्या.
- `repeated_sentence` - `dummy_rohan_unknown_time` (hi, question_2), cause `backend/narrator/composer.py:658`: जन्म का समय पता न होने से दशा नहीं बताई जा सकती, क्योंकि दशा के लिए सही जन्म-समय चाहिए।

## Charts that could not be reported on

A birth at the last day of the supported range has no report date inside the ephemeris, so it cannot be scanned (outside the 1900-2050 scope).

- `golden_2149-12-31_delhi` mr: EphemerisRangeError at jpl.py:45
- `golden_2149-12-31_delhi` hi: EphemerisRangeError at jpl.py:45
- `golden_2149-12-31_delhi` en: EphemerisRangeError at jpl.py:45

## Fixed texts (all charts)

| Class | lang | file:line | text |
|---|---|---|---|
