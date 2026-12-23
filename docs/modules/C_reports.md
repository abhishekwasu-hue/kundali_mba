# C. Paid digital reports

Milestone: M3. Flags: flag `paid_reports` (off until keys and prices exist).

## API

- `GET /reports/catalogue`
- `POST /reports/orders {report_id, profile_ids, questions, coupon} -> order + payment intent (BillingRouter)`
- `GET /reports/orders, /reports/orders/{id}, /reports/orders/{id}/pdf`

## Tables

report_orders (catalogue in config/reports.yaml, prices editable in settings)

## Screens

catalogue, order, library

## Notes

