"""add processing error to documents

Revision ID: 7e7bff71fadc
Revises: 536afd991eeb
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.

revision: str = '7e7bff71fadc'
down_revision: Union[str, Sequence[str], None] = '536afd991eeb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.add_column(
        "documents",
        sa.Column("processing_error", sa.String(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("documents", "processing_error")
