Reply to Change Order 4 report (work non-stop; log questions with a provisional default in docs/OPEN_QUESTIONS.md and continue)

1. Classical citations (B23): a citation that has not been checked against the text must not appear as a fact. In every `basis` field, remove chapter and verse numbers that were not verified. Keep only the text name and the principle in plain words, and add `verified: false`. Add a lint rule that fails on any chapter or verse number in an entry with `verified: false`. Nothing in a user-facing report may show a chapter or verse number.

2. Language review pack: the three languages have exactly the same entry and sentence counts, which suggests Marathi and Hindi were translated from English. Do a naturalness pass on the Marathi and Hindi libraries: rewrite sentences that follow English word order, use English idioms, or use rare Sanskrit words where an everyday word exists. Then export `docs/review/library_mr.md` and `docs/review/library_hi.md`: every entry grouped by finding type, with its ID, strength band and sentences, so a reader can review and mark them line by line. Add `docs/review/HOW_TO_REVIEW.md` (one page, in Marathi and Hindi) explaining how to mark a correction.

3. Repository: this repository is dedicated to the kundli app only. Remove every file and folder not used by the kundli app (old option-chain or other unrelated code, configs, workflows, data), in one separate commit. Before deleting, list the paths in the PR description, and check that the build, all tests and the all-charts check still pass afterwards. Update the README to describe only the kundli app. Do not propose another repository. The repository has been renamed to `abhishekwasu-hue/kundali_mba`: update every reference to the old name (README, docs/RELEASE.md clone command, deploy scripts, CI config, app metadata) and check the git remote URL.

4. Do not merge PR #2. The owner merges after GitHub CI runs green.

5. Update docs/PROGRESS.md and report what changed.
