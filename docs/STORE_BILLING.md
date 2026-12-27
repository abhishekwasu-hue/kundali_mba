# Store billing and `session_credit`

Routes are in `config/billing.yaml` (platform -> product -> path) and in `docs/modules/billing_router.md`.
This file records the policy basis of one exception. A lawyer confirms it before launch.

## What `session_credit` is

Wallet credit that pays for one thing only: a one-to-one, real-time chat, voice or video session (or appointment)
with a human astrologer.

- The ledger enforces it: a `session_credit` lot may pay for `realtime_session` only
  (`backend/app/money/ledger.py`, `may_buy`). It never pays for a report, a subscription, a live (one-to-many)
  session, a written consultation or any other digital item.
- An AI-answered chat (`astrologers.is_ai`) is a digital item (`ai_session`) and never takes `session_credit`.
- The strict limit is what the exemption below rests on. Do not widen it.

## Owner switch

`session_credit_gateway: {android: true, ios: true}` in `config/billing.yaml` sends the purchase through the web
gateway on the apps. Approved by the owner; default on for both.

To turn it off at once if a store asks: `PUT /api/v1/admin/billing/session-credit` with
`{"platform": "android", "gateway": false}` (or `"ios"`). No release is needed; the change is audit-logged. With the
switch off, the row of `routes.session_credit` applies: Android through Play, iOS through StoreKit (both need store
product ids in `wallet.store_products`).

## Policy basis

- Google Play: Play billing is not required for payments for real-time services between two individuals
  (Payments policy, one-to-one services).
- Apple App Store Review Guideline 3.1.3(d), person-to-person services: real-time services between two individuals
  may use purchase methods other than in-app purchase. One-to-few and one-to-many services must use in-app purchase.

## Other payments

Purohit bookings and in-person consultations are physical services: always the payment gateway, never store billing.
