# H. Engagement

Milestone: M1 (push, inbox), M7 (referral, share cards). Flags: flags `push, email_notices, whatsapp (off), referrals (off), share_cards`.

## API

- `POST /devices ; GET /notifications ; POST /notifications/{id}/read`
- `GET|PUT /me/notification-settings {categories, quiet_hours}`
- `GET /me/referral` (a coupon is checked by the quote: `POST /quotes`)
- `GET /share/{kind}/{id}.png  (no birth data unless asked)`

## Tables

devices, notifications, notification_settings, referrals, coupons, coupon_uses

## Screens

inbox, settings, referral, share

## Notes

Built (M7): `GET /me/referral`, `POST /me/referral/claim`, `GET /share/horoscope/{sign}.png`,
`GET /share/chart/{profile_id}.png?details=none|name|birth`; email and WhatsApp channels in `notify.py`,
sent by the worker (a loop of its own; account messages get three retries) from table `outbox` (after commit; quiet hours queue all but account messages; offers need the
marketing consent).
Not built: referral reward, first-consultation offer, coupon screen.
