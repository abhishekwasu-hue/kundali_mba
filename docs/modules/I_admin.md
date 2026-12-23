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

