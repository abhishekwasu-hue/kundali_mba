# Language review pack

The narrated text of the 9 sample reports, one file per language and sample (`<lang>_sample_<n>.md`). Read them on
GitHub or in any text editor; no app is needed. Comment with a `>` line under a sentence, or in the pull request.

Each sample is here as Markdown (to comment on) and as the PDF a user would get.

The text comes from the **rules narrator**, the product's main path: no AI and no API key. A fix belongs in
`content/interpretations/<lang>/` (the sentences about findings; run `python tools/lint_content.py`),
`backend/narrator/phrases.yaml` and `transit_phrases.yaml` (openings, plan and transit sentences),
`backend/i18n/strings.yaml` (screen words) or `docs/language/glossary.json` (astrology terms); afterwards run
`python tools/export_review.py` and `python tools/make_samples.py`.

The calculation and interpretation rules for an astrologer: `astrology_rules.md`, written by
`python tools/export_rules_review.py`; run it again after any change to the engine or findings rules.

The whole Marathi and Hindi libraries, sentence by sentence: `library_mr.md`, `library_hi.md`. How to mark a
correction (in Marathi and Hindi): `HOW_TO_REVIEW.md`.
