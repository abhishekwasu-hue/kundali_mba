# PROMPT 17: independent review report

Reviewers were fresh agents that did not write the code: one for the requirement, languages and screens, one for security, privacy and money, then re-reviews of each round of fixes.

## Round 1: security, privacy, money
| Finding | Fix |
|---|---|
| Refund made before completion still paid to the partner | Share of every refund reversed at accrual |
| Held messages reached the customer through data export | Filtered out |
| Rating text published unmoderated | Contact filter and publish after review |
| Cancel with refund after the rite started | Refused; dispute instead |
| AI listings took in-person bookings; availability ignored | Fixed |
| Safety screen covered chat only | Summaries and review replies too |
| Unlimited unauthenticated search events | Gazetteer check and rate limit |
| Wellbeing suppression partial; flags-off routes open | Fixed |
| Late-cancel credit uncapped, proof handling, failed refund, family and block-list gaps | Fixed; proofs encrypted |

## Round 1: requirement, languages, screens
| Finding | Fix |
|---|---|
| Astrologer-only applicant could not finish joining; service areas lost | Fixed, with a join wizard test |
| Counsellor option not shown; muhurta demand and public marketplace tab missing | Built |
| Honest advice flagged; threats and distress phrases missed | General patterns with negation tests |
| Translation errors, labels, dotted-circle spelling, shraddha one-tap link, diary note | Fixed |

## Re-reviews
| Finding | Fix |
|---|---|
| A negated clause hid a sale or threat | Only the negated words are removed; a price or offer disables it |
| Store still shown in a quiet period; quiet searches recorded; dead counsellor link; demand counted cancelled bookings | Fixed |
| Distress phrases and romanised Hindi/Marathi missed | Added |

## Open
- Phrase lists are pattern based and will miss some wordings; owner and counsellor review needed before `wellbeing_referral` goes on.
- The paid astrologer review of a second opinion is not built and is forced unavailable (B990).
- 20 of 108 padas have no baby names. The shraddha date is our own calculation, not a printed panchang.
- Video proof limited to the existing upload size (B936). A dismissed flag does not lift an earlier suspension (B991).
- Nothing was run on a real phone or payment provider.
