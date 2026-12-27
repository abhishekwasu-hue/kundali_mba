# PROMPT RUNNER — find and run every pending change order

Pull main first. Then do the following in order.

1. **Check status.** For each of these prompts, decide whether it is DONE, IN PROGRESS or PENDING:
   - `docs/owner/PROMPT_13_CAREER_TRADE_ENGINE.md`
   - `docs/owner/PROMPT_14_DETAILED_PATRIKA.md`
   - `docs/owner/PROMPT_15_KARMA_GUIDANCE.md`
   - `docs/owner/PROMPT_16_SUBSCRIPTION_UPDATES.md`
   - `docs/owner/PROMPT_17_PARTNERS_FAMILY_TRUST.md`

   Use the evidence in this order:
   - merged PRs (`gh pr list --state all`);
   - branches;
   - `PROGRESS.md`;
   - the code itself, checked against each prompt's "Output of this change" section.

   A prompt is DONE only if its PR is merged and every item in its output section exists. Partial work counts as IN PROGRESS. List the missing items.
2. **Report first.** Before any work, post one short status table: prompt, status, PR number, missing items.
3. **Run what is left, in order 13 → 17.** For each IN PROGRESS or PENDING prompt:
   - read the prompt file in full from main;
   - follow it exactly;
   - its working rules apply: multiple agents, non-stop work, open questions logged with provisional defaults, minimum tokens, one PR per prompt;
   - merge it yourself after CI is green and review passes;
   - only then start the next prompt.

   Never redo a DONE prompt.
4. **Final report.** After each prompt, add one line to `PROGRESS.md`. When everything is finished, give a final report containing:
   - the status table again;
   - the owner tasks from every PR, collected in one list;
   - the open questions added.
