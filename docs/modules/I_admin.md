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
Web files: `backend/app/staff/web/`.

Content, banners and coupons (B107, migration 0013):

- `/admin/content`: help centre, learn articles and legal pages (existing pages only), per language. Save a draft,
  publish it (by its revision), withdraw to go back to the file's text; published versions are kept and audit-logged.
  Plain text only; help and learn pass the claim check; legal pages take only the known `{placeholders}` and are
  always served with `draft: true` and the lawyer notice. Calculated astrology text (interpretations, horoscope,
  free texts, questions) is not editable here. Published edits are not in `docs/review/` exports, and they stay in
  place when a release changes the file (withdraw to see the new file text).
- `/admin/banners` (flag `banners`, off): one language each, start and end, plain text, optional in-app page.
  `GET /banners?lang=` gives at most three.
- `/admin/coupons` (role admin, `money.config`; flag `coupons`, off; none seeded): see `money_core.md`.

