# Independent review 2 (a): astrology - `main` at 97dd69e, 2026-12-25

**Result: 0 critical, 4 major, 1 minor.** The calculations match independent computation. The defects are in how the
results are selected and presented (muhurta rules, unknown birth time, Saturn periods, one Vastu door case).

## Blind comparison (four people)

`MY_VALUES.md` was committed (ac73b1d) before the answer key was opened.

| Person | Item | Mine | Key | App | Verdict |
|---|---|---|---|---|---|
| Rohan | Lagna | Virgo 27°18'22" | Virgo 27°18' | Virgo 27°18'23" | match |
| Rohan | Moon / nakshatra | Taurus 18°55'48", Rohini 3 | Taurus 18°55', Rohini 3 | Taurus 18°55'48", Rohini 3 | match |
| Rohan | Sun | Cancer 28°23'42" | Cancer 28°23' | Cancer 28°24'02" | match |
| Rohan | Dasha 24-12-2026 | Jupiter-Venus | Jupiter-Venus | Jupiter-Venus | match |
| Meera | Lagna | Sagittarius 23°17'34" | Sagittarius 23°17' | Sagittarius 23°17'34" | match |
| Meera | Moon / nakshatra | Scorpio 5°23'56", Anuradha 1 | Scorpio 5°23', Anuradha 1 | Scorpio 5°23'57", Anuradha 1 | match |
| Meera | Sun | Capricorn 11°46'15" | Capricorn 11°46' | Capricorn 11°46'36" | match |
| Meera | Dasha | Mercury-Saturn | Mercury-Saturn | Mercury-Saturn | match |
| Arjun | Lagna | Gemini 20°36'48" | Gemini 20°36' | Gemini 20°36'48" | match |
| Arjun | Moon / nakshatra | Scorpio 10°22'21", Anuradha 3 | Scorpio 10°22', Anuradha 3 | Scorpio 10°22'22", Anuradha 3 | match |
| Arjun | Sun | Libra 16°21'00" | Libra 16°20' | Libra 16°21'21" | match (rounding) |
| Arjun | Dasha | Venus-Saturn | Venus-Saturn | Venus-Saturn | match |
| Sara | Lagna | Scorpio 1°39'41" | Scorpio 1°39' | Scorpio 1°39'41" | match |
| Sara | Moon / nakshatra | Virgo 28°38'44", Chitra 2 | Virgo 28°38', Chitra 2 | Virgo 28°38'45", Chitra 2 | match |
| Sara | Sun | Aquarius 27°36'12" | Aquarius 27°36' | Aquarius 27°36'32" | match |
| Sara | Dasha | Jupiter-Saturn | Jupiter-Saturn | Jupiter-Saturn | match |

The key asks to check the birth-time note for Rohan and Sara. Neither report shows one for an exact time: the lagnas
are 2.7° and 1.7° from the border and `KUNDLI_RULES.md` section 7 asks for it within 1°. This follows the rule.

## What was checked

| Area | How | Result |
|---|---|---|
| Positions, lagna, sign, retrograde, house | 404 charts (4 people + 400 random, 1860-2098, latitude -60..60) vs pyswisseph | within 0.3" (Moon 2", lagna 3.4") of geometric positions; no sign mismatch |
| Vimshottari, 3 levels | same charts, own arithmetic | no mismatch |
| Vargas D2-D60 (15), Ashtakavarga BAV/SAV (total 337) | 404 charts vs PyJHora (Parashara methods) | no mismatch |
| Shadbala | code read against BPHS ch. 26-27; ranges and sums on 404 charts | no formula defect found; not validated against a hand-checked chart |
| Ayanamsa (Lahiri, KP, Raman, true Chitra) | 4 dates vs Swiss Ephemeris | within 1" (true Chitra up to 16") |
| Panchang | 6 places x 43 days (incl. Pune and London today) | sunrise/sunset 4 s, moonrise 88 s, limb ends 45 s |
| Transits, events, timeline | 461 dated events and today's signs for 5 reports | all confirmed |
| Focus-planet ranking | reasons compared with `weights.yaml` for 4 people | consistent |
| Matching | all 11,664 nakshatra-pada pairs vs PyJHora "north"; Rohan + Meera by hand (28.5/36) | differences looked at are table variants or PyJHora faults; not every variant was traced |
| Muhurta | griha pravesh Pune, 60 days; every window re-checked for tithi, yoga, karana, Rahu/Yama/Gulika | windows obey the coded rules; see AST2-1 |
| Varshaphal | solar return for 4 people x 2 years | Sun returns within 0.1" |
| Reports (rules narrator) | 4 people + Rohan unknown time: `validate()` returns no problem | see AST2-4 |
| Time zones | Sara (London, UTC+0) and Indian history rules (code read) | correct for the cases used |
| Edge cases | 31-02-2000 gives 422; unknown place gives an empty result | ok |
| Vastu maths | 8/16/32 zones at 36,000 headings; north turned 0/37/90/180/271°; door padas on both grids | correct, except AST2-5 |
| KP | feature flag `kp: false`; only KP-ayanamsa positions exist | not offered, not reviewed further |

Evidence: `evidence/numeric_checks.txt`, `evidence/defect_runs.txt`, `evidence/sade_sati.txt`, plus the main scripts.

## Defects

All were reproduced by running the engine or API. Where the screen is named from code only, this is said.

| ID | Severity | Screen or file:line | Steps | Expected vs actual |
|---|---|---|---|---|
| AST2-1 | major | Muhurta finder; `engine/muhurta.py:46-70` (no `months` for `marriage`, `griha_pravesh`) | Search griha pravesh or marriage, Pune, 8 Jan - 5 Feb 2027, or 8 Apr - 5 May 2027 | Expected: the widely published lists give no new-house or marriage muhurta in Pausha or Chaitra (new house entry: mainly Magha, Phalguna, Vaishakha, Jyeshtha). Actual: griha pravesh on 15, 20, 28 Jan (Pausha) and 23, 28 Apr (Chaitra); marriage on 6 Pausha and 6 Chaitra dates. The brief's own 60-day search puts 15 Jan at the top. `OPEN_QUESTIONS` B49 mentions missing solar-month limits, not lunar months. The month list is my knowledge of the tradition; an astrologer should confirm it. |
| AST2-2 | major | Divisional charts viewer; `backend/app/free_profiles.py:95-104`, `app/lib/screens/free/tools.dart:229-240` | Profile with unknown birth time, `GET /profiles/{id}/vargas/9`, `/10`, `/60` | Expected: the report's note says no navamsa or dashamsha chart is given (also B140); Moon and fast points in D9/D10/D60 depend on the hour. Actual: 200 with full planet placements from 12:00 (the noon lagna is withheld). From code: the screen adds only the line `accUnknown` ("I don't know"), which does not explain that the chart is unreliable. |
| AST2-3 | major | Report and result screen: planet table "Strength", Shadbala bars, house points; `engine/chart.py` (shadbala call), `backend/app/part1.py:82-83`, `backend/report_templates/report.html:100` | Rohan, birth time unknown; compare with 00:30, 06:30, 10:30, 18:30 | Expected (`KUNDLI_RULES` 7): time-dependent results are marked. Actual: strong / to-nurture flags and ratios from 12:00 are shown unmarked. Sun, Mercury and Saturn change verdict with the hour (noon: Saturn 0.94 "to nurture"; 00:30: 1.25 "strong", Sun 0.83). B140 records that Shadbala uses 12:00; the reader is not told. |
| AST2-4 | major | Report, health section and periods; `backend/findings/builder.py:297-311`, `backend/narrator/composer.py:403-413` | Rohan (exact or unknown time), report dated 25-12-2026 | Expected: Sade Sati told with its real span, as something ahead. Actual: "This is a time for patience ... (Sade Sati: June 2027 - October 2027)". He is not in it now, and it returns 23 Feb 2028 and runs to Jul 2034; no later phase is mentioned in the report text. Only phases starting within 365 days are used, so coming years and question windows for 2028-2030 are also worked out as if there were none ("December 2027 - June 2029: favourable"; unknown time: career windows 2028-2030 "stand out"). Affects anyone whose first phase is short because of retrogression (also Sara: Ashtama Shani shown as Jun-Oct 2027, returns 2028-2030). |
| AST2-5 | minor | Vastu door result; `engine/vastu/mandala.py` `Frame.pada` (81 grid) | Square plan, north up, door on the east wall in the last ninth near the south-east | Actual: pada `S1`; the text says the door is "in the first part of the south side" and gives the south remedy, for an east-facing door. `docs/modules/vastu.md` defines the corner square this way, so the fix is in the wording (name it the south-east corner). The same happens at the other three corners. |

## Observations (not counted)

- Planet positions are geometric by default (`apparent_positions=False`, the PyJHora convention). Against the apparent
  positions most software shows, they differ by up to 60" (Mercury), and tithi/yoga end times by about 45 s. No sign or
  nakshatra difference arose for the four people. It would matter only within about 1' of a boundary.
- Yuddha bala moves the whole strength difference (up to 219 virupas); B. V. Raman divides it by the difference of the
  disc diameters. Worth an astrologer's check.
- `backend/findings/builder.py` `transit_sign` uses default settings, not the chart's (no effect on normal reports).

## Not tested, and why

- Screens were not driven in a browser or app: this review is of the calculations; other reviewers cover the UI.
  No server or database was started, so no PostgreSQL database was created.
- Shadbala and Tajika year lord / Mudda against a hand-verified source: none is available (`tests/golden/manual` is
  empty), and PyJHora is known to differ.
- Yogini and Char dasha numerically (code read only); festivals; horoscope text; LLM narration (no key).
- Marathi and Hindi wording quality; astrologer consultation flow (not in this area).

## Status of the defects

| ID | Status |
|---|---|
| AST2-1 | fixed in 4c53f08. Month lists in `config/muhurta.yaml`; astrologer to confirm (OPEN_QUESTIONS B162). |
| AST2-2 | fixed in fdc393d. Without a birth time only D1 is given; other divisions answer 422 `birthTimeNeeded`. |
| AST2-3 | fixed in fdc393d. No Shadbala or strength verdict in API, app or PDF; report points and strengths no longer use Shadbala or the navamsa. |
| AST2-4 | fixed in eafa914, with 09e19b0 for one tone across sections (B163). |
| AST2-5 | fixed in 698b6eb (wording only). |

## Re-review (25-12-2026, branch `claude/review2-fixes` at 820c394)

By a reviewer who did not write the fixes. The reproductions were run again through the engine, the API (PostgreSQL),
the web build and rendered PDF pages.

| ID | Result | What was seen |
|---|---|---|
| AST2-1 | verified | Both Pune ranges give no griha pravesh or marriage window (rejected: `month`, `kharmas`, `weekday`). Every year 2026-2034 still has windows (griha pravesh 10-22 days, marriage 14-32), all in the listed months, none in an adhik month. From 25-12-2026 the first windows are 11-02-2027. The astrologer still has to confirm the lists (B162). |
| AST2-2 | verified, with a new minor defect (V2-S1) | Unknown time: D2, D9, D10, D60 and chalit answer 422 `birthTimeNeeded`; D1 has no lagna. |
| AST2-3 | verified | API: `shadbala` empty, `strong` null. App, light and dark PDF: the note, and "-" in the strength column. |
| AST2-4 | verified, with a new minor defect (V2-S2) | Rohan: June 2027 - July 2034 with the break, in mr, hi and en; Sara's Ashtama Shani with both breaks. 150 random charts (half without a birth time), en: no month or period that one section calls favourable is called a time to prepare by the plan, the coming years or an answer. |
| AST2-5 | verified | The four first-square texts name the corner in mr, hi, en. On the 64-square view (not a change of this fix) an east-wall door near the south end is highlighted as E8 while the check and its text say S1. |

New defects:

| ID | Severity | Where | What |
|---|---|---|---|
| V2-S1 | minor | Divisional charts screen, `app/lib/screens/free/tools.dart` (`_division = 9`) | For a person without a birth time the screen now opens on D9 and shows "This needs the birth time." with a "Try again" that can never succeed; D1 has to be picked from the list. Expected: open on D1, or offer no other division. |
| V2-S2 | minor | Health section during a retrograde break, `backend/narrator/composer.py` `saturn()` (`running`) | Rohan, report date 15-11-2027: "... lies ahead, and you have time to prepare (Sade Sati: June 2027 - July 2034; ...)", although it began in June 2027. |

Also: `config/muhurta.yaml` points to OPEN_QUESTIONS B144; the entry is B162.
