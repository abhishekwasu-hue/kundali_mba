# Karma-centred guidance: regression counts

Written by `python tools/karma_regression.py`. All people are fictional (`tests/regression_set.py`).
Births: 305 (PROMPT 08 dummies and random births), in mr, hi and en, without a track record.
Totals over all births. A short item is an interpretive line, bullet or paragraph under 6 words
or of technical terms only (the glossary is not counted); table cells are labels and are counted apart.

| Count | mr before | mr after | hi before | hi after | en before | en after |
|---|---|---|---|---|---|---|
| report items | 55701 | 65683 | 55666 | 65648 | 55614 | 65596 |
| report short items | 1052 | 0 | 0 | 0 | 33 | 0 |
| report short table cells | 197237 | 196816 | 196512 | 196091 | 198451 | 198030 |
| report factor cards, full | 0 | 11900 | 0 | 11894 | 0 | 11894 |
| report factor cards, short repeat | 0 | 6298 | 0 | 6322 | 0 | 6196 |
| report tempered verdicts | 0 | 1813 | 0 | 1813 | 0 | 1813 |
| patrika items | 144548 | 123125 | 144548 | 123125 | 144548 | 123125 |
| patrika short items | 605 | 0 | 0 | 0 | 0 | 0 |
| patrika short table cells | 807078 | 807078 | 805387 | 805387 | 806880 | 806880 |
| patrika factor cards, full | 0 | 20853 | 0 | 20853 | 0 | 20853 |
| patrika factor cards, short repeat | 0 | 38729 | 0 | 38729 | 0 | 38729 |
| patrika tempered verdicts | 0 | 84 | 0 | 84 | 0 | 84 |

Births with a missing guidance entry, a card breaking the text rules, a card twice in full or short
with no full one: 0.

## Short items per section

| Document | Section | mr before | mr after | hi before | hi after | en before | en after |
|---|---|---|---|---|
| report | summary | 18 | 0 | 0 | 0 | 0 | 0 |
| report | birth_time | 78 | 0 | 0 | 0 | 0 | 0 |
| report | vargas | 6 | 0 | 0 | 0 | 0 | 0 |
| report | doshas | 32 | 0 | 0 | 0 | 33 | 0 |
| report | remedies | 918 | 0 | 0 | 0 | 0 | 0 |
| patrika | basic | 305 | 0 | 0 | 0 | 0 | 0 |
| patrika | charts | 78 | 0 | 0 | 0 | 0 | 0 |
| patrika | yogas | 222 | 0 | 0 | 0 | 0 | 0 |

Sections not listed have none.
