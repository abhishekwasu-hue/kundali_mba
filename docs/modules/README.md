# Module contracts (Phase 2, milestone M0)

One file per module of the Phase 2 prompt. Code is built against the contract; a change to a contract is committed with
the code that needs it. Status per module: `docs/PROGRESS.md`. Path owners: `docs/AGENT_BOARD.md`.

## Conventions for every module

- API under `/api/v1`; JSON; errors are `{"detail": "<message code>"}` with the code translated by the app.
- Auth: bearer token. Roles `guest, user, astrologer, support, moderator, finance, admin` (least privilege; a
  `require(role, permission)` dependency). Admin routes under `/api/v1/admin/...`.
- IDs are random strings; times are UTC ISO-8601; money is integer paise with `currency` (`INR`).
- Every write that can be retried takes an `Idempotency-Key` header (required on money routes).
- Lists: `?cursor=&limit=` (max 100), reply `{"items": [...], "next_cursor": null}`.
- Feature flag: `config/features.yaml`, overridden by the `feature_flags` table. A module that is off returns 404
  `featureOff` and `/meta` lists the enabled flags so the app hides every entry point. A flag blocks only **new**
  purchases and sessions. Webhooks and the end, settle, refund, dispute, history, invoice and cancel routes belong to
  the money core (`money_core.md`) and are never switched off.
- Text: `backend/i18n/strings.yaml` or `content/` in mr, hi, en; never literal user-facing text in code.
- Personal data columns carry `info={"personal": True}`; export and deletion are driven by that tag.
- Migrations: one Alembic revision per module milestone, numbered in merge order.
- Tests: unit, API, at least one end-to-end; screenshots at 1280 and 390 in `docs/screenshots/<module>/`.
