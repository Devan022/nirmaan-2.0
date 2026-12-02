"""add OIDC login transactions

Revision ID: 4a4e2f92dd21
Revises: cfa6fb115eb0
Create Date: 2026-12-01 00:00:00.000000
"""

import sqlalchemy as sa
from alembic import op

revision = "4a4e2f92dd21"
down_revision = "cfa6fb115eb0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "auth_login_transactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("state_hash", sa.String(length=128), nullable=False),
        sa.Column("nonce", sa.String(length=255), nullable=False),
        sa.Column("code_verifier", sa.String(length=255), nullable=False),
        sa.Column("return_to", sa.String(length=512), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("state_hash"),
    )
    op.create_index("ix_auth_login_transactions_expiry", "auth_login_transactions", ["expires_at"])


def downgrade() -> None:
    op.drop_index("ix_auth_login_transactions_expiry", table_name="auth_login_transactions")
    op.drop_table("auth_login_transactions")
