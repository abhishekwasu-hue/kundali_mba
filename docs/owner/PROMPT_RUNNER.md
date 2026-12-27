# PROMPT RUNNER — find and run every pending change order

Pull main first. Then do the following in order.

1. **Check status.** For each of these prompts, decide whether it is DONE, IN PROGRESS or PENDING:
   - `docs/owner/PROMPT_13_CAREER_TRADE_ENGINE.md`
   - `docs/owner/PROMPT_14_DETAILED_PATRIKA.md`
   - `docs/owner/PROMPT_15_KARMA_GUIDANCE.md`
   - `docs/owner/PROMPT_16_SUBSCRIPTION_UPDATES.md`
   - `docs/owner/PROMPT_17_PARTNERS_FAMILY_TRUST.md`
   - `docs/owner/PROMPT_18_COMPLETE_PATRIKA_100.md`

   Use the evidence in this order:
   - merged PRs (`gh pr list --state all`);
   - branches;
   - `PROGRESS.md`;
   - the code itself, checked against each prompt's "Output of this change" section.

   A prompt is DONE only if its PR is merged and every item in its output section exists. Partial work counts as IN PROGRESS. List the missing items.
2. **Report first.** Before any work, post one short status table: prompt, status, PR number, missing items.
3. **Run what is left, in order 13 → 18.** For each IN PROGRESS or PENDING prompt:
   - read the prompt file in full from main;
   - follow it exactly;
   - its working rules apply: multiple agents, non-stop work, open questions logged with provisional defaults, minimum tokens, one PR per prompt;
   - use multiple agents as the work needs: split each prompt into independent parts (engine, backend, app, content and language files, tests, review pack) and run them in parallel, each with a clear brief; one lead agent integrates and checks that the parts fit;
   - when the PR's work is complete, run an independent review before merging. Use fresh reviewer agents that did not write the code, given only the prompt file and the PR diff. They check every item of the prompt's output section, the tests, the general-rule wording (no single-chart rules), all three languages, phone and desktop screenshots, and security and privacy;
   - fix every finding, re-run the review on the fixes, and save the review report in `docs/review/PROMPT_<n>_REVIEW.md` (findings, fixes, what remains open);
   - merge it yourself only after CI is green and the independent review passes;
   - only then start the next prompt.

   Never redo a DONE prompt.
4. **Final report.** After each prompt, add one line to `PROGRESS.md`. When everything is finished, give a final report containing:
   - the status table again;
   - the owner tasks from every PR, collected in one list;
   - the open questions added;
   - the link to each review report.
