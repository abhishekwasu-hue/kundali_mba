# Money core (never behind a flag)

Milestone M3, extended by M4 and M5.

## API

- `POST /webhooks/razorpay|play|apple` - signature verified; stored raw; `UNIQUE(provider, event_id)`; idempotent.
- `POST /quotes {product, ...}` -> server-computed price, coupon, tax (rate, inclusive flag), total, refund terms,
  `expires_at`. Every order, recharge, subscription and appointment references a quote.
- `POST /payments/play/verify`, `/payments/apple/verify` - purchase token or signed transaction, verified server-side,
  unique per transaction. Our order id is sent as `obfuscatedAccountId` / `appAccountToken`. Play purchases are
  acknowledged or consumed after the grant; user-choice external transactions are reported to Google. (Store details to
  be confirmed against current platform documentation before M3.)
- `GET /me/invoices`, `/me/invoices/{id}`.
- Admin (role finance, `Idempotency-Key`, reason, audit entry): `POST /admin/refunds` (cap: paid minus earlier
  refunds), `/admin/payouts/{id}/release|reverse`, `/admin/adjustments`; `GET /admin/reconciliation`.

## Rules

- 18+ confirmation is checked on the server on every purchase and session route.
- Balance and holds are computed under a row lock on the wallet.
- Append-only: `wallet_ledger`, `invoices`, `credit_notes`, raw `webhook_events`. `payments`, `refunds`, `payouts`,
  `earnings` change status only along allowed transitions, each recorded in `payment_events`.
- Daily reconciliation writes `reconciliation_runs` and `reconciliation_alerts`.

## Credit lots

Each credit creates a lot (`path`, payment, remaining, promo flag). Spend order: promo first, then oldest lot.

| lot funded by | 1-to-1 real-time session | digital goods |
|---|---|---|
| gateway on web | yes | yes, on web only |
| gateway on iOS | yes | no |
| play | yes | yes, Android and web |
| promo or referral | yes | no |
| `session_credit` (PROMPT 17) | yes, human only | no |

An AI-answered chat counts as digital goods (`ai_session`). `session_credit` policy: `docs/STORE_BILLING.md`.

Refunds to source go to the lot's payment and cannot exceed what remains in it. A refund or chargeback made by the
provider while that credit is held or spent is owed: whatever later returns to the lot goes to `suspense` (ledger kind
`clawback`), and no appointment fee is taken out of it.

## As built (M3)

- Payment paths also include `wallet` (digital goods paid with credit; no second tax invoice, it was issued at
  recharge). Funding paths: `gateway_web`, `gateway_app` (real-time only), `play`, `promo`.
- `POST /me/wallet/recharges {quote_id}` (Idempotency-Key), `GET /me/wallet` (with `usable`: the credit that may pay for each product on each platform; a recharge quote says
  `credit_buys`),
  `PUT /admin/billing/routes|user-choice|prices` (role admin, audit-logged).
- A store purchase is sold at the store's price, so a quote with a coupon is refused on Play and StoreKit.
- Play (`money/play.py`) answers `paymentsUnavailable` until every `PLAY_*` setting is there; Apple always does
  (no adapter yet).
- Play: one-time products are verified with `purchases.productsv2`, subscriptions with `subscriptionsv2`, and the
  listed price (`orders` `lineItems[].listingPrice`, with `orderDetails.taxInclusive`) is read and booked: not `total`,
  from which Google takes its own discounts and Play Points. A value that cannot be read is retried (503), never
  refunded; a transient refund failure is 503 and reconciliation retries it. The product id and base plan are saved on the payment when the order is made
  (migration 0012); another product or base plan, any offer, a recurring price above the order's, or another amount
  buys nothing (alerts `productMismatch`, `priceMismatch`, `amountMismatch`).
- The server consumes or acknowledges only after a grant. A purchase that cannot be delivered is marked
  (`payments.withheld`, or `ungranted`), never consumed or acknowledged, and refunded with revoke (`refundInStore`
  stays as the alert to check it). Notifications (`/webhooks/play`, an authenticated Pub/Sub push) grant and
  acknowledge purchases the app never reported, book renewals and record refunds; the daily reconciliation also reads
  `voidedpurchases`. A subscription's state comes from the fetched purchase, not the notification's type.
- User choice billing is not built into the app: `play_user_choice` must stay off.
- Other refunds of store purchases are made in the store and recorded from its notification.

## Astrologer payouts by bank transfer

As the puja partners' manual payouts below, with an export step; see `E_consultations.md`. Reconciliation reports a
bank payout still `processing` a day after its export (`payoutStuck`).

## Puja partners and shipping

- Partners (temple or pandit) are staff records; bank details are encrypted, changed and read by finance only, audited.
  A puja item is assigned a partner; an order keeps the one assigned when it is marked done.
- Earning, once, when the puja is done: price before tax minus our commission (the partner's own rate, else
  `PUJA_COMMISSION_BPS`; neither = nothing is recorded or paid, and the next payout run tries again).
  Ledger `revenue -> partner_payable`, payable after `dispute_window_days`.
- A refund reverses the same share of the earning (`partner_reversal`), also when paid out already (netted later);
  a refund that did not happen puts it back.
- Payouts are manual bank transfers: run (pending, TDS/TCS and minimum from the astrologer payout settings) ->
  release with the bank's reference (`partner_payable -> bank + tax_withheld`) -> reverse if the transfer returns.
  Earnings with a refund under way are left out; a pending payout that a refund touched cannot be released
  (`payoutChanged`: cancel and run again). A reference pays one payout only, astrologer or partner (spaces, punctuation and case ignored; across the two tables by an
  advisory lock and a look-up, `store/payouts.claim_reference`).
  Release and reverse need a reason, a paid one also the return's reference; the audit keeps the earlier status.
- Finance sees partners (not their contact details) and keeps bank details. A puja marked done without a partner
  can be given one once, with a reason (audited); it is then earned.
- Shipping (`store/shipping.py`): `manual` (default) or `fake` (never in production); no courier is built in.
  `/webhooks/shipping` needs a valid signature, is idempotent by event id and only moves a parcel forward.
- The fee (`SHIPPING_FEE_PAISE`, default 0, none from `SHIPPING_FREE_ABOVE_PAISE`) is part of the order total, so it
  is taxed at the goods rate and returned with a full refund.

## Refunds, subscriptions and stray money

- Money that cannot buy its order (second or wrong-amount charge) is its own paid payment (`ungranted`, held in
  `suspense`), refundable by staff. Charges for a cancelled order, a deleted account, a replaced or second
  subscription or after a subscription refund are refunded automatically (Play: see above; a store subscription charge
  for a replaced or second subscription is given, not refunded).
- `refund.failed` puts a done refund back (`refund_reversal`, alert `creditNoteToReverse`). Reconciliation looks up
  pending refunds; `POST /admin/refunds/{id}/retry` asks again.
- `subscriptions.mandate_live` says whether the gateway can still charge, apart from `status`; cancellations that
  fail are retried. One pending or live subscription per person; `cancel?subscription_id=`.
- A full refund ends access only when the charge paid for the current period, and always cancels the mandate.
- Staff cannot refund or adjust themselves; debits take promo credit only. In production nothing is sold while
  tax applies and seller name, address, GSTIN or SAC is empty.
- An automatic refund the provider refuses stays pending (`autoRefundFailed`, retried with backoff, admin retry,
  reported by reconciliation) and blocks account deletion. The worker sends what is owed; webhooks only record it.
- A renewal is accepted at the plan's full price or at the last charged amount and invoiced as charged. Any other
  subscription amount is refunded and the mandate cancelled.
- A coupon's per-person limit is checked again when the money arrives; a payment over it is refunded.

## Chargebacks, missed webhooks, payouts

- Gateway disputes (`payment.dispute.*`): `created` and the like set the money aside (a pending refund row,
  `dispute:<id>`), `lost` books it as a refund, `won` or `closed` puts everything back; each once per dispute id.
- A capture whose webhook never came is taken from the gateway's own answer (`orders/<id>/payments`), by the daily
  reconciliation or by `POST /admin/payments/{id}/check` (finance).
- A payout is `paid` only when its transfer is `processed`; `failed` owes the earnings again (also after `paid`),
  anything else stays `processing` and is looked up. Webhooks `transfer.processed|failed`.
- A new real-time session or appointment is refused (`paymentPathBlocked`) when the billing router blocks the
  platform. The tax export takes India dates.

## Coupons

Made by an admin (`coupons` table), usable only while flag `coupons` is on. Percent or amount off, on reports and
subscriptions only (a subscription also needs a gateway offer), between `starts_at` and `ends_at`, with a total and a
per-person limit. The server computes the discount from its own price; a payment is at least one rupee. A quote on a
store path (Play, StoreKit) is refused (`couponNotHere`). Limits count paid uses and open orders, under a lock on the
coupon's row, and are checked again when the money arrives (over the limit: refunded). A refund gives back only what
was paid and does not give the use back. The discount of a coupon cannot be edited; limits, window and on/off can.
