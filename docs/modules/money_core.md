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

Refunds to source go to the lot's payment and cannot exceed what remains in it.
