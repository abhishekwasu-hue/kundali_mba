"""Service partners, family services and trust (change order 17)

Revision ID: 0022
Revises: 0021
"""

import sqlalchemy as sa
from alembic import op

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None


IDENTITY = ("display_name", "photo_url", "languages", "experience_years", "bio_enc", "kyc_status",
            "linked_account_id", "bank_enc", "pan_enc", "public_listing")  # fmt: skip
PER_ROLE = ("status", "verified_at", "commission_bps", "rating_sum", "rating_count")


def _moved() -> list[sa.Column]:
    """The columns of `astrologers` that move to the partner tables, as they were before."""
    return [
        sa.Column("display_name", sa.String(length=80), server_default="", nullable=False),
        sa.Column("photo_url", sa.String(length=300), server_default="", nullable=False),
        sa.Column("languages", sa.String(length=64), server_default="", nullable=False),
        sa.Column("experience_years", sa.Integer(), server_default="0", nullable=False),
        sa.Column("bio_enc", sa.Text(), nullable=True),
        sa.Column("kyc_status", sa.String(length=12), server_default="none", nullable=False),
        sa.Column("linked_account_id", sa.String(length=64), nullable=True),
        sa.Column("bank_enc", sa.Text(), nullable=True),
        sa.Column("pan_enc", sa.Text(), nullable=True),
        sa.Column("public_listing", sa.Boolean(), server_default="0", nullable=False),
        sa.Column("status", sa.String(length=12), server_default="applied", nullable=False),
        sa.Column("verified_at", sa.DateTime(), nullable=True),
        sa.Column("commission_bps", sa.Integer(), nullable=True),
        sa.Column("rating_sum", sa.Integer(), server_default="0", nullable=False),
        sa.Column("rating_count", sa.Integer(), server_default="0", nullable=False),
    ]


def _move_rows() -> None:  # noqa: S608 - fixed column names only
    """Every astrologer becomes a partner (same id) with an `astrologer` role."""
    identity = ", ".join(IDENTITY)
    of_application = "(SELECT {} FROM astrologer_applications x WHERE x.astrologer_id = a.id)"
    op.execute(
        f"INSERT INTO service_partners (id, user_id, {identity}, agreement_version, agreed_at, created_at) "  # noqa: S608
        f"SELECT a.id, a.user_id, {identity}, COALESCE({of_application.format('x.agreement_version')}, ''), "
        f"{of_application.format('x.agreed_at')}, a.created_at FROM astrologers a"
    )
    per_role = ", ".join(PER_ROLE)
    op.execute(
        f"INSERT INTO partner_roles (partner_id, role, user_id, {per_role}, created_at) "  # noqa: S608
        f"SELECT id, 'astrologer', user_id, {per_role}, created_at FROM astrologers"
    )
    op.execute("UPDATE astrologers SET partner_id = id")


def upgrade() -> None:
    op.create_table(
        "booking_offers",
        sa.Column("booking_id", sa.String(length=32), nullable=False),
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("offered_at", sa.DateTime(), nullable=False),
        sa.Column("outcome", sa.String(length=10), nullable=False),
        sa.PrimaryKeyConstraint("booking_id", "partner_id"),
    )
    op.create_table(
        "booking_proofs",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("booking_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("kind", sa.String(length=8), nullable=False),
        sa.Column("path", sa.String(length=300), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_booking_proofs_booking_id"), "booking_proofs", ["booking_id"], unique=False)
    op.create_index(op.f("ix_booking_proofs_user_id"), "booking_proofs", ["user_id"], unique=False)
    op.create_table(
        "booking_ratings",
        sa.Column("booking_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("role", sa.String(length=12), nullable=False),
        sa.Column("stars", sa.Integer(), nullable=False),
        sa.Column("text_enc", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("status", sa.String(length=10), server_default="pending", nullable=False),
        sa.PrimaryKeyConstraint("booking_id"),
    )
    op.create_index(op.f("ix_booking_ratings_partner_id"), "booking_ratings", ["partner_id"], unique=False)
    op.create_index(op.f("ix_booking_ratings_user_id"), "booking_ratings", ["user_id"], unique=False)
    op.create_table(
        "intro_uses",
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("session_id", sa.String(length=32), nullable=False),
        sa.Column("astrologer_id", sa.String(length=32), nullable=False),
        sa.Column("used_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("user_id", "session_id"),
    )
    op.create_index(op.f("ix_intro_uses_astrologer_id"), "intro_uses", ["astrologer_id"], unique=False)
    op.create_table(
        "marketplace_events",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("kind", sa.String(length=12), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=False),
        sa.Column("role", sa.String(length=12), nullable=False),
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("count", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("day", "kind", "state", "district", "role", "partner_id"),
    )
    op.create_index(op.f("ix_marketplace_events_day"), "marketplace_events", ["day"], unique=False)
    op.create_table(
        "partner_areas",
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("role", sa.String(length=12), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=False),
        sa.Column("taluka", sa.String(length=100), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("partner_id", "role", "state", "district", "taluka"),
    )
    op.create_index(op.f("ix_partner_areas_district"), "partner_areas", ["district"], unique=False)
    op.create_index(op.f("ix_partner_areas_user_id"), "partner_areas", ["user_id"], unique=False)
    op.create_table(
        "partner_blocked_dates",
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.PrimaryKeyConstraint("partner_id", "day"),
    )
    op.create_index(op.f("ix_partner_blocked_dates_user_id"), "partner_blocked_dates", ["user_id"], unique=False)
    op.create_table(
        "partner_hours",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("weekday", sa.Integer(), nullable=False),
        sa.Column("start", sa.String(length=5), nullable=False),
        sa.Column("end", sa.String(length=5), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_partner_hours_partner_id"), "partner_hours", ["partner_id"], unique=False)
    op.create_index(op.f("ix_partner_hours_user_id"), "partner_hours", ["user_id"], unique=False)
    op.create_table(
        "partner_references",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=False),
        sa.Column("outcome", sa.String(length=8), nullable=False),
        sa.Column("notes_enc", sa.Text(), nullable=True),
        sa.Column("checked_by", sa.String(length=32), nullable=True),
        sa.Column("checked_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_partner_references_partner_id"), "partner_references", ["partner_id"], unique=False)
    op.create_index(op.f("ix_partner_references_user_id"), "partner_references", ["user_id"], unique=False)
    op.create_table(
        "partner_rites",
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("rite_key", sa.String(length=48), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("dakshina_paise", sa.Integer(), nullable=False),
        sa.Column("samagri_included", sa.Boolean(), nullable=False),
        sa.Column("samagri_paise", sa.Integer(), nullable=False),
        sa.Column("travel_paise", sa.Integer(), nullable=False),
        sa.Column("temple_id", sa.String(length=32), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("partner_id", "rite_key"),
    )
    op.create_index(op.f("ix_partner_rites_rite_key"), "partner_rites", ["rite_key"], unique=False)
    op.create_index(op.f("ix_partner_rites_user_id"), "partner_rites", ["user_id"], unique=False)
    op.create_table(
        "partner_roles",
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("role", sa.String(length=12), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=12), server_default="applied", nullable=False),
        sa.Column("verified_at", sa.DateTime(), nullable=True),
        sa.Column("commission_bps", sa.Integer(), nullable=True),
        sa.Column("rating_sum", sa.Integer(), server_default="0", nullable=False),
        sa.Column("rating_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("partner_id", "role"),
    )
    op.create_index(op.f("ix_partner_roles_user_id"), "partner_roles", ["user_id"], unique=False)
    op.create_table(
        "purohit_profiles",
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("traditions", sa.String(length=200), nullable=False),
        sa.Column("home_radius_km", sa.Integer(), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("online_sankalp", sa.Boolean(), nullable=False),
        sa.Column("accepting", sa.Boolean(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("partner_id"),
    )
    op.create_index(op.f("ix_purohit_profiles_user_id"), "purohit_profiles", ["user_id"], unique=False)
    op.create_table(
        "rite_settings",
        sa.Column("rite_key", sa.String(length=48), nullable=False),
        sa.Column("min_paise", sa.Integer(), nullable=False),
        sa.Column("max_paise", sa.Integer(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("data", sa.Text(), nullable=True),
        sa.Column("updated_by", sa.String(length=32), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("rite_key"),
    )
    op.create_table(
        "service_bookings",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("kind", sa.String(length=10), nullable=False),
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("rite_key", sa.String(length=48), nullable=False),
        sa.Column("mode", sa.String(length=8), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("lang", sa.String(length=2), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=False),
        sa.Column("taluka", sa.String(length=100), nullable=False),
        sa.Column("start_at", sa.DateTime(), nullable=False),
        sa.Column("payer_tz", sa.String(length=48), nullable=False),
        sa.Column("family_tz", sa.String(length=48), nullable=False),
        sa.Column("nri", sa.Boolean(), nullable=False),
        sa.Column("profile_id", sa.String(length=32), nullable=True),
        sa.Column("address_enc", sa.Text(), nullable=True),
        sa.Column("sankalp_enc", sa.Text(), nullable=True),
        sa.Column("dakshina_paise", sa.Integer(), server_default="0", nullable=False),
        sa.Column("samagri_paise", sa.Integer(), server_default="0", nullable=False),
        sa.Column("travel_paise", sa.Integer(), server_default="0", nullable=False),
        sa.Column("fee_paise", sa.Integer(), server_default="0", nullable=False),
        sa.Column("fee_tax_paise", sa.Integer(), server_default="0", nullable=False),
        sa.Column("commission_bps", sa.Integer(), nullable=False),
        sa.Column("order_id", sa.String(length=32), nullable=True),
        sa.Column("accept_by", sa.DateTime(), nullable=True),
        sa.Column("accepted_at", sa.DateTime(), nullable=True),
        sa.Column("done_at", sa.DateTime(), nullable=True),
        sa.Column("proof_due_at", sa.DateTime(), nullable=True),
        sa.Column("confirmed_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("share_excluded", sa.Text(), server_default="", nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_service_bookings_accept_by"), "service_bookings", ["accept_by"], unique=False)
    op.create_index(op.f("ix_service_bookings_order_id"), "service_bookings", ["order_id"], unique=False)
    op.create_index(op.f("ix_service_bookings_partner_id"), "service_bookings", ["partner_id"], unique=False)
    op.create_index(op.f("ix_service_bookings_proof_due_at"), "service_bookings", ["proof_due_at"], unique=False)
    op.create_index(op.f("ix_service_bookings_start_at"), "service_bookings", ["start_at"], unique=False)
    op.create_index(op.f("ix_service_bookings_status"), "service_bookings", ["status"], unique=False)
    op.create_index(op.f("ix_service_bookings_user_id"), "service_bookings", ["user_id"], unique=False)
    op.create_table(
        "service_partners",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("display_name", sa.String(length=80), server_default="", nullable=False),
        sa.Column("photo_url", sa.String(length=300), server_default="", nullable=False),
        sa.Column("languages", sa.String(length=64), server_default="", nullable=False),
        sa.Column("experience_years", sa.Integer(), server_default="0", nullable=False),
        sa.Column("bio_enc", sa.Text(), nullable=True),
        sa.Column("kyc_status", sa.String(length=12), server_default="none", nullable=False),
        sa.Column("linked_account_id", sa.String(length=64), nullable=True),
        sa.Column("bank_enc", sa.Text(), nullable=True),
        sa.Column("pan_enc", sa.Text(), nullable=True),
        sa.Column("agreement_version", sa.String(length=8), server_default="", nullable=False),
        sa.Column("agreed_at", sa.DateTime(), nullable=True),
        sa.Column("public_listing", sa.Boolean(), server_default="0", nullable=False),
        sa.Column("progress_enc", sa.Text(), nullable=True),
        sa.Column("referral_code", sa.String(length=12), nullable=True),
        sa.Column("referred_by", sa.String(length=32), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(op.f("ix_service_partners_referral_code"), "service_partners", ["referral_code"], unique=True)
    op.create_index(op.f("ix_service_partners_referred_by"), "service_partners", ["referred_by"], unique=False)
    op.create_table(
        "temple_authorisations",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("partner_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("temple_name", sa.String(length=160), nullable=False),
        sa.Column("file_path", sa.String(length=300), nullable=False),
        sa.Column("status", sa.String(length=10), nullable=False),
        sa.Column("decided_by", sa.String(length=32), nullable=True),
        sa.Column("decided_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_temple_authorisations_partner_id"), "temple_authorisations", ["partner_id"], unique=False)
    op.create_index(op.f("ix_temple_authorisations_user_id"), "temple_authorisations", ["user_id"], unique=False)
    op.create_table(
        "ancestors",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_ancestors_user_id"), "ancestors", ["user_id"], unique=False)
    op.create_table(
        "family_reminders",
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("subject_id", sa.String(length=32), nullable=False),
        sa.Column("kind", sa.String(length=48), nullable=False),
        sa.Column("on_date", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "subject_id", "kind", "on_date"),
    )
    op.create_table(
        "name_shortlists",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=False),
        sa.Column("share_hash", sa.String(length=64), nullable=True),
        sa.Column("share_expires_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_name_shortlists_share_expires_at"), "name_shortlists", ["share_expires_at"], unique=False)
    op.create_index(op.f("ix_name_shortlists_share_hash"), "name_shortlists", ["share_hash"], unique=True)
    op.create_index(op.f("ix_name_shortlists_user_id"), "name_shortlists", ["user_id"], unique=False)
    op.create_table(
        "predictions",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("profile_id", sa.String(length=32), nullable=True),
        sa.Column("source", sa.String(length=8), nullable=False),
        sa.Column("topic", sa.String(length=24), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=False),
        sa.Column("window_from", sa.Date(), nullable=False),
        sa.Column("window_to", sa.Date(), nullable=False),
        sa.Column("outcome", sa.String(length=8), nullable=False),
        sa.Column("reminded_at", sa.DateTime(), nullable=True),
        sa.Column("answered_at", sa.DateTime(), nullable=True),
        sa.Column("aggregate_opt_in", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_predictions_profile_id"), "predictions", ["profile_id"], unique=False)
    op.create_index(op.f("ix_predictions_user_id"), "predictions", ["user_id"], unique=False)
    op.create_index(op.f("ix_predictions_window_to"), "predictions", ["window_to"], unique=False)
    op.create_table(
        "second_opinions",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("profile_id", sa.String(length=32), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=False),
        sa.Column("review", sa.String(length=10), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_second_opinions_profile_id"), "second_opinions", ["profile_id"], unique=False)
    op.create_index(op.f("ix_second_opinions_user_id"), "second_opinions", ["user_id"], unique=False)
    op.create_table(
        "wellbeing_holds",
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("quiet_until", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_table(
        "family_preferences",
        sa.Column("profile_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=32), nullable=False),
        sa.Column("data_enc", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["profile_id"], ["profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("profile_id"),
    )
    op.create_index(op.f("ix_family_preferences_user_id"), "family_preferences", ["user_id"], unique=False)

    op.add_column("astrologers", sa.Column("partner_id", sa.String(length=32), nullable=True))
    _move_rows()
    with op.batch_alter_table("astrologers") as batch:
        batch.alter_column("partner_id", existing_type=sa.String(length=32), nullable=False)
        batch.create_unique_constraint("uq_astrologers_partner_id", ["partner_id"])
        batch.add_column(sa.Column("is_ai", sa.Boolean(), server_default="0", nullable=False))
        batch.add_column(sa.Column("intro_opt_in", sa.Boolean(), server_default="0", nullable=False))
        batch.add_column(sa.Column("inperson_paise", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("office_address_enc", sa.Text(), nullable=True))
        for name in (*IDENTITY, *PER_ROLE):
            batch.drop_column(name)
    op.add_column("messages", sa.Column("held", sa.Boolean(), server_default="0", nullable=False))
    with op.batch_alter_table("puja_partners") as batch:
        batch.add_column(sa.Column("service_partner_id", sa.String(length=32), nullable=True))
        batch.create_unique_constraint("uq_puja_partners_service_partner_id", ["service_partner_id"])
    op.add_column("sessions", sa.Column("intro", sa.Boolean(), server_default="0", nullable=False))
    op.add_column("sessions", sa.Column("wellbeing_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    """Partners without an astrologer row (purohits) are lost with their tables."""
    op.drop_column("sessions", "wellbeing_at")
    op.drop_column("sessions", "intro")
    with op.batch_alter_table("puja_partners") as batch:
        batch.drop_constraint("uq_puja_partners_service_partner_id", type_="unique")
        batch.drop_column("service_partner_id")
    op.drop_column("messages", "held")
    for column in _moved():
        op.add_column("astrologers", column)
    for name in IDENTITY:
        op.execute(
            f"UPDATE astrologers SET {name} = "  # noqa: S608
            f"(SELECT p.{name} FROM service_partners p WHERE p.id = astrologers.partner_id)"  # noqa: S608
        )
    for name in PER_ROLE:
        op.execute(
            f"UPDATE astrologers SET {name} = (SELECT r.{name} FROM partner_roles r "  # noqa: S608
            "WHERE r.partner_id = astrologers.partner_id AND r.role = 'astrologer')"
        )
    with op.batch_alter_table("astrologers") as batch:
        batch.drop_constraint("uq_astrologers_partner_id", type_="unique")
        for name in ("office_address_enc", "inperson_paise", "intro_opt_in", "is_ai", "partner_id"):
            batch.drop_column(name)
    op.drop_table("family_preferences")
    op.drop_table("wellbeing_holds")
    op.drop_table("second_opinions")
    op.drop_table("predictions")
    op.drop_table("name_shortlists")
    op.drop_table("family_reminders")
    op.drop_table("ancestors")
    op.drop_table("temple_authorisations")
    op.drop_table("service_partners")
    op.drop_table("service_bookings")
    op.drop_table("rite_settings")
    op.drop_table("purohit_profiles")
    op.drop_table("partner_roles")
    op.drop_table("partner_rites")
    op.drop_table("partner_references")
    op.drop_table("partner_hours")
    op.drop_table("partner_blocked_dates")
    op.drop_table("partner_areas")
    op.drop_table("marketplace_events")
    op.drop_table("intro_uses")
    op.drop_table("booking_ratings")
    op.drop_table("booking_proofs")
    op.drop_table("booking_offers")
