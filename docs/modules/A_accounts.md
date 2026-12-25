# A. Accounts and profiles

Milestone: M1. Flags: accounts (core, always on); flags `signin_phone`, `signin_google`, `signin_apple`.

## API

- `POST /auth/phone/request|verify {phone, code}  (OtpSender adapter: msg91, twilio, log)`
- `POST /auth/google, /auth/apple {id_token}  (verified server-side against the provider keys)`
- `GET|PATCH /me  {lang, age_confirmed, horoscope_profile_id}`
- `GET|POST /profiles, PUT|DELETE /profiles/{id}  {name, relation, birth, permission_confirmed, daily_horoscope}`
- `GET /profiles/{id}/history`
- `GET|POST /me/consents, DELETE /me/consents/{purpose}`
- `POST /me/export -> job; GET /me/export/{id} (zip: JSON + PDFs)`
- `POST /me/delete, DELETE /me/delete  (cooling-off `account.delete_after_days`, default 7)`

## Tables

users (= accounts; add phone, google_sub, apple_sub, age_confirmed_at, delete_after), profiles, profile_history, consents, exports

## Screens

sign-in, profile list and editor, consent notices, privacy centre (export, delete), language picker

## Notes

- The existing `DELETE /me/data` deletes at once; from M1 it becomes `POST /me/delete` (cooling-off). Delete and export
  need a sign-in not older than 10 minutes.
- Accounts are linked only on a provider-verified identical email, or explicitly while signed in. Google and Apple
  tokens: check `aud`, `iss`, `exp`, `nonce`.
- Tokens become revocable: `POST /auth/logout`, a token version on the user; staff sessions last 8 hours.
- Roles: `user_roles` (a person may be user and astrologer) and a role-permission table in code; only admins grant
  roles, each grant audit-logged; the first admin comes from `ADMIN_EMAILS`. Staff viewing birth data or transcripts is
  audit-logged.
- Privacy: a person writes through support tickets (`/tickets`, module J); staff keep grievance and breach records in
  the admin panel; retention days per data type in settings.
- Deletion is refused with a clear message while a session is active or a dispute is open; a wallet balance must be
  refunded or explicitly forfeited first; subscriptions are cancelled.

## Consent and sign-in rules (M1 security review)

- `GET /notices` lists the current notice versions; `POST /me/consents` accepts published versions only.
- Profiles are stored only with an active `storage` consent (`needConsent`). The kundli form's boxes are recorded in
  `consents`. Withdrawing `storage` stops new storage and offers erasure (`DELETE /me/consents/storage?erase=true`).
- Google joins accounts by email only for `@gmail.com` or Workspace (`hd`) addresses; otherwise the person signs in
  with the emailed code and links Google. Admin comes only from an address proven by our own emailed code.
- Deferred to M6: grievances, breach records, role-grant routes and the audit log.

