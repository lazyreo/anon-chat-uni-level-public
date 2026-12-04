"""store profile on school email

Revision ID: 002_profile_per_email
Revises: 001_school_chat
Create Date: 2026-12-01
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from migrations.util import column_exists, table_exists

revision: str = "002_profile_per_email"
down_revision: Union[str, Sequence[str], None] = "001_school_chat"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    if not table_exists("email_profiles"):
        op.create_table(
            "email_profiles",
            sa.Column("email", sa.String(255), nullable=False),
            sa.Column("nickname", sa.String(64), nullable=True),
            sa.Column("grade", sa.String(32), nullable=True),
            sa.Column("interests", sa.Text(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(),
                server_default=sa.text("now()"),
                nullable=True,
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(),
                server_default=sa.text("now()"),
                nullable=True,
            ),
            sa.PrimaryKeyConstraint("email"),
        )

    if column_exists("users", "nickname"):
        op.execute(
            """
            INSERT INTO email_profiles (email, nickname, grade, interests, created_at)
            SELECT LOWER(email), nickname, grade, interests, created_at
            FROM users
            WHERE email IS NOT NULL
            ON CONFLICT (email) DO NOTHING
            """
        )
        op.drop_column("users", "nickname")
        op.drop_column("users", "grade")
        op.drop_column("users", "interests")


def downgrade() -> None:
    op.add_column("users", sa.Column("interests", sa.Text(), nullable=True))
    op.add_column("users", sa.Column("grade", sa.String(32), nullable=True))
    op.add_column("users", sa.Column("nickname", sa.String(64), nullable=True))
    op.execute(
        """
        UPDATE users u
        SET nickname = ep.nickname,
            grade = ep.grade,
            interests = ep.interests
        FROM email_profiles ep
        WHERE LOWER(u.email) = ep.email
        """
    )
    op.drop_table("email_profiles")