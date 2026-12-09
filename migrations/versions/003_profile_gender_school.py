"""add gender and school to email profiles

Revision ID: 003_profile_gender_school
Revises: 002_profile_per_email
Create Date: 2026-12-09
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from migrations.util import column_exists, table_exists

revision: str = "003_profile_gender_school"
down_revision: Union[str, Sequence[str], None] = "002_profile_per_email"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    if not table_exists("email_profiles"):
        return
    if not column_exists("email_profiles", "gender"):
        op.add_column(
            "email_profiles",
            sa.Column("gender", sa.String(32), nullable=True),
        )
    if not column_exists("email_profiles", "school"):
        op.add_column(
            "email_profiles",
            sa.Column("school", sa.String(32), nullable=True),
        )


def downgrade() -> None:
    if column_exists("email_profiles", "school"):
        op.drop_column("email_profiles", "school")
    if column_exists("email_profiles", "gender"):
        op.drop_column("email_profiles", "gender")