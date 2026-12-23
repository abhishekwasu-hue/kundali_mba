# H. Engagement

Milestone: M1 (push, inbox), M7 (referral, share cards). Flags: flags `push, email_notices, whatsapp (off), referrals (off), share_cards`.

## API

- `POST /devices ; GET /notifications ; POST /notifications/{id}/read`
- `GET|PUT /me/notification-settings {categories, quiet_hours}`
- `GET /me/referral ; POST /coupons/check`
- `GET /share/{kind}/{id}.png  (no birth data unless asked)`

## Tables

devices, notifications, notification_settings, referrals, coupons, coupon_uses

## Screens

inbox, settings, referral, share

## Notes

