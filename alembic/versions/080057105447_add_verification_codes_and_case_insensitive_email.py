"""add verification codes and case-insensitive email

Revision ID: 080057105447
Revises: 8e15d7ed9a5a
Create Date: 2026-09-28 17:15:13.032510

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "080057105447"
down_revision: Union[str, Sequence[str], None] = "8e15d7ed9a5a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "verification_codes",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("code_hash", sa.String(length=60), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_verification_email_code",
        "verification_codes",
        ["email", "code_hash"],
        unique=False,
    )
    op.create_index(
        "ix_verification_email_created",
        "verification_codes",
        ["email", "created_at"],
        unique=False,
    )

    op.drop_constraint("sessions_id_key", "sessions", type_="unique")
    op.drop_constraint("sessions_user_id_fkey", "sessions", type_="foreignkey")
    op.create_foreign_key(
        "sessions_user_id_fkey",
        "sessions",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.alter_column(
        "users",
        "email",
        existing_type=sa.VARCHAR(length=255),
        nullable=True,
    )
    op.drop_constraint("users_email_key", "users", type_="unique")
    op.drop_constraint("users_id_key", "users", type_="unique")
    op.create_index(
        "uq_users_email_lower",
        "users",
        [sa.literal_column("lower(email)")],
        unique=True,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("uq_users_email_lower", table_name="users")
    op.create_unique_constraint("users_id_key", "users", ["id"])
    op.create_unique_constraint("users_email_key", "users", ["email"])
    op.alter_column(
        "users", "email", existing_type=sa.VARCHAR(length=255), nullable=True
    )

    op.drop_constraint("sessions_user_id_fkey", "sessions", type_="foreignkey")
    op.create_foreign_key(
        "sessions_user_id_fkey",
        "sessions",
        "users",
        ["user_id"],
        ["id"],
    )
    op.create_unique_constraint("sessions_id_key", "sessions", ["id"])

    op.drop_index("ix_verification_email_created", table_name="verification_codes")
    op.drop_index("ix_verification_email_code", table_name="verification_codes")
    op.drop_table("verification_codes")
    # ### end Alembic commands ###
