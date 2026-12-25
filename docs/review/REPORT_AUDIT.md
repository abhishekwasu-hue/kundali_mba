# Report audit (change order 10, before the fixes)

Written by `python tools/report_audit.py --out docs/review/REPORT_AUDIT.md`; do not edit by hand. Checks: `backend/narrator/audit.py`. Regression set: `tests/regression_set.py`.

Scanned: 397 births x 3 languages = 1191 kundli reports, plus the ten A8 question types for each (11910 answers). Groups: combust 30, dummy 5, golden 67, high_latitude 40, lagna_boundary 35, moon_sign_boundary 20, nakshatra_boundary 20, near_midnight 30, near_sunrise 30, near_sunset 30, retrograde 30, uniform 40, unknown_time 20.
A paid report is a subset of the kundli report's sections (same composition), so it has the same instances. Matching, panchang, muhurta, festivals and varshaphal were not composed per chart; their fixed texts are in the last section.
Instances are occurrences, so one cause repeats across reports. 'questions' counts come from the ten-type answers, each composed on its own.

## Summary

| Class | mr instances | hi instances | en instances | births affected | report text (free, paid) | questions | chart data (PDF, web, app) | PDF tables |
|---|---|---|---|---|---|---|---|---|
| A1 Truncated periods | 2980 | 2980 | 2980 | 396 of 397 | 2742 | 5073 | 1125 | 0 |
| A2 Dasha level names | 20099 | 17110 | 17384 | 375 of 397 | 18686 | 17988 | 0 | 17919 |
| A3 One source of truth for windows | 273 | 273 | 274 | 95 of 397 | 277 | 543 | 0 | 0 |
| A4 Report-date correctness | 2262 | 2262 | 2262 | 393 of 397 | 6786 | 0 | 0 | 0 |
| A5 Internal scoring stays internal | 3150 | 2972 | 2978 | 396 of 397 | 3889 | 0 | 4023 | 1188 |
| A6 Dignity wording | 430 | 594 | 594 | 290 of 397 | 748 | 0 | 0 | 870 |
| A7 Explainable scores | 2517 | 2517 | 2517 | 396 of 397 | 0 | 0 | 0 | 7551 |
| A8 Question-specific answers | 17401 | 15580 | 16426 | 396 of 397 | 0 | 49407 | 0 | 0 |
| A9 Section discipline | 6301 | 5211 | 4695 | 396 of 397 | 16207 | 0 | 0 | 0 |
| A10 Narrator quality | 76563 | 61765 | 65009 | 396 of 397 | 153911 | 49426 | 0 | 0 |

## Quality score (A10)

Threshold: 75 of 100 (`REPORT_QUALITY_MIN`). Score = 100 - 100 x (repetition + factor reuse + off-topic share of sentences) - 20 x (bracket share + share of sections with bad connectors + share of over-long sections).

| Language | min | 10% | median | 90% | max | below threshold | mean parts |
|---|---|---|---|---|---|---|---|
| mr | 28.9 | 34.7 | 40.0 | 44.6 | 54.6 | 396 of 396 | repetition 0.06, factor_reuse 0.18, off_topic 0.09, brackets 0.57, connectors 0.04, long_sections 0.69 |
| hi | 39.9 | 45.5 | 49.7 | 52.9 | 56.8 | 396 of 396 | repetition 0.05, factor_reuse 0.13, off_topic 0.08, brackets 0.51, connectors 0.00, long_sections 0.69 |
| en | 31.8 | 40.1 | 45.5 | 49.7 | 55.5 | 396 of 396 | repetition 0.07, factor_reuse 0.14, off_topic 0.08, brackets 0.54, connectors 0.01, long_sections 0.69 |

## A1 Truncated periods

Detection: Table rows are compared exactly. Text is printed by month, so a clipped end that falls in the same month as a real boundary passes, and pratyantar boundaries are not accepted as real (too dense to tell apart). Ranges include the report's favourable and patient windows, not only astrological periods; 'text_end_not_computed' is an end that is neither a period boundary nor a known window edge, so read those before fixing.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| text_start_is_report_date | 1247 | 1247 | 1247 | `backend/narrator/composer.py:560` |
| text_start_is_plan_end | 695 | 695 | 695 | `backend/narrator/composer.py:653` |
| table_end_clipped | 375 | 375 | 375 | `backend/app/part1.py:34` |
| text_end_is_ten_year_horizon | 233 | 233 | 233 | `backend/findings/builder.py:187` |
| text_end_is_plan_end | 106 | 106 | 106 | `backend/narrator/composer.py:520` |
| text_start_is_coming_year_bucket | 96 | 96 | 96 | `backend/narrator/composer.py:582` |
| text_end_is_coming_year_bucket | 76 | 76 | 76 | `backend/narrator/composer.py:582` |
| text_start_is_calendar_year | 60 | 60 | 60 | `backend/narrator/composer.py:508` |
| text_end_is_calendar_year | 54 | 54 | 54 | `backend/narrator/composer.py:508` |
| text_end_is_five_year_horizon | 31 | 31 | 31 | `backend/narrator/composer.py:558` |
| text_date_is_transit_horizon | 7 | 7 | 7 | `engine/transits.py:235` |

Examples:

- `text_start_is_report_date` - `dummy_meera` (mr, money), cause `backend/narrator/composer.py:560`: डिसेंबर 2026 - जुलै 2028 \| पुढाकारासाठी चांगले काळ: डिसेंबर २०२६ - जुलै २०२८, सप्टेंबर २०२९ - जानेवारी २०३०, जानेवारी २०३१ - फेब्रुवारी २०३२.
- `text_start_is_plan_end` - `dummy_rohan` (hi, coming_years), cause `backend/narrator/composer.py:653`: दिसंबर 2027 से जून 2029 \| दिसंबर २०२७ से जून २०२९: तैयारी और योजना का समय; रिश्ते, कला और संतुलन पर काम करें। ऐसे दोस्तों के साथ समय बिताएँ जिनके साथ मन शांत और टिका रहत…
- `table_end_clipped` - `dummy_arjun` (en, dashas), cause `backend/app/part1.py:34`: sun-venus shows end 2036-12-23, computed 2037-10-22
- `text_end_is_ten_year_horizon` - `golden_1906-02-11_nagpur` (mr, coming_years), cause `backend/findings/builder.py:187`: डिसेंबर 2036 ते जून 2037 \| डिसेंबर २०३६ ते जून २०३७: तयारी आणि नियोजनाचा काळ; ज्ञान, मार्गदर्शन आणि विस्तार यांवर काम करा. काही काळ कल्पना भरभरून सुचतात, म्हणून त्या टिप…
- `text_end_is_plan_end` - `dummy_sara` (hi, question_6), cause `backend/narrator/composer.py:520`: नवंबर 2027 - दिसंबर 2027 \| पढ़ाई के लिए अगले १२ महीनों में ये समय साफ़ दिखते हैं: दिसंबर २०२६ - मई २०२७, नवंबर २०२७ - दिसंबर २०२७। इस दौरान की गई मेहनत ज़्यादा काम आ सकत…

## A2 Dasha level names

Detection: Every 'X dasha' / 'X-Y dasha' in text and every bare lord pair in the PDF tables. A level named by other words than महादशा/अंतर्दशा/प्रत्यंतर would be reported. The Flutter app's own rows are not rendered here.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| text_no_level | 14126 | 11137 | 11411 | `content/interpretations/mr/connectives.yaml:18` |
| table_no_level | 5973 | 5973 | 5973 | `backend/i18n/__init__.py:61` |

Examples:

- `text_no_level` - `dummy_rohan` (mr, money), cause `content/interpretations/mr/connectives.yaml:18`: गुरू दशा \| भरवशाच्या मित्रांना सोबत घेऊन तुम्ही मोठी महत्त्वाकांक्षा प्रत्यक्षात आणू शकता (रवी: लाभ स्थान). याच दिशेने, लाभाचा उपयोग आधी आखल्यास तो वाहून जात नाही (केतू:…
- `table_no_level` - `dummy_meera` (hi, pdf), cause `backend/i18n/__init__.py:61`: बुध-शनि
- `text_no_level` - `dummy_arjun` (mr, money), cause `content/interpretations/mr/connectives.yaml:18`: शुक्र दशा \| सेवेचे काम तुम्हाला निष्ठावान पाठीराखे आणि स्थिर उत्पन्नाशी जोडू शकते (लाभ स्थानाचा स्वामी सेवा स्थानात). याच दिशेने, तुमची पारख आता छान परिपक्व होऊ शकते आणि…
- `table_no_level` - `dummy_sara` (hi, pdf), cause `backend/i18n/__init__.py:61`: गुरु-शनि
- `text_no_level` - `golden_1850-01-01_pune` (mr, career), cause `content/interpretations/mr/connectives.yaml:18`: राहू दशा \| दिवसाचे मुख्य कर्तव्य ठरवा आणि त्याला आपले सर्वात ताजे लक्ष द्या (तुमचे काम आणि दिनक्रम). सोबतच, कामाच्या प्रक्रियेतील छुपे दोष ओळखणे ही तुमची खास देणगी असू श…

## A3 One source of truth for windows

Detection: Windows are recognised from the current templates (phrases.yaml, connectives.yaml). Windows of different topics may differ by design; only the same label twice and clashes with the plan's tone are counted.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| window_against_plan | 214 | 214 | 214 | `backend/narrator/composer.py:372` |
| label_two_ranges | 59 | 59 | 60 | `backend/narrator/composer.py:362` |

Examples:

- `window_against_plan` - `dummy_rohan` (mr, question_4), cause `backend/narrator/composer.py:372`: question_4 calls (2027, 11) prepare for money; plan_12m calls it support
- `label_two_ranges` - `dummy_meera` (hi, education:support), cause `backend/narrator/composer.py:362`: learning: (2026, 12)..(2028, 7), (2030, 8)..(2032, 2) / question_1: (2026, 12)..(2027, 12)
- `window_against_plan` - `golden_1945-10-14_nagpur` (mr, personality), cause `backend/narrator/composer.py:372`: personality calls (2028, 5) support for personality; plan_12m calls it prepare
- `label_two_ranges` - `golden_1919-09-28_jaipur` (hi, health:support), cause `backend/narrator/composer.py:362`: health_mind: (2027, 6)..(2029, 8), (2029, 10)..(2030, 4) / question_1: (2027, 6)..(2030, 4)
- `window_against_plan` - `golden_1959-03-31_amritsar` (mr, learning), cause `backend/narrator/composer.py:372`: learning calls (2028, 2) support for education; plan_12m calls it prepare

## A4 Report-date correctness

Detection: Header, current flags and month plan are structural. 'Current' claims made in free prose are not parsed.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| change_inside_month_not_shown | 1926 | 1926 | 1926 | `backend/findings/builder.py:174` |
| first_month_before_report_date | 298 | 298 | 298 | `backend/findings/builder.py:155` |
| first_month_not_running_period | 38 | 38 | 38 | `backend/findings/builder.py:174` |

Examples:

- `change_inside_month_not_shown` - `dummy_rohan` (mr, plan_12m), cause `backend/findings/builder.py:174`: changes on 2027-03-27 \| मार्च २०२७: पुढाकारासाठी अनुकूल काळ. विश्वासातील व्यक्तीकडून आपल्या प्रगतीबद्दल प्रामाणिक मत घ्या आणि एक बदल करा. स्वतःला दिलेले छोटे शब्द खरोखर …
- `first_month_before_report_date` - `dummy_meera` (hi, plan_12m), cause `backend/findings/builder.py:155`: report date 2026-12-24, plan starts 2026-12-01
- `first_month_not_running_period` - `golden_1929-02-28_thiruvananthapuram` (en, plan_12m), cause `backend/findings/builder.py:174`: on 2027-03-18 pratyantar sun, the plan tells venus (of the 15th)
- `change_inside_month_not_shown` - `dummy_arjun` (hi, plan_12m), cause `backend/findings/builder.py:174`: changes on 2027-05-21 \| मई २०२७: पहल के लिए अनुकूल समय। अपनी साप्ताहिक दिनचर्या देखें और सबसे ज़रूरी काम के लिए एक घंटा बचाकर रखें। आपके मन में संतोष रह सकता है, जिससे ब…
- `first_month_before_report_date` - `dummy_sara` (en, plan_12m), cause `backend/findings/builder.py:155`: report date 2026-12-24, plan starts 2026-12-01

## A5 Internal scoring stays internal

Detection: Score table, app data, labels and the two engine labels in brackets. Other internal wording is not sought.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| engine_label_in_text | 1413 | 1235 | 1241 | `backend/narrator/composer.py:492` |
| score_sent_to_app | 937 | 937 | 937 | `backend/app/part1.py:95` |
| score_table_printed | 396 | 396 | 396 | `backend/report_templates/report.html:146` |
| dignity_points_name_no_sign | 313 | 313 | 313 | `backend/app/part1.py:98` |
| dasha_levels_same_label | 91 | 91 | 91 | `backend/findings/transits.py:150` |

Examples:

- `engine_label_in_text` - `dummy_rohan` (mr, career), cause `backend/narrator/composer.py:492`: घरात शिरण्यापूर्वी एखादी छोटी सवय पाळून कार्यालयाचा ताण दाराबाहेरच ठेवा (सेवा स्थानाचा स्वामी सुख स्थानात). शिवाय, तसेच काम करणाऱ्या व्यक्तीकडून शिकल्यास अधिक चांगली पद्…
- `score_sent_to_app` - `dummy_meera` (hi, part1.focus), cause `backend/app/part1.py:95`: saturn: score 12.0
- `score_table_printed` - `dummy_arjun` (en, pdf), cause `backend/report_templates/report.html:146`: Scores of the focus planets
- `dignity_points_name_no_sign` - `dummy_sara` (mr, part1.focus), cause `backend/app/part1.py:98`: jupiter: 'स्वराशी / उच्च राशी'
- `dasha_levels_same_label` - `golden_1919-09-28_jaipur` (hi, part1.focus), cause `backend/findings/transits.py:150`: jupiter: 'दशा स्वामी' listed 2 times

## A6 Dignity wording

Detection: The vague phrase is searched as text; the planet table's dignity is compared with engine.positions.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| own_or_exalted_table | 290 | 290 | 290 | `backend/i18n/strings.yaml:189` |
| own_or_exalted_text | 140 | 304 | 304 | `backend/narrator/transit_phrases.yaml:182` |

Examples:

- `own_or_exalted_table` - `dummy_meera` (mr, pdf), cause `backend/i18n/strings.yaml:189`: स्वराशी / उच्च
- `own_or_exalted_text` - `dummy_arjun` (hi, planets_now), cause `backend/narrator/transit_phrases.yaml:182`: अभी उसका असर आपके जीवन के इस क्षेत्र पर है: साहस, संपर्क और अपनी मेहनत (सिंह राशि, २.५८ अंश)। अच्छी सलाह, सीखने के मौके और काम बढ़ाने में मदद मिलती है। आने वाले वर्ष में…
- `own_or_exalted_table` - `dummy_sara` (mr, pdf), cause `backend/i18n/strings.yaml:189`: स्वराशी / उच्च
- `own_or_exalted_text` - `golden_1850-01-01_pune` (hi, planets_now), cause `backend/narrator/transit_phrases.yaml:182`: अभी उसका असर आपके जीवन के इस क्षेत्र पर है: खर्च, आराम और एकांत (सिंह राशि, २.५८ अंश)। अच्छी सलाह, सीखने के मौके और काम बढ़ाने में मदद मिलती है। उसी की दशा चलने से यह अस…
- `own_or_exalted_table` - `golden_1906-02-11_nagpur` (mr, pdf), cause `backend/i18n/strings.yaml:189`: स्वराशी / उच्च

## A7 Explainable scores

Detection: Structural. A house is counted when another with fewer bindus scores higher and no key line is printed.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| more_bindus_lower_score | 2517 | 2517 | 2517 | `backend/report_templates/report.html:105` |

Examples:

- `more_bindus_lower_score` - `dummy_rohan` (mr, house 1), cause `backend/report_templates/report.html:105`: house 1: 22 points 4.2/10; house 12: 20 points 4.9/10; no key printed
- `more_bindus_lower_score` - `dummy_meera` (en, house 1), cause `backend/report_templates/report.html:105`: house 1: 26 points 4.6/10; house 3: 23 points 6.8/10; no key printed
- `more_bindus_lower_score` - `dummy_arjun` (hi, house 1), cause `backend/report_templates/report.html:105`: house 1: 29 points 4.7/10; house 6: 28 points 7.2/10; no key printed
- `more_bindus_lower_score` - `dummy_sara` (mr, house 2), cause `backend/report_templates/report.html:105`: house 2: 35 points 6.2/10; house 1: 33 points 7.5/10; no key printed
- `more_bindus_lower_score` - `dummy_rohan_unknown_time` (en, house 1), cause `backend/report_templates/report.html:105`: house 1: 40 points 7.0/10; house 3: 29 points 7.8/10; no key printed

## A8 Question-specific answers

Detection: PARTIAL. Library sentences carry no topic tags, so 'other subject' is a keyword rule (subjects.yaml); whether the answer's factors and timing are right for the question cannot be checked until QUESTION_MAP.md exists (it does not).

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| other_subject_sentence | 9373 | 7552 | 8398 | `backend/narrator/composer.py:479` |
| no_direct_answer_first | 3960 | 3960 | 3960 | `backend/narrator/composer.py:448` |
| divisional_chart_not_used | 2772 | 2772 | 2772 | `backend/narrator/composer.py:276` |
| type_has_no_own_factor_set | 792 | 792 | 792 | `backend/narrator/composer.py:46` |
| same_windows_for_other_topic | 495 | 495 | 495 | `backend/narrator/composer.py:453` |
| no_timing | 9 | 9 | 9 | `backend/narrator/composer.py:553` |

Examples:

- `other_subject_sentence` - `dummy_rohan` (mr, question_1:career), cause `backend/narrator/composer.py:479`: [lord_10_in_12 -> travel] दूरच्या ठिकाणांशी किंवा संस्थांशी जोडलेले काम तुम्हाला उत्तम जमू शकते (कर्म स्थानाचा स्वामी व्यय स्थानात).
- `no_direct_answer_first` - `dummy_meera` (hi, question_1), cause `backend/narrator/composer.py:448`: काम और करियर के बारे में आपकी कुंडली और आने वाला समय यह बताते हैं।
- `divisional_chart_not_used` - `dummy_arjun` (en, question_1), cause `backend/narrator/composer.py:276`: career: no D10
- `type_has_no_own_factor_set` - `dummy_sara` (mr, question_2), cause `backend/narrator/composer.py:46`: asked job_change, answered as career
- `same_windows_for_other_topic` - `golden_1850-01-01_pune` (hi, question_10), cause `backend/narrator/composer.py:453`: question_10:children has the windows of question_5:marriage

## A9 Section discipline

Detection: PARTIAL. No topic tags yet: the same keyword rule, applied to library sentences only.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| off_topic_sentence | 5905 | 4815 | 4299 | `backend/narrator/composer.py:276` |
| partnership_without_heading | 396 | 396 | 396 | `backend/narrator/composer.py:718` |

Examples:

- `off_topic_sentence` - `dummy_rohan` (mr, career), cause `backend/narrator/composer.py:276`: [lord_6_in_4 -> home,health] घरात शिरण्यापूर्वी एखादी छोटी सवय पाळून कार्यालयाचा ताण दाराबाहेरच ठेवा (सेवा स्थानाचा स्वामी सुख स्थानात).
- `partnership_without_heading` - `dummy_meera` (hi, family), cause `backend/narrator/composer.py:718`: जीवनसाथी या साझेदार का भरोसा जीतने की आपमें अच्छी क्षमता है (बुध-शुक्र - साझेदारी भाव)।
- `off_topic_sentence` - `dummy_arjun` (mr, career), cause `backend/narrator/composer.py:276`: [lord_10_in_2 -> home] वक्तृत्व, अर्थकारण, खाद्यपदार्थ किंवा घरचा उद्योग यांत चांगले भवितव्य असलेले काम मिळू शकते (कर्म स्थानाचा स्वामी धन स्थानात).
- `partnership_without_heading` - `dummy_sara` (hi, family), cause `backend/narrator/composer.py:718`: जीवनसाथी या साझेदार का भरोसा जीतने की आपमें अच्छी क्षमता है (शुक्र-गुरु-शनि - साझेदारी भाव)।
- `off_topic_sentence` - `dummy_rohan_unknown_time` (mr, career), cause `backend/narrator/composer.py:276`: [lord_6_in_3 -> health] ताण कमी करण्यासाठी आणि निश्चय वाढवण्यासाठी रोज भरभर चाला (सेवा स्थानाचा स्वामी पराक्रम स्थानात).

## A10 Narrator quality

Detection: PARTIAL. Repetition, connectors, reused bracket factors, length, brackets and lifestyle words are counted. Not detectable: whether a sentence follows from its factor, one-voice reading, one opening summary.

| Defect | mr | hi | en | cause |
|---|---|---|---|---|
| factor_in_brackets_after_sentence | 50902 | 43104 | 43777 | `backend/narrator/composer.py:167` |
| factor_used_again | 16372 | 11235 | 11564 | `backend/narrator/composer.py:276` |
| section_too_long | 3562 | 3563 | 3562 | `backend/narrator/composer.py:43` |
| lifestyle_tip_outside_health_or_twice | 3710 | 2037 | 4678 | `backend/narrator/composer.py:266` |
| repeated_sentence | 1800 | 1806 | 1357 | `backend/narrator/composer.py:731` |
| connectors | 217 | 20 | 71 | `backend/narrator/composer.py:347` |

Examples:

- `factor_in_brackets_after_sentence` - `dummy_rohan` (mr, personality), cause `backend/narrator/composer.py:167`: Rohan, तुमच्या स्वभावात चांगला आत्मविश्वास आणि पुढाकार घेण्याची ताकद आहे (बुध-रवी - व्यक्तिमत्त्व स्थान).
- `factor_used_again` - `dummy_meera` (hi, health_mind), cause `backend/narrator/composer.py:276`: (व्यक्तित्व भाव का स्वामी व्यय भाव में) x2: अकेले का समय पढ़ने, प्रार्थना या ध्यान में लगाएँ, इससे आपको बहुत कुछ मिलेगा (व्यक्तित्व भाव का स्वामी व्यय भाव में)।
- `section_too_long` - `dummy_arjun` (en, personality), cause `backend/narrator/composer.py:43`: 11 sentences (limit 7)
- `lifestyle_tip_outside_health_or_twice` - `dummy_sara` (mr, health_mind), cause `backend/narrator/composer.py:266`: meditation: रोज वेळेवर झोपा, १० मिनिटे प्राणायाम करा; तब्येतीच्या तक्रारीसाठी डॉक्टरांचा सल्ला घ्या.
- `repeated_sentence` - `dummy_rohan_unknown_time` (hi, question_2), cause `backend/narrator/composer.py:731`: जन्म का समय पता न होने से दशा नहीं बताई जा सकती, क्योंकि दशा के लिए सही जन्म-समय चाहिए।

## Charts that could not be reported on

A birth at the last day of the supported range has no report date inside the ephemeris, so it cannot be scanned (outside the 1900-2050 scope).

- `golden_2149-12-31_delhi` mr: EphemerisRangeError at jpl.py:45
- `golden_2149-12-31_delhi` hi: EphemerisRangeError at jpl.py:45
- `golden_2149-12-31_delhi` en: EphemerisRangeError at jpl.py:45

## Fixed texts (all charts)

| Class | lang | file:line | text |
|---|---|---|---|
| A6 | - | `backend/narrator/transit_phrases.yaml:184` | hi: "अपनी या उच्च राशि और शुभ भाव में होने से उसे अच्छा बल मिलता है।" |
| A6 | - | `backend/narrator/transit_phrases.yaml:185` | en: "Its own or exalted sign, in a helpful house, gives it good strength." |
| A6 | - | `backend/narrator/transit_phrases.yaml:191` | mr: "येत्या वर्षभरात तो {sign} राशीत जाईल; ही त्याची स्वतःची किंवा उच्च रास अनुकूल स्थानात असल्याने तेव्हा चांगले बळ मिळ |
| A6 | - | `backend/narrator/transit_phrases.yaml:192` | hi: "आने वाले वर्ष में वह {sign} राशि में जाएगा; वह उसकी अपनी या उच्च राशि है और भाव भी अनुकूल है, इसलिए तब उसे अच्छा बल |
| A6 | - | `backend/narrator/transit_phrases.yaml:193` | en: "Within the coming year it moves to the {sign} sign, its own or exalted sign in a helpful house, which will give it  |
| A5 | - | `app/lib/screens/result.dart:577` | the app shows the focus-planet score table |
| A8 | - | `docs/narrator/QUESTION_MAP.md:0` | missing: no factor set per question type |
