"""school chat tables

Revision ID: 001_school_chat
Revises:
Create Date: 2026-11-21
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from migrations.util import column_exists, table_exists, unique_constraint_exists

revision: str = "001_school_chat"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    if not column_exists("users", "verified"):
        op.add_column(
            "users", sa.Column("verified", sa.Boolean(), server_default="false")
        )
    if not column_exists("users", "nickname"):
        op.add_column("users", sa.Column("nickname", sa.String(64), nullable=True))
    if not column_exists("users", "grade"):
        op.add_column("users", sa.Column("grade", sa.String(32), nullable=True))
    if not column_exists("users", "interests"):
        op.add_column("users", sa.Column("interests", sa.Text(), nullable=True))
    if not column_exists("users", "state"):
        op.add_column(
            "users",
            sa.Column("state", sa.String(32), server_default="none", nullable=False),
        )
    if not column_exists("users", "in_match_queue"):
        op.add_column(
            "users", sa.Column("in_match_queue", sa.Boolean(), server_default="false")
        )
    if not column_exists("users", "active_chat_id"):
        op.add_column("users", sa.Column("active_chat_id", sa.BigInteger(), nullable=True))
    if not column_exists("users", "share_contact_ready"):
        op.add_column(
            "users",
            sa.Column("share_contact_ready", sa.Boolean(), server_default="false"),
        )
    if not unique_constraint_exists("users", "uq_users_email"):
        op.create_unique_constraint("uq_users_email", "users", ["email"])

    if not table_exists("verification_codes"):
        op.create_table(
            "verification_codes",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("user_id", sa.BigInteger(), nullable=False),
            sa.Column("email", sa.String(255), nullable=False),
            sa.Column("code", sa.String(6), nullable=False),
            sa.Column("attempts", sa.Integer(), server_default="0"),
            sa.Column("expires_at", sa.DateTime(), nullable=False),
            sa.Column("last_sent_at", sa.DateTime(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(
            "ix_verification_codes_user_id", "verification_codes", ["user_id"]
        )

    if not table_exists("school_domains"):
        op.create_table(
            "school_domains",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("domain", sa.String(255), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("domain"),
        )

    if not table_exists("active_chats"):
        op.create_table(
            "active_chats",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("user_a_id", sa.BigInteger(), nullable=False),
            sa.Column("user_b_id", sa.BigInteger(), nullable=False),
            sa.Column("user_a_share", sa.Boolean(), server_default="false"),
            sa.Column("user_b_share", sa.Boolean(), server_default="false"),
            sa.Column("started_at", sa.DateTime(), nullable=True),
            sa.Column("ended_at", sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_active_chats_user_a_id", "active_chats", ["user_a_id"])
        op.create_index("ix_active_chats_user_b_id", "active_chats", ["user_b_id"])

    if not table_exists("user_blocks"):
        op.create_table(
            "user_blocks",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("blocker_id", sa.BigInteger(), nullable=False),
            sa.Column("blocked_id", sa.BigInteger(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_user_blocks_blocker_id", "user_blocks", ["blocker_id"])
        op.create_index("ix_user_blocks_blocked_id", "user_blocks", ["blocked_id"])

    if not table_exists("reports"):
        op.create_table(
            "reports",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("reporter_id", sa.BigInteger(), nullable=False),
            sa.Column("reported_id", sa.BigInteger(), nullable=False),
            sa.Column("chat_id", sa.Integer(), nullable=True),
            sa.Column("reason", sa.String(1024), nullable=False),
            sa.Column("status", sa.String(16), server_default="open"),
            sa.Column("created_at", sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint("id"),
        )

    if not table_exists("bot_settings"):
        op.create_table(
            "bot_settings",
            sa.Column("key", sa.String(64), nullable=False),
            sa.Column("value", sa.String(255), nullable=False),
            sa.PrimaryKeyConstraint("key"),
        )


def downgrade() -> None:
    op.drop_table("bot_settings")
    op.drop_table("reports")
    op.drop_index("ix_user_blocks_blocked_id", "user_blocks")
    op.drop_index("ix_user_blocks_blocker_id", "user_blocks")
    op.drop_table("user_blocks")
    op.drop_index("ix_active_chats_user_b_id", "active_chats")
    op.drop_index("ix_active_chats_user_a_id", "active_chats")
    op.drop_table("active_chats")
    op.drop_table("school_domains")
    op.drop_index("ix_verification_codes_user_id", "verification_codes")
    op.drop_table("verification_codes")
    op.drop_constraint("uq_users_email", "users", type_="unique")
    op.drop_column("users", "share_contact_ready")
    op.drop_column("users", "active_chat_id")
    op.drop_column("users", "in_match_queue")
    op.drop_column("users", "state")
    op.drop_column("users", "interests")
    op.drop_column("users", "grade")
    op.drop_column("users", "nickname")
    op.drop_column("users", "verified")