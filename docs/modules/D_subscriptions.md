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


## Change order 16: subscription updates (`backend/updates/`)

Flags `subscriptions`, `email_notices`, `whatsapp`, `push` (all off). API: `openapi/updates.json`.

- Pipeline: `events.py` (dated changes of a chart) -> `planner.py` (merge, cap) -> `messages.py` (mr/hi/en, chart
  specific) -> the owner's approval of the template (`compose.py`, admin panel) -> `delivery.py` (inbox, push, SES,
  WhatsApp Cloud API) -> app page `#/updates/<id>`. `contract.py` holds the shared shapes and gates.
- Plans, free month, pre-debit notice, receipts, skip, written questions, settings, family consent and deletion:
  `subscription.py`. Dashboard, template review, send history, kill switches: `admin.py`.
- Config: `config/updates.yaml`, `config/billing.yaml`, `config/whatsapp_templates.yaml`.
- Review pack and simulation: `docs/review/subscription_templates/` (`python backend/tools/simulate_updates.py`).
- Owner setup: `docs/OPS_EMAIL.md`, `docs/OPS_WHATSAPP.md`.
