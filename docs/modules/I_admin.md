# I. Admin panel

Milestone: M6. Flags: flag `admin` (on); role permissions.

## API

- `GET /admin/dashboard`
- `/admin/users, /admin/requests (export, delete)`
- `/admin/astrologers (applications, tests, approvals, rates, commission, suspend)`
- `/admin/money (ledger, refunds, reconciliation, invoices, tax CSV)`
- `/admin/content (draft -> reviewed -> published; lint and validator before publish)`
- `/admin/moderation, /admin/disputes, /admin/flags, /admin/settings, /admin/tickets, /admin/audit`

## Tables

audit_log, feature_flags, settings, content_entries, content_versions

## Screens

web app served at /admin, one page per area

## Notes

Built in M6. Staff sign in with the email code, then an authenticator code (`POST /admin/auth/totp/enroll`, `POST /admin/auth/totp`);
every staff route needs the `X-Admin-Session` header it returns. Routes: `/admin/me`, `/admin/dashboard`, `/admin/users...`,
`/admin/requests`, `/admin/money/{payments,refunds,ledger,invoices,tax.csv}`, `/admin/refunds/{id}/close`, `/admin/flags`,
`/admin/settings`, `/admin/grievances`, `/admin/breaches`, `/admin/tickets`, `/admin/audit`, plus the M3 and M4 staff routes.
Web files: `backend/app/staff/web/`. Not built: the content editor (`/admin/content`), banners, coupons (B107).

