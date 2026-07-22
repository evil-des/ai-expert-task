"""Add created_at and updated_at timestamps to funnel tables."""

import sqlalchemy as sa
from alembic import op

revision = "20260722_02"
down_revision = "20260722_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for table_name in ("users", "scheduled_messages"):
        op.add_column(
            table_name,
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        )
        op.add_column(
            table_name,
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        )


def downgrade() -> None:
    for table_name in ("scheduled_messages", "users"):
        op.drop_column(table_name, "updated_at")
        op.drop_column(table_name, "created_at")
