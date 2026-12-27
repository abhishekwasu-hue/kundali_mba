# PROMPT 15 independent review (karma-centred guidance)

Reviewed: `docs/owner/PROMPT_15_KARMA_GUIDANCE.md` against PR #33 (`claude/prompt15`, head `c1bb549`).

## Found and fixed

### High

| # | Finding | Fix |
|---|---|---|
| H1 | The app and web result screen drew no factor card, tempering note or table note (K2.1). | `app/lib/widgets/factor_card.dart`, used by the result screen, report blocks, documents and answers. |
| H2 | A short card could take the place of the full one: "Sides of your nature to manage" came out empty and some guidance (Mercury's) was never printed in full, in all three languages. Without a birth time the same happened to a weak Moon or Venus. | A short card never replaces the full one; the manage part holds a full card for every weakness. The regression now fails on a short card with no full one. |
| H3 | Answers to questions dropped their cards and notes. | The assistant returns and the app shows them. |

### Medium

| # | Finding | Fix |
|---|---|---|
| M1 | A tempered "care" reading stayed labelled "care" in the report and answer tables. | Relabelled, with the note under the table. |
| M2 | The offset sentence claimed experience when no track record was given. | Separate sentences for resilience and track record. |
| M3 | Tempering conditions were "If ..." fragments. | Full sentences. |
| M4 | 89 records gave a card opening with "It also asks" (and the mr/hi forms). | Opening rewritten. |
| M5 | A card's "why" did not name the chart fact it came from. | Names the planet, sign, house or lord. |
| M6 | Wrong mr/hi ordinals (१व्या, 1वें) and a wrong mr case ending on house names. | Corrected. |
| M7 | mr/hi report cards showed the source as "BPHS 24, v. 12"; a theme card printed its citation twice. | Source localised; duplicate removed. |
| M8 | K2.4: the libraries of earlier change orders, printed in the same reports, used money-size words (large purchase, बड़ी रकम, मोठा खर्च). The tool only reported them. | About 75 lines reworded; `check_karma.py` now fails on them, list items included. |
| M9 | K1: short items remained (cancellation-rule line in hi/en, two birth-time lines and three others in mr). | Full sentences; 0 short items in 305 births. |
| M10 | K1.4 asks for counts per section; the tool gave totals only. | Per-section table in `counts.md`. |

### Low

- Resilience printed bare SAV numbers; an awkward "placed as" sentence; a "why" naming Venus twice. Fixed.
- The free-text note on hard times was sent (redacted) to the model, which has no use for it. It is now never sent.

## For the PR description (current values)

- Validator, 305 births x 3 languages: missing guidance 0, card-rule problems 0, twice in full 0, short without full 0.
  Short items before -> after: report mr 1052 -> 0, en 33 -> 0, hi 0 -> 0; patrika mr 605 -> 0.
  Report cards full / short: mr 11900 / 6298, hi 11894 / 6322, en 11894 / 6196. Tempered verdicts: report 1813,
  patrika 84 in each language. Full table: `samples/karma_guidance/counts.md`.
- Guidance library: 193 entries, 1,351 texts per language.
- Shared text between charts (limit 15%, unchanged): mr 9.36, hi 10.97, en 10.15.
- Tempering thresholds (`config/karma.yaml`, our own, B700): only "care" verdicts, when resilience is high (score 4 or
  more) or the track record strong (5 points or more, without poor results or still recovering).
- New optional form fields: `years_in_field`, `past_results`, `systems`, `hard_times`, `hard_times_note`.
- Open questions: B700-B713.

The description on GitHub still shows the older counts and says the note reaches the model redacted; the review did
not edit it.

## Checks (after the fixes)

- `pytest engine backend` with PostgreSQL, one full run: two failures, both caused by the M8 rewording (stale sentence
  tags, and a test that expected scale words to exist). Both were fixed and those two test files run again: passed.
  The full run was not repeated. One test is skipped by pytest itself.
- `flutter analyze` and `flutter test` (214): passed.
- End-to-end stack (`tools/e2e_stack.py`): passed.
- All export `--check` tools, `check_karma.py`, `check_guidance.py`, `check_detailed_rules.py`,
  `interchangeability.py --check`, `validate_all_charts.py`, `gen_i18n.py --check`, `gen_glossary.py --check`,
  `check_agpl.py`, `make_samples.py`, ruff: passed.
- `tools/licenses.py --check` fails here only because three server extras are not installed locally; no requirement
  changed.
- `karma_regression.py`: 915 document pairs, no problems.
- Looked at: report and patrika pages and the app result screen, phone and desktop widths, and part of the
  regenerated review pack. Not every page or screenshot was read.
- Public repository: the sample births are fictional; no secret was found in the changes.
- Not run: Docker, the Android builds, the model narrator against a real model.

## Open

- Native mr/hi and astrologer review of the guidance, the personality texts and the lines reworded here (B707).
- Owner decisions: B700, B704, B708, B710, B712, B713.
- B709: technical words such as bindus and moolatrikona remain inside longer sentences.
- B711: at 390 px the report HTML scrolls sideways because of wide tables; the same widths come from the code before
  this change.
- A line such as "Moon, Rahu stand strong" reads stiffly; left for the language review.
- The detailed patrika sample PDFs of change order 14 were not regenerated; the few reworded lines are not in them.

## Re-review of the fixes (`git diff c1bb549 HEAD`)

A second reviewer ran the reports again and read the output. Two points did not hold and are fixed, with tests.

| # | Finding | Fix |
|---|---|---|
| R1 | M1 did not hold for answer tables: a care reading was relabelled "Challenging" with no conditions under the table (in some answers no sentence of the section read as adverse, so they were nowhere in it). | The answer table carries its own note; the report, the web result screen and the review exports print it. The assistant, which shows no tables, is unchanged. |
| R2 | The note under the two career tables explained "favourable" and "needs care", words those tables do not use ("supportive", "go carefully"). The H1 fix had also put it on the app screen. | A note with the words of those tables, in three languages. |

- The career review samples now include the table notes, which the reports already printed under the report's tables.
- Held on the births tried: no short card without its full one, cards stand alone, no wrong ordinals, mr/hi sources
  localised, past periods keep their reading, no scale words (`check_karma.py`), the hard-times note is not sent.
- Run: the karma, narrator, career report, Part B, engagement and model-narrator tests; the export `--check` tools,
  `check_karma.py`, `check_guidance.py`, `check_detailed_rules.py`, `interchangeability.py --check`, ruff,
  `flutter analyze`, the report block widget test. The full suite and `karma_regression.py` were left to CI or not
  repeated; the sample PDFs were not regenerated.
