# G. Store and puja booking; live sessions (E.14)

Milestone: M8. Flags `store`, `puja`, `live_sessions` (all off). A flag stops new orders only; history, cancel,
return, refund and joining with a ticket stay on. API: `openapi/G.json`.

## As built (M8)

- Catalogue: staff only (`/admin/store/items`, permission `store.manage`, audit-logged); nothing is seeded. Item and
  live-session text in all three languages passes `store/content.py` (moderation lists and
  `content/moderation/remedy.yaml`) or is refused with `claimNotAllowed`.
- Tables: `store_items`, `puja_slots`, `live_sessions`, `store_orders` (lines and address encrypted inside the order;
  no separate `order_items`, `addresses`, `shipments`).
- The server prices every order; `expected_total_paise` must match. Stock, puja places and live seats are taken with
  one conditional update when the order is made, and given back on cancel or after `QUOTE_MINUTES` unpaid.
- States: `awaiting_payment` -> `paid` -> `shipped` -> `delivered` -> `return_requested` -> `refunded`; puja and live
  end at `done`; `cancelled`; a cancelled order that was paid becomes `refunded` when the money has gone back.
  Money arriving for a cancelled order is refunded.
- Cancel by the buyer: goods until shipped, puja until `PUJA_CANCEL_HOURS` before the slot, live until it starts.
  Returns within `STORE_RETURN_DAYS` of delivery; staff with `money.refund` accept them (full refund).
- Payment through the money core and BillingRouter: goods and puja are `physical_good` / `physical_service`
  (gateway only, never a store or wallet credit); live tickets are `live_session` (digital goods). Invoices use the
  same gap-free series; goods and puja use `STORE_TAX_RATE_BPS`, `STORE_HSN_CODE`, `PUJA_SAC_CODE`.
- Live sessions: host is an approved astrologer; viewers get a token that cannot publish; nothing is recorded.
  Price 0 = free.

## After review

- Cancelling or ending a live session can be run again; the worker finishes leftover orders and reconciliation
  reports `liveOrderUnsettled`.
- A refund that fails on a cancelled or returned order leaves it cancelled (`cancelled_at`) and is owed again as
  an automatic refund. Nothing is shipped or performed while a refund of the order is pending or it is refunded.
- Stock of an item changes only by an audited adjustment (`/admin/store/items/{id}/stock`, Idempotency-Key).
- Unpaid orders and units per person are capped. Stock is taken after the gateway was asked.
- Host not started: buyers may cancel after `LIVE_NO_SHOW_CANCEL_MINUTES`; after `LIVE_NO_SHOW_GRACE_MINUTES` the
  session is called off and cannot be started. A session still live the same grace after its length is ended and its
  room closed. Ending before a quarter of the length raises `liveEndedEarly`. A host who is no longer approved: sessions are called off.
- The return reason is encrypted on the order. Staff refunds of orders need an Idempotency-Key and a reason.
- Staff see addresses only of orders still to fulfil (each look audited); they are cleared `STORE_ADDRESS_DAYS`
  after the order is over.

## Not built

Shipping partner adapter and `/webhooks/shipping` (staff enter the tracking number), shipping fees, partner-temple
payouts, gemstone suggestions, multiple quantities of live tickets, group Q&A, chat inside a live session.
