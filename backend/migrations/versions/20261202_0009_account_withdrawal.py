"""Store the account withdrawal timestamp and reason."""

import sqlalchemy as sa
from alembic import op

revision = "20261202_0009"
down_revision = "20261126_0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("withdrawn_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("withdrawal_reason", sa.String(500), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "withdrawal_reason")
    op.drop_column("users", "withdrawn_at")
