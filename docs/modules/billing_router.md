# BillingRouter

One function decides how a purchase is paid: `route(platform, product_type, settings) -> PaymentPath`.

- `platform`: web, android, ios. `product_type`: report, subscription, wallet_recharge, realtime_session,
  async_consultation, live_session, physical_good, physical_service.
- `PaymentPath`: `gateway` (Razorpay adapter), `play` (with `user_choice: bool`), `storekit`, `blocked`.
- The table lives in `config/billing.yaml`, editable by admin; every change is audit-logged.

| product | web | android | ios |
|---|---|---|---|
| report, subscription | gateway | play + user choice | storekit |
| live_session | gateway | play + user choice | storekit |
| async_consultation | gateway | play + user choice | storekit |
| realtime_session (1-to-1 chat, call, video) | gateway | wallet_recharge row | gateway |
| wallet_recharge | gateway | play + user choice (owner's legal review, default digital) | gateway |
| physical_good, physical_service | gateway | gateway (never Play) | gateway |

Sources: Apple guideline 3.1.3(d) (one-to-one real-time services), 3.1.3 (digital goods); Google Play payments policy
and India user choice billing. A wallet bought on iOS through the gateway may pay only for real-time one-to-one
sessions: the ledger records the funding path per credit lot, and a lot funded that way is refused for digital goods.
Credit is granted only from a verified, idempotent server event (webhook or store server notification), never from the
client callback.

## Corrections after review

- Signature: `route(platform, country, product_type, settings)`. `platform` is client input: it is recorded on the
  payment and never widens what a credit lot may buy. Unknown combinations return `blocked`.
- User choice billing is offered only for country `IN` and only when the setting `play_user_choice` is on
  (default off); plain Play billing is the Android default.
- Spending rules per funding path: `money_core.md`.
