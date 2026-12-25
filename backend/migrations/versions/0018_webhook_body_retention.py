"""The body of an old gateway event may be blanked (data retention); nothing else about it can change

Revision ID: 0018
Revises: 0017
"""

from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None

FIXED = ("id", "provider", "event_id", "received_at")


def _guard(body: str) -> None:
    """The update guard of webhook_events again, with `body` as the rule for raw_enc."""
    postgres = op.get_bind().dialect.name == "postgresql"
    distinct = "IS DISTINCT FROM" if postgres else "IS NOT"
    changed = " OR ".join([f'OLD."{c}" {distinct} NEW."{c}"' for c in FIXED] + [body.format(distinct=distinct)])
    on = " ON webhook_events" if postgres else ""
    op.execute(f"DROP TRIGGER webhook_events_no_update{on}")
    then = "FOR EACH ROW WHEN (" + changed + ") EXECUTE FUNCTION append_only()" if postgres else (
        "WHEN " + changed + " BEGIN SELECT RAISE(ABORT, 'append-only table'); END")
    op.execute(f"CREATE TRIGGER webhook_events_no_update BEFORE UPDATE ON webhook_events {then}")


def upgrade() -> None:
    _guard("""(OLD."raw_enc" {distinct} NEW."raw_enc" AND NEW."raw_enc" {distinct} '')""")


def downgrade() -> None:
    _guard('OLD."raw_enc" {distinct} NEW."raw_enc"')
