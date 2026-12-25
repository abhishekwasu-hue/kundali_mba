# Independent review 2: money (reviewer e)

Code: `main` at 97dd69e. PostgreSQL 16, fake gateway and fake store only. No code was changed.

## What was checked

- Existing money suites on PostgreSQL (money, money review, Play, Vastu purchase, coupons, store, partner payouts,
  bank payouts, consultations, appointments, calls): 474 passed, 0 failed (`suite.log`).
- 12 attack tests written for this review, all ran (`attacks_money.py.txt`, `attacks_utr.py.txt`, output in
  `attacks.log`). To rerun, copy them to `backend/tests/test_zz_*.py`.
- Code read: money core, ledger, events, billing and BillingRouter, invoices, reconciliation, money routes, Vastu
  purchase and report, session billing, appointments, earnings and payouts, store orders and partner payouts.

Results that held:

| attack or check | result |
|---|---|
| 12 purchase routes with no flag set | all 404 `featureOff` |
| quote for 5 reports and 2 plans, flags on, no price set | all 409 `priceUnavailable` |
| same capture replayed under new event ids | one credit, one invoice |
| one gateway payment id used for another account's order; underpaid capture; bad signature | nothing credited, alerts raised, 400 |
| another account reading an invoice | 404 |
| 6 parallel wallet purchases of 19900 paise from 50000 | exactly 2 succeed |
| 6 parallel refunds of 8000 paise, 10200 left | exactly 1 succeeds |
| 4 parallel buyers, coupon with 1 total use | exactly 1 succeeds |
| download of the Vastu PDF after a full refund (by key and by order) | 409 |
| staff refund while a dispute holds the money, then dispute lost | refused; order refunded, one credit note |
| property deleted while the paid report is waiting | refunded |

## Defects

No critical or major defect found. MONEY2-1 to 4 were reproduced; MONEY2-5 is by reading the config.

| ID | severity | where | steps | expected / actual |
|---|---|---|---|---|
| MONEY2-1 | minor | `backend/app/vastu/report.py:386` (`compose`), check only at `backend/app/vastu/orders.py:47-49` | Order the Vastu report; capture; before the worker runs, save the floor with no outline and no rooms; run the worker. | Selling is refused with no outline (`vastuPlanNeeded`), so an empty plan should not be delivered as the paid report. Actual: order `ready`, payment kept, no refund or alert. **Fixed in 5f9523f: such an order is cancelled and refunded.** |
| MONEY2-2 | minor | `backend/app/money/reports.py:73-81`, `vastu/report.py:391` | Order; capture; delete the floor; run the worker 5 times. | Money back, or the buyer able to fix it. Actual: order `failed`, payment `paid`, no refund; only alert `reportFailed`, staff must act. **Fixed in 5f9523f: cancelled and refunded on the worker's first try.** |
| MONEY2-3 | minor | `backend/app/vastu/orders.py:38-72`; `app/lib/screens/vastu/report.dart:138,210,230-260` | Order the report; before the capture arrives the offer still says on sale with no orders; order again; capture both. A third order is accepted while two are queued. | One open purchase per property. Actual: two paid payments for the same report. In the app, `_paid` is held in the widget only, so leaving the tab before the webhook arrives shows the buy button again (by reading the code; not run in the app). **Fixed in 5f9523f: one open purchase per property (server), no buy button while an order waits or is queued (app).** |
| MONEY2-4 | minor | `backend/app/consult/models.py:277`, `backend/app/store/models.py:116` | Mark an astrologer bank payout paid with UTR555001, then release a puja partner payout with the same UTR. | "A reference pays one payout only" (money_core.md). Actual: both `paid`; uniqueness is per table. A mistyped UTR can mark a payee paid with no transfer. **Fixed in 5f9523f: a reference is looked up across both payout tables under an advisory lock.** |
| MONEY2-5 | minor | `config/consult.yaml:20` | By reading: `commission_bps: 3000` is shipped and applies to every session if consultations are switched on without setting it. | Commission is an owner decision still open (OPEN_QUESTIONS B86, line 139); no invented value, as for puja commission (none until set). Actual: 30% by default. **Not changed (owner decision); asked in OPEN_QUESTIONS B159, 5f9523f.** |

## Notes (not defects)

- After a Vastu report is bought, the app offers only its download: there is no button to buy a new one after the
  plan changes. The server allows it. `docs/modules/vastu.md:107` does not say which is intended.
- `?demo=1` still makes a free Vastu PDF outside production, as documented; `APP_ENV=production` closes it.
- Per-platform routing rests on the platform the client claims; `trust_web_platform` is off, so a claimed "web"
  never widens what a gateway recharge may buy.

## Not tested, and why

- Real Razorpay, Play and Apple: no keys or gateways allowed. There is no Apple adapter at all.
- Android and iOS builds and the native payment sheets; the money screens were not driven in a browser.
- Production mode end to end (tax and seller refusal is covered by the existing suite only).
- Route (gateway) astrologer payouts against the real gateway (`razorpay_payouts_live` stays off).

## Re-review

Verification of 2026-12-25 on `claude/review2-fixes` at 820c394, by a reviewer who wrote none of the fixes.
PostgreSQL 16, fake gateway and store. Nothing was fixed. Backend and engine suite: all passed (1 skipped);
`app/test/vastu_buy_test.dart` passed. No new critical or major defect.

| ID | Verdict | What was re-run |
|---|---|---|
| MONEY2-1 | verified | `attacks_money` I: plan emptied after payment, order cancelled, one refund; wallet payment comes back to the balance; redrawing and buying again works |
| MONEY2-2 | verified | `attacks_money` F: floor deleted, cancelled and refunded on the first worker pass |
| MONEY2-3 | verified | `attacks_money` E: one paid order only, third buy 409. Its full refund of the first payment now fails because that order is replaced and already refunded (expected) |
| MONEY2-4 | verified | `attacks_utr` 409 `duplicateReference`; also partner first then astrologer, and both at once on PostgreSQL with differently spelled references: one paid |
| MONEY2-5 | unchanged (owner decision) | the question is now OPEN_QUESTIONS B164, not B159 as the status above says |

Retries under the one-open-purchase rule, all allowed (201): after `payment.failed`, after the quote expired, after
a full refund of a queued order, after a staff refund of a `failed` order, after the automatic refund. A late capture
of a replaced order is refunded. While an order is `failed` with the money still held, buying is refused (409
`reportOrdered`) until staff refund it.

Minor, by reading `app/lib/screens/vastu/report.dart`: after a closed checkout, leaving the tab and returning hides
the buy button until the quote expires (15 minutes), although the server would accept a new order. The text shown
says to try again in a little while.

Not tested: real gateways, Play, the app's payment sheet.
