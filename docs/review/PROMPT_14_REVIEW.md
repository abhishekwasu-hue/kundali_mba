# PROMPT 14 independent review (detailed patrika)

Reviewed: `docs/owner/PROMPT_14_DETAILED_PATRIKA.md` against merged PR #31 and open PR #32.

## Found and fixed

| # | Finding | Fix |
|---|---|---|
| 1 | Unquoted commas in YAML flow maps cut sentences short in the printed report: the intro boxes of Sade Sati, KP, Varshaphal ("मुंथा" alone) and Transits, and one English note on a doubtful Moon sign. Also one career definition (`fire_metal`, PROMPT 13). | Quoted. `test_yaml_language_maps.py` scans every YAML file. |
| 2 | Without a birth time the dashas were printed with no warning, the Jaimini Char dasha (which starts from the lagna) was computed from a made-up noon, and the Jaimini karakas had no caveat. The Varshaphal note did not cover the year lord or Mudda dasha. | Notes added in three languages; Char dasha left out with the reason. |
| 3 | D1.8 asks for the source of every yoga; the yoga table had none. | Source column. |
| 4 | D1.8 asks for all Manglik cancellation rules; only those that applied were shown. | The rules checked are listed. |
| 5 | D1.17 asks for the KP ayanamsa as a setting, shown on the page; it was fixed in code and unnamed. | `kp_ayanamsa` in `config/reports.yaml`; name printed with the value. |
| 6 | Hindi phrases used "स्थान" for a house against the project's Hindi word list; the detailed phrases were not checked against the word lists as a whole (D3.5). | Reworded; `test_detailed_phrases.py`. |
| 7 | Mantra counts were in Latin digits in Marathi and Hindi. | Devanagari numerals; the rule check now rejects Latin digits. |
| 8 | A table head or caption could stand alone at the foot of a column or page (Char dasha, Pratyantar tables). | Print CSS. |

The 30 sample PDFs, their screenshots, `page_counts.md` and `detailed_rules_{mr,hi}.md` were regenerated.

## Checks

- `pytest engine backend` with PostgreSQL: passed; one test is skipped by pytest itself (`engine/tests/test_golden.py:38`,
  empty parameter set). It ran while some fixes were being made, so the `test_detailed*` files were run again afterwards.
- ruff, the `--check` export tools, `check_detailed_rules.py`, `check_guidance.py`, `interchangeability.py --check`: passed.
- `detailed_regression.py`: 305 births in 3 languages, no problems.
- Looked at: sample PDF pages in the three languages (with and without a birth time) and phone and desktop screenshots.
  Not every page of all thirty was read.
- Public repository: the sample births are fictional (`tests/regression_set.py`); no Lal Kitab text is committed.
- Not run: Flutter (the app is unchanged by this review), Docker, the end-to-end stack.

## Open

- Owner inputs, unchanged: Lal Kitab source pages (section hidden), price, astrologer review, native read of mr/hi.
- Departures from the change order that are logged and need the owner's decision: B551 (no ghatak or "favourable"
  tables), B590/B610 (screenshots for two births per language only), B591 (small print to reach the page range),
  B600 (badges read supportive / both sides / needs care instead of met / partly / not met), B602 (mantra counts and
  daan against KUNDLI_RULES section 3).
- Bhava bala totals have no independent oracle (B605).
- Varshaphal without a birth time still draws an annual chart and muntha from the noon lagna, labelled provisional.
  Whether to leave them out instead is an astrologer's call.
- Cosmetic: a period that began before birth reads "age 0 to 0"; each mahadasha title appears twice (heading and
  result box).
- PR #32's description has no page counts or open questions; those are in PR #31 and `page_counts.md`.
- The samples are now committed twice in the branch history (about 23 MB each); a squash merge of PR #32 avoids that.
