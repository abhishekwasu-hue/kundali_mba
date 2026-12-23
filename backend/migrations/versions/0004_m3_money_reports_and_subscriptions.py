"""m3 money, reports and subscriptions

Revision ID: 0004
Revises: 0003
"""

import sqlalchemy as sa
from alembic import op

revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None

# The database itself refuses changes to the append-only money tables (listed columns excepted).
GUARDS = {
    "postgresql": [
        "CREATE OR REPLACE FUNCTION append_only() RETURNS trigger AS $$ BEGIN RAISE EXCEPTION 'append-only table'; END $$ LANGUAGE plpgsql",
        'CREATE TRIGGER wallet_ledger_no_delete BEFORE DELETE ON wallet_ledger FOR EACH ROW EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER wallet_ledger_no_update BEFORE UPDATE ON wallet_ledger FOR EACH ROW WHEN (OLD."id" IS DISTINCT FROM NEW."id" OR OLD."txn_id" IS DISTINCT FROM NEW."txn_id" OR OLD."account_id" IS DISTINCT FROM NEW."account_id" OR OLD."amount_paise" IS DISTINCT FROM NEW."amount_paise" OR OLD."kind" IS DISTINCT FROM NEW."kind" OR OLD."ref" IS DISTINCT FROM NEW."ref" OR OLD."funding_path" IS DISTINCT FROM NEW."funding_path" OR OLD."at" IS DISTINCT FROM NEW."at") EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER payment_events_no_delete BEFORE DELETE ON payment_events FOR EACH ROW EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER payment_events_no_update BEFORE UPDATE ON payment_events FOR EACH ROW WHEN (OLD."id" IS DISTINCT FROM NEW."id" OR OLD."payment_id" IS DISTINCT FROM NEW."payment_id" OR OLD."refund_id" IS DISTINCT FROM NEW."refund_id" OR OLD."from_status" IS DISTINCT FROM NEW."from_status" OR OLD."to_status" IS DISTINCT FROM NEW."to_status" OR OLD."at" IS DISTINCT FROM NEW."at") EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER audit_log_no_delete BEFORE DELETE ON audit_log FOR EACH ROW EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER audit_log_no_update BEFORE UPDATE ON audit_log FOR EACH ROW WHEN (OLD."id" IS DISTINCT FROM NEW."id" OR OLD."actor_id" IS DISTINCT FROM NEW."actor_id" OR OLD."action" IS DISTINCT FROM NEW."action" OR OLD."target" IS DISTINCT FROM NEW."target" OR OLD."before" IS DISTINCT FROM NEW."before" OR OLD."after" IS DISTINCT FROM NEW."after" OR OLD."amount_paise" IS DISTINCT FROM NEW."amount_paise" OR OLD."at" IS DISTINCT FROM NEW."at") EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER webhook_events_no_delete BEFORE DELETE ON webhook_events FOR EACH ROW EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER webhook_events_no_update BEFORE UPDATE ON webhook_events FOR EACH ROW WHEN (OLD."id" IS DISTINCT FROM NEW."id" OR OLD."provider" IS DISTINCT FROM NEW."provider" OR OLD."event_id" IS DISTINCT FROM NEW."event_id" OR OLD."raw_enc" IS DISTINCT FROM NEW."raw_enc" OR OLD."received_at" IS DISTINCT FROM NEW."received_at") EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER invoices_no_delete BEFORE DELETE ON invoices FOR EACH ROW EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER invoices_no_update BEFORE UPDATE ON invoices FOR EACH ROW WHEN (OLD."id" IS DISTINCT FROM NEW."id" OR OLD."payment_id" IS DISTINCT FROM NEW."payment_id" OR OLD."number" IS DISTINCT FROM NEW."number" OR OLD."taxable_paise" IS DISTINCT FROM NEW."taxable_paise" OR OLD."rate_bps" IS DISTINCT FROM NEW."rate_bps" OR OLD."inclusive" IS DISTINCT FROM NEW."inclusive" OR OLD."tax_paise" IS DISTINCT FROM NEW."tax_paise" OR OLD."total_paise" IS DISTINCT FROM NEW."total_paise" OR OLD."description_key" IS DISTINCT FROM NEW."description_key" OR OLD."sac" IS DISTINCT FROM NEW."sac" OR OLD."gstin" IS DISTINCT FROM NEW."gstin" OR OLD."seller_enc" IS DISTINCT FROM NEW."seller_enc" OR OLD."issued_at" IS DISTINCT FROM NEW."issued_at") EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER credit_notes_no_delete BEFORE DELETE ON credit_notes FOR EACH ROW EXECUTE FUNCTION append_only()',
        'CREATE TRIGGER credit_notes_no_update BEFORE UPDATE ON credit_notes FOR EACH ROW WHEN (OLD."id" IS DISTINCT FROM NEW."id" OR OLD."invoice_id" IS DISTINCT FROM NEW."invoice_id" OR OLD."refund_id" IS DISTINCT FROM NEW."refund_id" OR OLD."number" IS DISTINCT FROM NEW."number" OR OLD."taxable_paise" IS DISTINCT FROM NEW."taxable_paise" OR OLD."tax_paise" IS DISTINCT FROM NEW."tax_paise" OR OLD."total_paise" IS DISTINCT FROM NEW."total_paise" OR OLD."issued_at" IS DISTINCT FROM NEW."issued_at") EXECUTE FUNCTION append_only()',
    ],
    "sqlite": [
        "CREATE TRIGGER wallet_ledger_no_delete BEFORE DELETE ON wallet_ledger BEGIN SELECT RAISE(ABORT, 'append-only table'); END",
        'CREATE TRIGGER wallet_ledger_no_update BEFORE UPDATE ON wallet_ledger WHEN OLD."id" IS NOT NEW."id" OR OLD."txn_id" IS NOT NEW."txn_id" OR OLD."account_id" IS NOT NEW."account_id" OR OLD."amount_paise" IS NOT NEW."amount_paise" OR OLD."kind" IS NOT NEW."kind" OR OLD."ref" IS NOT NEW."ref" OR OLD."funding_path" IS NOT NEW."funding_path" OR OLD."at" IS NOT NEW."at" BEGIN SELECT RAISE(ABORT, \'append-only table\'); END',
        "CREATE TRIGGER payment_events_no_delete BEFORE DELETE ON payment_events BEGIN SELECT RAISE(ABORT, 'append-only table'); END",
        'CREATE TRIGGER payment_events_no_update BEFORE UPDATE ON payment_events WHEN OLD."id" IS NOT NEW."id" OR OLD."payment_id" IS NOT NEW."payment_id" OR OLD."refund_id" IS NOT NEW."refund_id" OR OLD."from_status" IS NOT NEW."from_status" OR OLD."to_status" IS NOT NEW."to_status" OR OLD."at" IS NOT NEW."at" BEGIN SELECT RAISE(ABORT, \'append-only table\'); END',
        "CREATE TRIGGER audit_log_no_delete BEFORE DELETE ON audit_log BEGIN SELECT RAISE(ABORT, 'append-only table'); END",
        'CREATE TRIGGER audit_log_no_update BEFORE UPDATE ON audit_log WHEN OLD."id" IS NOT NEW."id" OR OLD."actor_id" IS NOT NEW."actor_id" OR OLD."action" IS NOT NEW."action" OR OLD."target" IS NOT NEW."target" OR OLD."before" IS NOT NEW."before" OR OLD."after" IS NOT NEW."after" OR OLD."amount_paise" IS NOT NEW."amount_paise" OR OLD."at" IS NOT NEW."at" BEGIN SELECT RAISE(ABORT, \'append-only table\'); END',
        "CREATE TRIGGER webhook_events_no_delete BEFORE DELETE ON webhook_events BEGIN SELECT RAISE(ABORT, 'append-only table'); END",
        'CREATE TRIGGER webhook_events_no_update BEFORE UPDATE ON webhook_events WHEN OLD."id" IS NOT NEW."id" OR OLD."provider" IS NOT NEW."provider" OR OLD."event_id" IS NOT NEW."event_id" OR OLD."raw_enc" IS NOT NEW."raw_enc" OR OLD."received_at" IS NOT NEW."received_at" BEGIN SELECT RAISE(ABORT, \'append-only table\'); END',
        "CREATE TRIGGER invoices_no_delete BEFORE DELETE ON invoices BEGIN SELECT RAISE(ABORT, 'append-only table'); END",
        'CREATE TRIGGER invoices_no_update BEFORE UPDATE ON invoices WHEN OLD."id" IS NOT NEW."id" OR OLD."payment_id" IS NOT NEW."payment_id" OR OLD."number" IS NOT NEW."number" OR OLD."taxable_paise" IS NOT NEW."taxable_paise" OR OLD."rate_bps" IS NOT NEW."rate_bps" OR OLD."inclusive" IS NOT NEW."inclusive" OR OLD."tax_paise" IS NOT NEW."tax_paise" OR OLD."total_paise" IS NOT NEW."total_paise" OR OLD."description_key" IS NOT NEW."description_key" OR OLD."sac" IS NOT NEW."sac" OR OLD."gstin" IS NOT NEW."gstin" OR OLD."seller_enc" IS NOT NEW."seller_enc" OR OLD."issued_at" IS NOT NEW."issued_at" BEGIN SELECT RAISE(ABORT, \'append-only table\'); END',
        "CREATE TRIGGER credit_notes_no_delete BEFORE DELETE ON credit_notes BEGIN SELECT RAISE(ABORT, 'append-only table'); END",
        'CREATE TRIGGER credit_notes_no_update BEFORE UPDATE ON credit_notes WHEN OLD."id" IS NOT NEW."id" OR OLD."invoice_id" IS NOT NEW."invoice_id" OR OLD."refund_id" IS NOT NEW."refund_id" OR OLD."number" IS NOT NEW."number" OR OLD."taxable_paise" IS NOT NEW."taxable_paise" OR OLD."tax_paise" IS NOT NEW."tax_paise" OR OLD."total_paise" IS NOT NEW."total_paise" OR OLD."issued_at" IS NOT NEW."issued_at" BEGIN SELECT RAISE(ABORT, \'append-only table\'); END',
    ],
}


def upgrade() -> None:
    # ### commands auto generated by Alembic - please adjust! ###
    op.create_table('audit_log',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('actor_id', sa.String(length=32), nullable=False),
    sa.Column('action', sa.String(length=32), nullable=False),
    sa.Column('target', sa.String(length=80), nullable=False),
    sa.Column('before', sa.Text(), nullable=False),
    sa.Column('after', sa.Text(), nullable=False),
    sa.Column('amount_paise', sa.Integer(), nullable=False),
    sa.Column('at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audit_log_actor_at', 'audit_log', ['actor_id', 'at'], unique=False)
    op.create_table('credit_lots',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('funding_path', sa.String(length=16), nullable=False),
    sa.Column('payment_id', sa.String(length=32), nullable=True),
    sa.Column('initial_paise', sa.Integer(), nullable=False),
    sa.Column('remaining_paise', sa.Integer(), nullable=False),
    sa.Column('promo', sa.Boolean(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_credit_lots_payment_id'), 'credit_lots', ['payment_id'], unique=False)
    op.create_index(op.f('ix_credit_lots_user_id'), 'credit_lots', ['user_id'], unique=False)
    op.create_table('credit_notes',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('invoice_id', sa.String(length=32), nullable=False),
    sa.Column('refund_id', sa.String(length=32), nullable=False),
    sa.Column('number', sa.String(length=16), nullable=False),
    sa.Column('taxable_paise', sa.Integer(), nullable=False),
    sa.Column('tax_paise', sa.Integer(), nullable=False),
    sa.Column('total_paise', sa.Integer(), nullable=False),
    sa.Column('issued_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('number'),
    sa.UniqueConstraint('refund_id')
    )
    op.create_index(op.f('ix_credit_notes_invoice_id'), 'credit_notes', ['invoice_id'], unique=False)
    op.create_index(op.f('ix_credit_notes_user_id'), 'credit_notes', ['user_id'], unique=False)
    op.create_table('entitlements',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('key', sa.String(length=32), nullable=False),
    sa.Column('subscription_id', sa.String(length=32), nullable=False),
    sa.Column('expires_at', sa.DateTime(), nullable=False),
    sa.Column('revoked_at', sa.DateTime(), nullable=True),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('subscription_id', 'key')
    )
    op.create_index(op.f('ix_entitlements_user_id'), 'entitlements', ['user_id'], unique=False)
    op.create_table('idempotency_keys',
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('scope', sa.String(length=32), nullable=False),
    sa.Column('key', sa.String(length=64), nullable=False),
    sa.Column('body_hash', sa.String(length=64), nullable=False),
    sa.Column('response_enc', sa.Text(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('user_id', 'scope', 'key')
    )
    op.create_index(op.f('ix_idempotency_keys_created_at'), 'idempotency_keys', ['created_at'], unique=False)
    op.create_table('invoice_counters',
    sa.Column('fy', sa.String(length=12), nullable=False),
    sa.Column('last_number', sa.Integer(), nullable=False),
    sa.PrimaryKeyConstraint('fy')
    )
    op.create_table('invoices',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('payment_id', sa.String(length=32), nullable=False),
    sa.Column('number', sa.String(length=16), nullable=False),
    sa.Column('taxable_paise', sa.Integer(), nullable=False),
    sa.Column('rate_bps', sa.Integer(), nullable=False),
    sa.Column('inclusive', sa.Boolean(), nullable=False),
    sa.Column('tax_paise', sa.Integer(), nullable=False),
    sa.Column('total_paise', sa.Integer(), nullable=False),
    sa.Column('description_key', sa.String(length=48), nullable=False),
    sa.Column('sac', sa.String(length=16), nullable=False),
    sa.Column('gstin', sa.String(length=20), nullable=False),
    sa.Column('seller_enc', sa.Text(), nullable=False),
    sa.Column('buyer_enc', sa.Text(), nullable=True),
    sa.Column('issued_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('number'),
    sa.UniqueConstraint('payment_id')
    )
    op.create_index(op.f('ix_invoices_user_id'), 'invoices', ['user_id'], unique=False)
    op.create_table('payment_events',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('payment_id', sa.String(length=32), nullable=False),
    sa.Column('refund_id', sa.String(length=32), nullable=True),
    sa.Column('from_status', sa.String(length=20), nullable=False),
    sa.Column('to_status', sa.String(length=20), nullable=False),
    sa.Column('at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_payment_events_payment_id'), 'payment_events', ['payment_id'], unique=False)
    op.create_table('payments',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('quote_id', sa.String(length=32), nullable=False),
    sa.Column('provider', sa.String(length=16), nullable=False),
    sa.Column('provider_ref', sa.String(length=128), nullable=True),
    sa.Column('provider_payment_id', sa.String(length=128), nullable=True),
    sa.Column('product_type', sa.String(length=24), nullable=False),
    sa.Column('product_id', sa.String(length=32), nullable=False),
    sa.Column('target_id', sa.String(length=32), nullable=False),
    sa.Column('amount_paise', sa.Integer(), nullable=False),
    sa.Column('currency', sa.String(length=3), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('platform', sa.String(length=8), nullable=False),
    sa.Column('path', sa.String(length=16), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('ungranted', sa.Boolean(), server_default='0', nullable=False),
    sa.Column('period_end', sa.DateTime(), nullable=True),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('provider', 'provider_payment_id'),
    sa.UniqueConstraint('provider', 'provider_ref')
    )
    op.create_index(op.f('ix_payments_quote_id'), 'payments', ['quote_id'], unique=False)
    op.create_index(op.f('ix_payments_target_id'), 'payments', ['target_id'], unique=False)
    op.create_index(op.f('ix_payments_user_id'), 'payments', ['user_id'], unique=False)
    op.create_table('quotes',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('product_type', sa.String(length=24), nullable=False),
    sa.Column('product_id', sa.String(length=32), nullable=False),
    sa.Column('platform', sa.String(length=8), nullable=False),
    sa.Column('country', sa.String(length=2), nullable=False),
    sa.Column('path', sa.String(length=16), nullable=False),
    sa.Column('user_choice', sa.Boolean(), nullable=False),
    sa.Column('price_paise', sa.Integer(), nullable=False),
    sa.Column('discount_paise', sa.Integer(), nullable=False),
    sa.Column('coupon', sa.String(length=32), nullable=False),
    sa.Column('taxable_paise', sa.Integer(), nullable=False),
    sa.Column('tax_rate_bps', sa.Integer(), nullable=False),
    sa.Column('tax_inclusive', sa.Boolean(), nullable=False),
    sa.Column('tax_paise', sa.Integer(), nullable=False),
    sa.Column('total_paise', sa.Integer(), nullable=False),
    sa.Column('currency', sa.String(length=3), nullable=False),
    sa.Column('refund_terms', sa.String(length=32), nullable=False),
    sa.Column('used', sa.Boolean(), nullable=False),
    sa.Column('expires_at', sa.DateTime(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_quotes_user_id'), 'quotes', ['user_id'], unique=False)
    op.create_table('reconciliation_alerts',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('run_id', sa.String(length=32), nullable=True),
    sa.Column('code', sa.String(length=32), nullable=False),
    sa.Column('ref', sa.String(length=128), nullable=False),
    sa.Column('at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reconciliation_alerts_run_id'), 'reconciliation_alerts', ['run_id'], unique=False)
    op.create_table('reconciliation_runs',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('at', sa.DateTime(), nullable=False),
    sa.Column('checked', sa.Integer(), nullable=False),
    sa.Column('alerts', sa.Integer(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reconciliation_runs_at'), 'reconciliation_runs', ['at'], unique=False)
    op.create_table('refunds',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('payment_id', sa.String(length=32), nullable=False),
    sa.Column('amount_paise', sa.Integer(), nullable=False),
    sa.Column('status', sa.String(length=12), nullable=False),
    sa.Column('provider_refund_id', sa.String(length=128), nullable=True),
    sa.Column('ledger_txn_id', sa.String(length=32), nullable=False),
    sa.Column('lot_id', sa.String(length=32), nullable=True),
    sa.Column('reason_enc', sa.Text(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('auto', sa.Boolean(), server_default='0', nullable=False),
    sa.Column('rejections', sa.Integer(), server_default='0', nullable=False),
    sa.Column('next_attempt_at', sa.DateTime(), nullable=True),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('provider_refund_id')
    )
    op.create_index(op.f('ix_refunds_payment_id'), 'refunds', ['payment_id'], unique=False)
    op.create_index(op.f('ix_refunds_user_id'), 'refunds', ['user_id'], unique=False)
    op.create_table('report_orders',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('report_id', sa.String(length=32), nullable=False),
    sa.Column('profile_id', sa.String(length=32), nullable=True),
    sa.Column('lang', sa.String(length=2), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('data_enc', sa.Text(), nullable=True),
    sa.Column('document_enc', sa.Text(), nullable=True),
    sa.Column('attempts', sa.Integer(), server_default='0', nullable=False),
    sa.Column('locked_until', sa.DateTime(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_report_orders_profile_id'), 'report_orders', ['profile_id'], unique=False)
    op.create_index(op.f('ix_report_orders_user_id'), 'report_orders', ['user_id'], unique=False)
    op.create_table('settings',
    sa.Column('key', sa.String(length=80), nullable=False),
    sa.Column('value', sa.Text(), nullable=False),
    sa.Column('updated_by', sa.String(length=32), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('key')
    )
    op.create_table('subscriptions',
    sa.Column('id', sa.String(length=32), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('plan_id', sa.String(length=32), nullable=False),
    sa.Column('path', sa.String(length=16), nullable=False),
    sa.Column('provider_ref', sa.String(length=128), nullable=True),
    sa.Column('status', sa.String(length=12), nullable=False),
    sa.Column('cancel_at_period_end', sa.Boolean(), server_default='0', nullable=False),
    sa.Column('period_end', sa.DateTime(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('mandate_live', sa.Boolean(), server_default='0', nullable=False),
    sa.Column('mandate_cancel', sa.String(length=12), server_default='', nullable=False),
    sa.Column('refunded_at', sa.DateTime(), nullable=True),
    sa.Column('mandate_retry_at', sa.DateTime(), nullable=True),
    sa.Column('plan_amount_paise', sa.Integer(), server_default='0', nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_subscriptions_provider_ref'), 'subscriptions', ['provider_ref'], unique=False)
    op.create_index(op.f('ix_subscriptions_user_id'), 'subscriptions', ['user_id'], unique=False)
    op.create_table('wallet_accounts',
    sa.Column('id', sa.String(length=48), nullable=False),
    sa.Column('user_id', sa.String(length=32), nullable=True),
    sa.Column('kind', sa.String(length=16), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_wallet_accounts_user_id'), 'wallet_accounts', ['user_id'], unique=False)
    op.create_table('wallet_ledger',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('txn_id', sa.String(length=32), nullable=False),
    sa.Column('account_id', sa.String(length=48), nullable=False),
    sa.Column('amount_paise', sa.Integer(), nullable=False),
    sa.Column('kind', sa.String(length=24), nullable=False),
    sa.Column('ref', sa.String(length=64), nullable=False),
    sa.Column('funding_path', sa.String(length=16), nullable=False),
    sa.Column('at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_wallet_ledger_account_id'), 'wallet_ledger', ['account_id'], unique=False)
    op.create_index(op.f('ix_wallet_ledger_txn_id'), 'wallet_ledger', ['txn_id'], unique=False)
    op.create_table('wallets',
    sa.Column('user_id', sa.String(length=32), nullable=False),
    sa.Column('cached_balance_paise', sa.Integer(), nullable=False),
    sa.PrimaryKeyConstraint('user_id')
    )
    op.create_table('webhook_events',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('provider', sa.String(length=16), nullable=False),
    sa.Column('event_id', sa.String(length=128), nullable=False),
    sa.Column('raw_enc', sa.Text(), nullable=False),
    sa.Column('received_at', sa.DateTime(), nullable=False),
    sa.Column('processed_at', sa.DateTime(), nullable=True),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('provider', 'event_id')
    )
    # ### end Alembic commands ###
    for statement in GUARDS[op.get_bind().dialect.name]:
        op.execute(statement)


def downgrade() -> None:
    # ### commands auto generated by Alembic - please adjust! ###
    op.drop_table('webhook_events')
    op.drop_table('wallets')
    op.drop_index(op.f('ix_wallet_ledger_txn_id'), table_name='wallet_ledger')
    op.drop_index(op.f('ix_wallet_ledger_account_id'), table_name='wallet_ledger')
    op.drop_table('wallet_ledger')
    op.drop_index(op.f('ix_wallet_accounts_user_id'), table_name='wallet_accounts')
    op.drop_table('wallet_accounts')
    op.drop_index(op.f('ix_subscriptions_user_id'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_provider_ref'), table_name='subscriptions')
    op.drop_table('subscriptions')
    op.drop_table('settings')
    op.drop_index(op.f('ix_report_orders_user_id'), table_name='report_orders')
    op.drop_index(op.f('ix_report_orders_profile_id'), table_name='report_orders')
    op.drop_table('report_orders')
    op.drop_index(op.f('ix_refunds_user_id'), table_name='refunds')
    op.drop_index(op.f('ix_refunds_payment_id'), table_name='refunds')
    op.drop_table('refunds')
    op.drop_index(op.f('ix_reconciliation_runs_at'), table_name='reconciliation_runs')
    op.drop_table('reconciliation_runs')
    op.drop_index(op.f('ix_reconciliation_alerts_run_id'), table_name='reconciliation_alerts')
    op.drop_table('reconciliation_alerts')
    op.drop_index(op.f('ix_quotes_user_id'), table_name='quotes')
    op.drop_table('quotes')
    op.drop_index(op.f('ix_payments_user_id'), table_name='payments')
    op.drop_index(op.f('ix_payments_target_id'), table_name='payments')
    op.drop_index(op.f('ix_payments_quote_id'), table_name='payments')
    op.drop_table('payments')
    op.drop_index(op.f('ix_payment_events_payment_id'), table_name='payment_events')
    op.drop_table('payment_events')
    op.drop_index(op.f('ix_invoices_user_id'), table_name='invoices')
    op.drop_table('invoices')
    op.drop_table('invoice_counters')
    op.drop_index(op.f('ix_idempotency_keys_created_at'), table_name='idempotency_keys')
    op.drop_table('idempotency_keys')
    op.drop_index(op.f('ix_entitlements_user_id'), table_name='entitlements')
    op.drop_table('entitlements')
    op.drop_index(op.f('ix_credit_notes_user_id'), table_name='credit_notes')
    op.drop_index(op.f('ix_credit_notes_invoice_id'), table_name='credit_notes')
    op.drop_table('credit_notes')
    op.drop_index(op.f('ix_credit_lots_user_id'), table_name='credit_lots')
    op.drop_index(op.f('ix_credit_lots_payment_id'), table_name='credit_lots')
    op.drop_table('credit_lots')
    op.drop_index('ix_audit_log_actor_at', table_name='audit_log')
    op.drop_table('audit_log')
    # ### end Alembic commands ###
    if op.get_bind().dialect.name == "postgresql":
        op.execute("DROP FUNCTION IF EXISTS append_only()")
