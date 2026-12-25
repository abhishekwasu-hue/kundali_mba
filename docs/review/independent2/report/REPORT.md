# Independent review 2 - reviewer (b), area "report"

Branch `review2-report`, code at `origin/main` 97dd69e. Run date 2026-12-25. Rules narrator, demo/test modes only. Nothing was fixed.

## Result

Critical: 0. Major: 2. Minor: 15.

## What was checked

| Item | Count / scope | Result |
|---|---|---|
| Kundli report, API content and PDF | 5 cases (Rohan, Meera, Arjun, Sara, Rohan with unknown time) x mr/hi/en = 15, plus 1 dark-theme PDF | All ready, all PDFs return 200, all sections present |
| Computed values | lagna, Moon sign and nakshatra, Sun, current dasha for the 4 people; SAV total 337 | Match the expected values |
| Unknown time | 3 languages | No lagna, D1/D9/D10 or dasha; Moon-chart note shown |
| Charts in PDF | North Indian D1, Moon, D9, D10, SAV, Shadbala | Drawn correctly; sample pages rendered to images and looked at |
| Devanagari | mr/hi PDFs, viewed pages | Shaping, headers, footers and Devanagari page numbers fine |
| Answers to questions | all questions in the 15 reports, plus an unclear question and an English question in an mr report | See defects 4, 15 |
| Daily, weekly, monthly, yearly horoscope, varshaphal, alerts | 5 cases x 3 languages (API content) | See defects 3, 10 |
| Transits section | tables and text | See defect 7 |
| Matching report and PDF | Rohan + Meera, 3 languages, plus unknown-time variant (6 PDFs) | 28.5/36 adds up over the eight kootas; see defect 11 |
| Muhurta, panchang | griha pravesh Pune 60 days x 3; panchang Pune and London x 3 | Time zones correct |
| Vastu PDF | 3 properties x 3 languages = 9 | All 200; see defects 13, 14 |
| App screens (Flutter web) | kundli result for Rohan (mr), Rohan unknown time (en), Meera (hi) | No page errors; text matches the API; see defect 16 |
| Invalid input (API) | 31-02-2000, latitude 200, empty place, nonsense place search | 422 / 422 / 422 / empty list |
| Fear, medical, legal, financial wording | reading and word search | Nothing found; health and money lines send the reader to a professional |

Outputs: `rohan/`, `meera/`, `arjun/`, `sara/`, `rohan_unknown_time/` (PDF and Markdown, `free_*.md` holds horoscope/varshaphal/alerts), `matching/` (also muhurta), `vastu/`. The Vastu `.md` files are plain text extracted from the PDFs.

## Defects

All were reproduced unless the row says "by code". None is critical.

| ID | Severity | Screen or file:line | Steps | Expected / actual | Evidence |
|---|---|---|---|---|---|
| REPORT2-1 | major | Health section, Sade Sati / Ashtama Shani note; `backend/narrator/composer.py:403-414` (takes `f.timing[0]` of a finding limited to the report's first 12 months) | Rohan, Sara, Rohan unknown time, any language | The reader should get the real length of the period, or be told it continues. Actual: "Sade Sati: June 2027 - October 2027" (Sara: the same dates for Ashtama Shani). Saturn goes back to Pisces for a few months and returns to Aries in February 2028; for a Taurus Moon Sade Sati runs to about mid-2034. The report's own transit dates show the February 2028 return for Arjun. | `rohan/kundli_en.md` line 95; `sara/kundli_en.md` line 95 |
| REPORT2-2 | major | Unknown-time report: savings answer against Coming years; `composer.py:540-550` and `563-579` use different rules | Rohan, time unknown, question "How can I increase my savings?" | KUNDLI_RULES section 10: no two sections contradict. Actual: the answer says "Periods that favour this are December 2027 - February 2028, July 2028 - December 2031", while Coming years calls December 2029-2030 and December 2030-2031 "a time to prepare and plan" (and December 2027-2028 too). | `rohan_unknown_time/kundli_en.md` lines 129, 161-167 |
| REPORT2-3 | minor | Weekly horoscope; `backend/narrator/horoscope.py` (period "day" and "week" share the `h_moon_house` sentences); `content/free/{mr,hi,en}_horoscope.yaml` | Open the weekly horoscope | Text about the week. Actual: day sentences saying "today" / "आज" appear in the week view. | `rohan/free_en.md` |
| REPORT2-4 | minor | Savings answer; `content/questions/subjects.yaml:5` keyword `gain`, `content/interpretations/en/transit.yaml:2257` | Rohan (en), savings question | Only money sentences. Actual: "Your relationship can gain depth through shared responsibility" (matched on the verb "gain"). | `rohan/kundli_en.md` line 131 |
| REPORT2-5 | minor | 12-month plan; `composer.py:590` (`month.dasha[-1]`) | Rohan or Arjun, plan section | The pratyantar should be named as such. Actual: "(Moon dasha)", "(Jupiter dasha)", "(Rahu dasha)" while the header says Jupiter-Venus or Venus-Saturn dasha. | `rohan/kundli_en.md`, May 2027 |
| REPORT2-6 | minor | PDF page header; `backend/report_templates/report.html:23` (Jinja autoescape inside a CSS string) | Name `Maria D'Souza & Rao`, download PDF | Header shows the name. Actual: `Maria D&#39;Souza &amp; Rao` on every page. (A very long unbroken name is also cut off at the right edge of the title.) | `evidence/R1_header_entities.png` |
| REPORT2-7 | minor | Hindi transit text; `backend/narrator/transit_phrases.yaml:22` with `:117` | Meera (hi), Jupiter transit | "... बच्चों से जुड़ी बातों पर भी". Actual: "... जुड़ी बातें पर भी पड़ती है". | `meera/kundli_hi.md` line 183 |
| REPORT2-8 | minor | Analysis and answers, 3 languages | Read any report | Reason in brackets and natural links. Actual: joining phrases such as "पुढे जाताना", "याच दिशेने", "इससे जुड़कर", "Along the way" between unrelated points; action sentences end in "(practical step)" / "(पुढचे पाऊल)" / "(अमल का कदम)", which is not a reason. | any `kundli_*.md` |
| REPORT2-9 | minor | Unknown-time report | Rohan, time unknown | Say it once (KUNDLI_RULES 13.2). Actual: the same "Dasha needs the birth time ..." sentences appear 6 times. | `rohan_unknown_time/kundli_en.md` |
| REPORT2-10 | minor | Alerts, mr/hi | Open alerts | Natural sentences in the future tense. Actual: "गुरू गोचर - प्रवेश: कर्क" style fragments, and present tense for future dates. | `rohan/free_mr.md` line 88 |
| REPORT2-11 | minor | Matching PDF | mr or hi matching PDF | No stray page. Actual: one bullet alone spills to page 2. | `evidence/R11_matching_orphan.jpg`, `matching/matching_mr.pdf` |
| REPORT2-12 | minor | Kundli PDF pages 1-4 | Any kundli PDF | Compact pages. Actual: large blank areas (a third to half a page) from keep-together blocks. | `rohan/kundli_en.pdf`, `sara/kundli_en_dark.pdf` |
| REPORT2-13 | minor | Vastu PDF, plot with no plan | `plot_bare` | Omit empty sections. Actual: "Checks by category" with only a footnote and a source table with a header row only. | `evidence/R10_vastu_plot_empty.jpg`, `vastu/plot_bare_hi.pdf` |
| REPORT2-14 | minor | Vastu PDF plan drawing | `house_full`, Marathi, page 2 | Labels inside the drawing, readable in print. Actual: "भूमिगत टाकी किंवा बोअरवेल" runs outside the outline; deity names are about 5 px. | `vastu/house_full_mr.pdf` |
| REPORT2-15 | minor | Marriage answer against Family section | Meera, "When is a good time for marriage?" | Consistent timing. Actual: the Family section lists three "good periods to move ahead" (from December 2026), then the answer says no period stands out in five years. They are computed by different rules; a reader sees both. | `meera/kundli_en.md` lines 69, 113 |
| REPORT2-16 | minor | App, House scores panel; `app/lib/screens/result.dart:416-437` | Open a kundli result, mr | Left-aligned list. Actual: entries with short text are centred (houses 2, 4, 5, 9, 10, 11), so the list is ragged. | `evidence/R9_app_house_scores.jpg` |
| REPORT2-17 | minor | English report wording | Transit table; matching (en) | Plain words. Actual: "lagna (ascendant) (aspect)"; matching uses "Chatushpada" / "Keeta" unexplained. | `sara/kundli_en.pdf`, `matching/matching_en.pdf` |

## Not tested

- Astrologer flow (not in this area).
- Android and iOS app; app screens for horoscope, matching and Vastu (their API content and PDFs were checked).
- LLM narrator mode (no keys).
- Paid Vastu report purchase (the PDFs were made with `demo=1`).
- Not every page of every PDF was looked at; pages were sampled, and text was checked through the Markdown.
- Astrological correctness of the yogas and koota tables beyond the expected values listed above.

## Status of the defects

| ID | Status |
|---|---|
| REPORT2-1 | fixed in eafa914 (same as AST2-4). |
| REPORT2-2 | fixed in 09e19b0. |
| REPORT2-3 | fixed in 686040f. |
| REPORT2-4 | fixed in 686040f. |
| REPORT2-5 | fixed in 09e19b0 (composer) and 686040f (wording). |
| REPORT2-6 | fixed in 686040f. |
| REPORT2-7 | fixed in 686040f. |
| REPORT2-8 | not fixed: the joining phrases and the "practical step" note are writing style in three languages; needs a language review. |
| REPORT2-9 | not fixed: each dated section carries the note on purpose (first independent review, tested). |
| REPORT2-10 | fixed in 686040f. |
| REPORT2-11 | fixed in 686040f (a section is not split across pages); the PDF was not inspected by eye again. |
| REPORT2-12 | not fixed: the page layout needs a design pass; keep-together blocks prevent split charts and tables. |
| REPORT2-13 | fixed in 686040f. |
| REPORT2-14 | not fixed: needs a change to the plan drawing (label fitting and type sizes). |
| REPORT2-15 | not fixed: the Family section and the marriage answer use different houses and rules; needs an owner or astrologer decision. |
| REPORT2-16 | fixed in 686040f; no widget test for the alignment. |
| REPORT2-17 | fixed in 686040f. |

## Re-review (25-12-2026, branch `claude/review2-fixes` at 820c394)

The five cases were generated again in mr, hi and en (15 reports and PDFs), with the matching, Vastu and special-name
PDFs. PDF pages were sampled by eye.

| ID | Result | What was seen |
|---|---|---|
| REPORT2-1 | verified | Whole span with the break. During a break the wording is wrong: V2-S2 in the astrology report. |
| REPORT2-2 | verified | Unknown-time Rohan: the savings answer gives "preparing patiently" periods and Coming years says the same. |
| REPORT2-3 | verified | Weekly horoscope, 12 signs x 3 languages x 7 dates: no "today" / "आज" sentence, no empty overview seen. |
| REPORT2-4 | verified | The relationship sentence is gone from the savings answers. |
| REPORT2-5 | verified | The 12-month plan says "pratyantar" / "प्रत्यंतर दशा". |
| REPORT2-6 | verified | `Maria D'Souza & Rao <x> "q" \ y` prints as typed in the header and title. |
| REPORT2-7 | verified | The Hindi aspect sentence no longer has the broken form. |
| REPORT2-10 | verified | Alerts in mr, hi, en are full sentences in the future tense (en: dated statements). |
| REPORT2-11 | verified | Matching PDF mr, hi, en (also unknown time): sections stay whole; no single stray bullet. |
| REPORT2-13 | verified | Bare plot, mr/hi/en demo PDF: no empty checks section or source table. |
| REPORT2-16 | verified | House scores are left-aligned in the web build. |
| REPORT2-17 | verified | Transit table says "ascendant (aspect)"; matching explains Chatushpada and Keeta. The focus-score reasons still read "lagna (ascendant)". |
| REPORT2-8, 9, 12, 14, 15 | not fixed | As the status table says; not re-tested. |
