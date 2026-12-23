Reply to Change Order 3 report (work non-stop; log questions with a provisional default and continue)

1. Pull request: yes — open a pull request from `claude/eager-faraday-br5wkl` to `main` now, with a description of Phase 1 + Change Orders 1–3 (what was built, test counts, open questions). Do NOT merge. The owner merges after GitHub CI runs green (CI is blocked by account billing; the owner will fix it).
2. Close the two validator gaps instead of leaving them open:
   - B24: validate dates written without a year (e.g. "3 June", "३ जून", "३ जून को") by resolving them against the report date and the transit timeline; reject a date that matches no event within the report window.
   - B25: in Marathi and Hindi, validate sign names wherever they appear (with or without the word for "sign"), using the glossary's sign list and inflected forms (e.g. मीनेत, मेषेत, कर्केत; मीन में, मेष में).
   Add tests for both, rerun the all-charts check, and update OPEN_QUESTIONS.
3. Review pack: make sure docs/review/ holds the latest Marathi, Hindi and English text of all 9 samples (including the new transits section) as Markdown, so the owner can send it for language review.
4. Report the PR link and the test counts.
