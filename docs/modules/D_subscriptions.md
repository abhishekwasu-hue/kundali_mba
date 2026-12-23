# D. Subscriptions

Milestone: M3. Flags: flag `subscriptions` (off).

## API

- `GET /plans`
- `POST /subscriptions {plan_id} -> payment intent`
- `GET /me/subscription ; POST /me/subscription/cancel`
- store notifications: POST /webhooks/play, /webhooks/apple, /webhooks/razorpay

## Tables

subscriptions, entitlements, invoices

## Screens

plans, manage subscription

## Notes

