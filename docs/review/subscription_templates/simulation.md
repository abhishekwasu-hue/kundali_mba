# Twelve-month simulation of the subscription messages (S8.2)

50 fictional profiles, 2027-01-01 to 2027-12-31, cap 4 a month.

## Messages per profile per month

average 1.94, minimum 1, maximum 4; months over the cap: 0.

| messages in a month | profile-months |
|---|---|
| 1 | 147 |
| 2 | 348 |
| 3 | 102 |
| 4 | 3 |

## Pratyantar changes filtered out (S1.3)

221 Pratyantar changes fell in the year (profiles with a birth time); 190 passed the significance threshold, so 14.0% were filtered out.

## Validators (S8.4)

Messages checked in three languages: 3483; problems: 0.

## Specificity (interchangeability of interpretive sentences)

The validator of change orders 12 and 15 (tools/interchangeability.py): the share of a profile's sentences that more than 20% of the profiles also get, after names, dates, planets and houses are removed. The limit is 15% (config/depth.yaml). The last column counts each part of a sentence joined with ";" on its own: it shows the fixed wording that joining hides, and is not limited (B383).

| language | raw % | stripped % | clause by clause % |
|---|---|---|---|
| mr | 45.22 | 77.4 | 80.87 |
| hi | 44.48 | 75.3 | 79.34 |
| en | 45.13 | 79.45 | 80.12 |
