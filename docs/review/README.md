# Language review pack

The narrated text of the 9 sample reports, one file per language and sample (`<lang>_sample_<n>.md`). Read them on
GitHub or in any text editor; no app is needed. Comment with a `>` line under a sentence, or in the pull request.

These are the **fixed template** texts, which every report falls back to and which are used without an API key. A fix
belongs in `backend/narrator/phrases.yaml` (sentences), `backend/i18n/strings.yaml` (screen words) or
`docs/language/glossary.json` (astrology terms); afterwards run `python tools/export_review.py`.
