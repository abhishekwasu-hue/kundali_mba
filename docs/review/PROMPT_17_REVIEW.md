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

## Integration review (merge with change order 16): findings and fixes
| Finding | Fix |
|---|---|
| Transit alerts still went by email, push and WhatsApp in a quiet period | Not sent, when raised or when held; the inbox row is kept |
| Reminder limit counted all profiles against a per-profile limit | Counted per profile |
| Shraddha reminders ignored the pause | Paused too; still outside the monthly limit |
| Held reminders ignored a later pause or withdrawn storage consent | Checked again at send time |
| Capped diary rows could starve others | All due rows are read in batches |
| Free-month question was lost in a quiet period | Asked after the period, with "has ended" wording if the month is over |
| STOP with words of distress got no care message | Stop is applied and the care message sent |
| Planner did not count reminders | First counted; the re-review showed this could push out paid updates, so the planner ignores reminders again and only reminders are capped (B1001) |
| Month-ended notice had no WhatsApp template | `notice_sampleEnded` added (needs native review and Meta approval) |

## Open
- Phrase lists are pattern based and will miss some wordings; owner and counsellor review needed before `wellbeing_referral` goes on.
- The paid astrologer review of a second opinion is not built and is forced unavailable (B990).
- 20 of 108 padas have no baby names. The shraddha date is our own calculation, not a printed panchang.
- Video proof limited to the existing upload size (B936). A dismissed flag does not lift an earlier suspension (B991).
- Nothing was run on a real phone or payment provider.
