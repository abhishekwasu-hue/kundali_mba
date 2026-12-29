# UI quality pass: audit, fixes and review (2026-12-29)

Scope: the Flutter app (web build; Android and iOS were not built or run). Fictional data only.

## Audit
Four read-only audits by screen group (kundli pages; free, Vastu and account pages; money and consultation; partners, family, home, settings and design system). Main findings: no Back on directly opened pages; one very long kundli page; cut-off tables; silent validation errors; Pay button appearing off screen; brown containers against navy; default Flutter icon; about 30 flat entries on the home page; Vastu plan tools off screen on a phone.

## Fixed
One colour scheme; Back and addresses that follow pages; own icon and splash; tabs and folded sections on the kundli page; tables as cards on a phone; scroll to the first error; price summary scrolled into view, naming the item, period and renewal; grouped home and settings; wallet history; translated place names; phone layout of the Vastu plan.

## Independent code review
| Finding | Fix |
|---|---|
| Empty order and booking lists offered to buy during the quiet period | Buttons hidden while quiet |
| Hindi grammar in the order-list title | Reworded |
| Partner dashboard entry could stay hidden after joining or signing in | Refreshed |
| Resend timer could start on a closed form | Mounted check |
| A refund hold read as money taken back | "Sent for refund" |

No money-calculation or owner-scoping defect was found.

## Screenshot check
Eight smaller layout and number-format defects were found and fixed; the last fixes were checked by tests and the end-to-end flows, not by new screenshots.

## Open
- Legal pages still show placeholders for company details (owner input).
- With the app in English, a Marathi report keeps Marathi tab labels (they follow the report's language).
- Not looked at: consultation session in progress, partner, store and live pages with data, upload reading, a screen reader, Android and iOS devices.
- Invoices cannot be downloaded as a file; some desktop pages stay a single narrow column.
