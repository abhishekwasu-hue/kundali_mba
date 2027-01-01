# Twelve-month simulation of the subscription messages (S8.2)

50 fictional profiles, 2027-01-01 to 2027-12-31, cap 4 a month.

## Messages per profile per month

average 1.92, minimum 1, maximum 4; months over the cap: 0.

| messages in a month | profile-months |
|---|---|
| 1 | 149 |
| 2 | 354 |
| 3 | 94 |
| 4 | 3 |

## Pratyantar changes filtered out (S1.3)

221 Pratyantar changes fell in the year (profiles with a birth time); 167 passed the significance threshold, so 24.4% were filtered out.

## Validators (S8.4)

Messages checked in three languages: 3453; problems: 0.

## Specificity (interchangeability of interpretive sentences)

The validator of change orders 12 and 15 (tools/interchangeability.py): the share of a profile's sentences that more than 20% of the profiles also get, after names, dates, planets and houses are removed. The limit is 15% (config/depth.yaml). The last column counts each part of a sentence joined with ";" on its own: it shows the fixed wording that joining hides, and is not limited (B383).

| language | raw % | stripped % | clause by clause % |
|---|---|---|---|
| mr | 5.18 | 5.18 | 13.89 |
| hi | 5.07 | 5.07 | 13.64 |
| en | 5.17 | 13.55 | 13.4 |
