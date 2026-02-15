"""init keyestate schema

Revision ID: 20261001_000001
Revises: 
Create Date: 2026-10-01 00:00:01
"""

from alembic import op
import sqlalchemy as sa


revision = "20261001_000001"
down_revision = None
branch_labels = None
depends_on = None


user_role = sa.Enum("GUEST", "HOST", "ADMIN", name="user_role")
key_mode = sa.Enum("MEET", "REMOTE", name="key_mode")
booking_status = sa.Enum("PENDING", "CONFIRMED", "CANCELLED", "COMPLETED", name="booking_status")


def upgrade() -> None:
    user_role.create(op.get_bind(), checkfirst=True)
    key_mode.create(op.get_bind(), checkfirst=True)
    booking_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", user_role, nullable=False),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)

    op.create_table(
        "listings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("host_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("address", sa.String(length=255), nullable=False),
        sa.Column("price_per_night", sa.Integer(), nullable=False),
        sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("key_mode", key_mode, nullable=False),
        sa.Column("meet_instructions", sa.Text(), nullable=True),
        sa.Column("check_in_time", sa.Time(), nullable=False),
        sa.Column("check_out_time", sa.Time(), nullable=False),
    )
    op.create_index(op.f("ix_listings_city"), "listings", ["city"], unique=False)
    op.create_index(op.f("ix_listings_host_id"), "listings", ["host_id"], unique=False)

    op.create_table(
        "listing_photos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("listing_id", sa.Integer(), sa.ForeignKey("listings.id", ondelete="CASCADE"), nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=False),
    )

    op.create_table(
        "lock_integrations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("listing_id", sa.Integer(), sa.ForeignKey("listings.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("provider", sa.String(length=120), nullable=False),
        sa.Column("encrypted_credentials", sa.Text(), nullable=False),
        sa.Column("lock_external_id", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )

    op.create_table(
        "bookings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("listing_id", sa.Integer(), sa.ForeignKey("listings.id"), nullable=False),
        sa.Column("guest_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("status", booking_status, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_bookings_listing_id"), "bookings", ["listing_id"], unique=False)
    op.create_index(op.f("ix_bookings_guest_id"), "bookings", ["guest_id"], unique=False)

    op.create_table(
        "access_codes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("booking_id", sa.Integer(), sa.ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("provider", sa.String(length=120), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("external_id", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("access_codes")
    op.drop_index(op.f("ix_bookings_guest_id"), table_name="bookings")
    op.drop_index(op.f("ix_bookings_listing_id"), table_name="bookings")
    op.drop_table("bookings")
    op.drop_table("lock_integrations")
    op.drop_table("listing_photos")
    op.drop_index(op.f("ix_listings_host_id"), table_name="listings")
    op.drop_index(op.f("ix_listings_city"), table_name="listings")
    op.drop_table("listings")
    op.drop_index(op.f("ix_users_id"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    booking_status.drop(op.get_bind(), checkfirst=True)
    key_mode.drop(op.get_bind(), checkfirst=True)
    user_role.drop(op.get_bind(), checkfirst=True)
