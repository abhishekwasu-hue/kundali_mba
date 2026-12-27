"""Subscription updates (change order 16)

Revision ID: 0021
Revises: 0020
"""

import sqlalchemy as sa
from alembic import op

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "update_channels",
        sa.Column("channel", sa.String(length=8), nullable=False),
        sa.Column("killed", sa.Boolean(), nullable=False),
        sa.Column("marketing_paused", sa.Boolean(), nullable=False),
        sa.Column("quality", sa.String(length=8), nullable=False),
        sa.Column("daily_limit", sa.Integer(), nullable=True),
        sa.Column("updated_by", sa.String(length=32), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("channel"),
    )
    op.create_table(
        "update_provider_events",
        sa.Column("provider", sa.String(length=8), nullable=False),
        sa.Column("event_id", sa.String(length=160), nullable=False),
        sa.Column("received_at", sa.DateTime(), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=True),
        sa.PrimaryKeyConstraint("provider", "event_id"),
    )
    op.create_index(op.f("ix_update_provider_events_user_id"), "update_provider_events", ["user_id"], unique=False)
    op.create_index(
        op.f("ix_update_provider_events_received_at"), "update_provider_events", ["received_at"], unique=False
    )
    op.create_table(
        "update_renewals",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("subscription_id", sa.String(length=32), nullable=False),
        sa.Column("plan_id", sa.String(length=32), nullable=False),
        sa.Column("debit_at", sa.DateTime(), nullable=False),
        sa.Column("amount_paise", sa.Integer(), nullable=False),
        sa.Column("reminder_at", sa.DateTime(), nullable=True),
        sa.Column("notice_at", sa.DateTime(), nullable=True),
        sa.Column("skip_requested_at", sa.DateTime(), nullable=True),
        sa.Column("skipped_at", sa.DateTime(), nullable=True),
        sa.Column("receipt_at", sa.DateTime(), nullable=True),
        sa.Column("payment_id", sa.String(length=32), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("subscription_id", "debit_at"),
    )
    op.create_index(op.f("ix_update_renewals_debit_at"), "update_renewals", ["debit_at"], unique=False)
    op.create_index(op.f("ix_update_renewals_payment_id"), "update_renewals", ["payment_id"], unique=False)
    op.create_index(op.f("ix_update_renewals_subscription_id"), "update_renewals", ["subscription_id"], unique=False)
    op.create_index(op.f("ix_update_renewals_user_id"), "update_renewals", ["user_id"], unique=False)
    op.create_table(
        "update_sends",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("message_id", sa.String(length=32), nullable=True),
        sa.Column("dedup_key", sa.String(length=80), nullable=True),
        sa.Column("channel", sa.String(length=8), nullable=False),
        sa.Column("category", sa.String(length=16), nullable=False),
        sa.Column("code", sa.String(length=80), nullable=False),
        sa.Column("lang", sa.String(length=2), nullable=False),
        sa.Column("params_enc", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=10), nullable=False),
        sa.Column("error", sa.String(length=32), nullable=False),
        sa.Column("provider_ref", sa.String(length=128), nullable=True),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("send_after", sa.DateTime(), nullable=False),
        sa.Column("sent_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("dedup_key"),
    )
    op.create_index(op.f("ix_update_sends_created_at"), "update_sends", ["created_at"], unique=False)
    op.create_index("ix_update_sends_due", "update_sends", ["status", "send_after"], unique=False)
    op.create_index(op.f("ix_update_sends_message_id"), "update_sends", ["message_id"], unique=False)
    op.create_index(op.f("ix_update_sends_provider_ref"), "update_sends", ["provider_ref"], unique=False)
    op.create_index("ix_update_sends_user_channel", "update_sends", ["user_id", "channel", "created_at"], unique=False)
    op.create_index(op.f("ix_update_sends_user_id"), "update_sends", ["user_id"], unique=False)
    op.create_table(
        "update_suppressions",
        sa.Column("email_hash", sa.String(length=64), nullable=False),
        sa.Column("reason", sa.String(length=12), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("email_hash"),
    )
    op.create_table(
        "update_templates",
        sa.Column("template_id", sa.String(length=80), nullable=False),
        sa.Column("lang", sa.String(length=2), nullable=False),
        sa.Column("body_hash", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("reviewed_by", sa.String(length=32), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(), nullable=True),
        sa.Column("meta_status", sa.String(length=16), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("template_id", "lang"),
    )
    op.create_table(
        "update_sample_claims",
        sa.Column("contact_hash", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("contact_hash"),
    )
    op.create_table(
        "update_wa_usage",
        sa.Column("phone_hash", sa.String(length=64), nullable=False),
        sa.Column("month", sa.String(length=7), nullable=False),
        sa.Column("service_replies", sa.Integer(), nullable=False),
        sa.Column("charged_replies", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("phone_hash", "month"),
    )
    op.create_table(
        "update_contacts",
        sa.Column("phone_hash", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("last_inbound_at", sa.DateTime(), nullable=True),
        sa.Column("stopped_at", sa.DateTime(), nullable=True),
        sa.Column("marketing_retry_after", sa.DateTime(), nullable=True),
        sa.Column("pending_enc", sa.Text(), nullable=True),
        sa.Column("pending_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("phone_hash"),
    )
    op.create_index(op.f("ix_update_contacts_user_id"), "update_contacts", ["user_id"], unique=False)
    op.create_table(
        "update_deletions",
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("requested_at", sa.DateTime(), nullable=False),
        sa.Column("delete_after", sa.DateTime(), nullable=False),
        sa.Column("notice_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_index(op.f("ix_update_deletions_delete_after"), "update_deletions", ["delete_after"], unique=False)
    op.create_table(
        "update_questions",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("profile_id", sa.String(length=32), nullable=True),
        sa.Column("plan_year_start", sa.Date(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=80), nullable=False),
        sa.Column("source_channel", sa.String(length=8), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("answered_by", sa.String(length=12), nullable=False),
        sa.Column("astrologer_id", sa.String(length=32), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("answered_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
    )
    op.create_index(op.f("ix_update_questions_profile_id"), "update_questions", ["profile_id"], unique=False)
    op.create_index(op.f("ix_update_questions_user_id"), "update_questions", ["user_id"], unique=False)
    op.create_table(
        "update_samples",
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.Column("ends_at", sa.DateTime(), nullable=False),
        sa.Column("asked_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
        sa.UniqueConstraint("id"),
    )
    op.create_index(op.f("ix_update_samples_ends_at"), "update_samples", ["ends_at"], unique=False)
    op.create_table(
        "update_settings",
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("topics", sa.Text(), nullable=False),
        sa.Column("channels", sa.Text(), nullable=False),
        sa.Column("lang", sa.String(length=2), nullable=True),
        sa.Column("max_per_month", sa.Integer(), nullable=False),
        sa.Column("mercury_station", sa.Boolean(), nullable=False),
        sa.Column("paused_until", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_table(
        "update_members",
        sa.Column("profile_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("is_minor", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(length=12), nullable=False),
        sa.Column("permission_at", sa.DateTime(), nullable=True),
        sa.Column("consented_at", sa.DateTime(), nullable=True),
        sa.Column("consent_version", sa.String(length=32), nullable=False),
        sa.Column("parent_consent_at", sa.DateTime(), nullable=True),
        sa.Column("parent_enc", sa.Text(), nullable=True),
        sa.Column("invite_hash", sa.String(length=64), nullable=True),
        sa.Column("invite_expires_at", sa.DateTime(), nullable=True),
        sa.Column("contact_enc", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["profile_id"], ["profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("profile_id"),
    )
    op.create_index(op.f("ix_update_members_invite_hash"), "update_members", ["invite_hash"], unique=True)
    op.create_index(op.f("ix_update_members_user_id"), "update_members", ["user_id"], unique=False)
    op.create_table(
        "update_messages",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("profile_id", sa.String(length=32), nullable=False),
        sa.Column("kind", sa.String(length=24), nullable=False),
        sa.Column("dedup_key", sa.String(length=64), nullable=False),
        sa.Column("send_on", sa.Date(), nullable=False),
        sa.Column("importance", sa.Float(), nullable=False),
        sa.Column("lang", sa.String(length=2), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=12), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("read_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["profile_id"], ["profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("profile_id", "dedup_key"),
    )
    op.create_index(op.f("ix_update_messages_profile_id"), "update_messages", ["profile_id"], unique=False)
    op.create_index(op.f("ix_update_messages_send_on"), "update_messages", ["send_on"], unique=False)
    op.create_index(op.f("ix_update_messages_status"), "update_messages", ["status"], unique=False)
    op.create_index(op.f("ix_update_messages_user_id"), "update_messages", ["user_id"], unique=False)
    op.create_table(
        "update_state",
        sa.Column("profile_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("checked_on", sa.Date(), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["profile_id"], ["profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("profile_id"),
    )
    op.create_index(op.f("ix_update_state_checked_on"), "update_state", ["checked_on"], unique=False)
    op.create_index(op.f("ix_update_state_user_id"), "update_state", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_update_state_user_id"), table_name="update_state")
    op.drop_index(op.f("ix_update_state_checked_on"), table_name="update_state")
    op.drop_table("update_state")
    op.drop_index(op.f("ix_update_messages_user_id"), table_name="update_messages")
    op.drop_index(op.f("ix_update_messages_status"), table_name="update_messages")
    op.drop_index(op.f("ix_update_messages_send_on"), table_name="update_messages")
    op.drop_index(op.f("ix_update_messages_profile_id"), table_name="update_messages")
    op.drop_table("update_messages")
    op.drop_index(op.f("ix_update_members_user_id"), table_name="update_members")
    op.drop_index(op.f("ix_update_members_invite_hash"), table_name="update_members")
    op.drop_table("update_members")
    op.drop_table("update_settings")
    op.drop_index(op.f("ix_update_samples_ends_at"), table_name="update_samples")
    op.drop_table("update_samples")
    op.drop_index(op.f("ix_update_questions_user_id"), table_name="update_questions")
    op.drop_index(op.f("ix_update_questions_profile_id"), table_name="update_questions")
    op.drop_table("update_questions")
    op.drop_index(op.f("ix_update_deletions_delete_after"), table_name="update_deletions")
    op.drop_table("update_deletions")
    op.drop_index(op.f("ix_update_contacts_user_id"), table_name="update_contacts")
    op.drop_table("update_contacts")
    op.drop_table("update_wa_usage")
    op.drop_table("update_sample_claims")
    op.drop_table("update_templates")
    op.drop_table("update_suppressions")
    op.drop_index(op.f("ix_update_sends_user_id"), table_name="update_sends")
    op.drop_index("ix_update_sends_user_channel", table_name="update_sends")
    op.drop_index(op.f("ix_update_sends_provider_ref"), table_name="update_sends")
    op.drop_index(op.f("ix_update_sends_message_id"), table_name="update_sends")
    op.drop_index("ix_update_sends_due", table_name="update_sends")
    op.drop_index(op.f("ix_update_sends_created_at"), table_name="update_sends")
    op.drop_table("update_sends")
    op.drop_index(op.f("ix_update_renewals_user_id"), table_name="update_renewals")
    op.drop_index(op.f("ix_update_renewals_subscription_id"), table_name="update_renewals")
    op.drop_index(op.f("ix_update_renewals_payment_id"), table_name="update_renewals")
    op.drop_index(op.f("ix_update_renewals_debit_at"), table_name="update_renewals")
    op.drop_table("update_renewals")
    op.drop_index(op.f("ix_update_provider_events_user_id"), table_name="update_provider_events")
    op.drop_index(op.f("ix_update_provider_events_received_at"), table_name="update_provider_events")
    op.drop_table("update_provider_events")
    op.drop_table("update_channels")
