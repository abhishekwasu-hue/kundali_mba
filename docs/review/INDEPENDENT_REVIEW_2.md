# Independent review 2 (25-12-2026)

Code reviewed: `main` at `97dd69e`, the whole project (Phase 1, Phase 2, Vastu, store, payouts, later fixes).
Five reviewers that did not write the code, each with a fresh context: (a) astrology, (b) report and PDF, (c) UI/UX,
(d) code and security, (e) money. Two further reviewers then repeated the reproductions on the fixed code.
Full reports, evidence and outputs for the dummy people: `docs/review/independent2/<area>/`.

The answer key was given to reviewer (a) only after its own values were committed, so this comparison is blind.

## Summary

| Area | What was checked | Critical | Major | Minor | Fix re-check |
|---|---|---|---|---|---|
| Astrology (a) | 4 people, 404 random charts, vargas and Ashtakavarga against PyJHora, panchang at 6 places, 461 transit events | 0 | 4 | 1 | all verified |
| Report and PDF (b) | kundli, matching and Vastu PDFs in mr/hi/en, all sections, unknown birth time | 0 | 2 | 15 | verified as claimed |
| UI/UX (c) | 76 route and user combinations at 360/390/1280, 130% text, 117 public URLs, 18 admin pages, astrologer flow | 0 | 2 | 14 | verified as claimed |
| Code and security (d) | cross-account probes, 4018 fuzzed requests, git history secrets, dependencies, deploy files | 0 | 4 | 5 | verified |
| Money (e) | ledger, webhooks, sessions, refunds, payouts, invoices, routing, flags, 12 attack tests | 0 | 0 | 5 | verified |
| **Total** | | **0** | **12** | **40** | |

One major (the Sade Sati dates) was found by both (a) and (b): 11 different major defects. All 11 are fixed.

## Answer key comparison

All four people match on lagna and Moon (sign, degree, nakshatra, pada), Sun, and dasha/antardasha on 24-12-2026.
Table and the reviewer's own values: `independent2/astrology/REPORT.md` and `MY_VALUES.md`.

## Major defects (all fixed)

| ID | What was wrong |
|---|---|
| AST2-1 | Marriage and griha pravesh dates were offered in Pausha and Chaitra |
| AST2-2 | Without a birth time, divisional charts were still shown, worked from 12:00 |
| AST2-3 | Without a birth time, Shadbala verdicts from 12:00 were shown unmarked |
| AST2-4 / REPORT2-1 | Sade Sati was told as June-October 2027; it returns in 2028 and runs to 2034 |
| REPORT2-2 | One report called the same period favourable in one place and "prepare" in another |
| UI2-1 | Dialog titles were unreadable in the dark theme |
| UI2-2 | A new Panchang place did not change the times on screen |
| SECURITY2-1 | nginx refused floor-plan uploads above 64 KB |
| SECURITY2-2 | In AI mode, names and birth details typed in free text reached the model |
| SECURITY2-3 | The privacy notice did not describe what the AI service receives |
| SECURITY2-4 | Payer email and phone in payment events were never removed |

Minor defects: the status of each is in its area report. Two found in the re-check were fixed afterwards: the
divisional-chart screen opened on an error without a birth time, and a period in its break was called only "ahead".

## Still open (all minor)

- Report: repeated unknown-time note (deliberate), connecting phrases and "practical step" wording (language review),
  blank space in the PDF, labels in the Vastu plan drawing, Family section and marriage answer use different rules
  (astrologer decision).
- UI: some long labels still cut at 130%, chart picture in the astrologer skills test, pushed screens not in the URL,
  admin setting names not translated, one admin row button breaks at 1280, a corner door highlight on the 64-square view.
- AI mode only (off by default): the name filter is best effort (another person's name, a case ending, a joined name can
  pass) and can cut a few harmless words or large numbers.
- A `name` inside a gateway `notes` object is still stored (the app sends none).
- After a closed checkout the Vastu buy button can stay hidden for up to 15 minutes.

## Owner, astrologer or lawyer decisions

`docs/OPEN_QUESTIONS.md` B159-B164: event and reply retention, consent for the AI report, lunar months for marriage
and griha pravesh, how a long Saturn period affects "favourable", consultation commission.

## Not tested

Real Android or iOS device and screen readers, real payment gateway, Play, SMS, e-mail and sign-in providers, voice and
video calls, the Claude API, any server or container deployment (Caddy was stubbed). No scholar or native-speaker review.
