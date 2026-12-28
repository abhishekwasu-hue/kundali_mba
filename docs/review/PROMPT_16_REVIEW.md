# PROMPT 16: independent review report (PR #34)

Reviewers were fresh agents that did not write the code: one for the requirement, languages and screens, one for security, privacy and money, then re-reviews of each round of fixes.

## Round 1: security, privacy, money
| Finding | Fix |
|---|---|
| Full question answers (health, marriage) went over WhatsApp | WhatsApp says only "answer ready" with the app link |
| No pre-debit notice after a skipped renewal | Next debit date stored on resume; cancel stays visible |
| Account holder could give a family member's consent | Invite goes only to the member's contact with a code; withdrawal expires it |
| Ordinary chat text used up paid questions; some stop words ignored | Explicit confirmation before counting; stop words; reply throttling |
| Birthday PDF by email carried private blocks | Private blocks dropped |
| Data deletion needed no recent sign-in | Recent sign-in required |
| Flags off did not stop every path | Gated |
| SNS certificate host check too loose | Exact regional host |
| Provider ids and phone hashes kept after deletion | Hashed and purged |
| Birth edit or re-registration reset cap or free month | Both kept |

## Round 1: requirement, languages, screens
| Finding | Fix |
|---|---|
| WhatsApp lacked disclaimer, action, date span and uncertain-time note | Added to every template and language |
| Classical citations on our own advice | Our advice is labelled "our suggestion" |
| Specificity passed only through appended filler | Sentences rebuilt from chart facts |
| Family plan messages did not name the person | Name shown |
| Seven-day merge broke across months; day-of notice lost for the 31st | Fixed |
| Invite wording misleading; fear-like lines; disclaimer | Reworded |

## Re-reviews
| Finding | Fix |
|---|---|
| Health, child and birth lines could still reach WhatsApp | WhatsApp and short text now use only a closed set of 16 `short.*` lines; no library sentence |
| "yes please" / "जी हाँ" counted as a question | A short message never replaces a waiting question; affirmatives confirm |
| "please stop" ignored; no renewal reminder after skipped yearly renewal | Fixed |
| Any longer reply replaced the waiting question, so "yes" spent quota on it | A waiting question is never replaced; the confirmation quotes it; "no" first to ask another |

## Checks
- Specificity (limit 15%, unchanged): mr 7.7, hi 7.5, en 13.8. The pass rests on 12 fixed house-theme phrases that the masking leaves in; masking them too gives about mr 60, hi 53, en 75 (B814).
- 540 natal and 273 transit statements in sample messages matched the engine.

## Open
- Messages read formulaic, Hindi stiff in places, WhatsApp is plain and generic: needs a native-speaker and astrologer reading.
- About 40% of library sentences are marked private and so left out of email and PDF too (owner decision).
- Parents, siblings and home friction are not treated as private.
- Push is not wired until FCM keys exist (B813). WhatsApp templates need Meta approval in their new form.
- A holder could still pass family consent with a second address of their own.
- No live call to Razorpay, SES, Meta, FCM or the stores.
