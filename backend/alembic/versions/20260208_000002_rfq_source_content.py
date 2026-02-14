"""Add RFQ source filename and source text."""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "20260208_000002"
down_revision = "20260208_000001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("rfqs", sa.Column("source_filename", sa.String(length=255), nullable=True))
    op.add_column("rfqs", sa.Column("source_text", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("rfqs", "source_text")
    op.drop_column("rfqs", "source_filename")
