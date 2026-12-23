"""add document chunks full text search index

Revision ID: 7c4e9a2b1d80
Revises: 2f38eb9be1ad
Create Date: 2026-12-23 15:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7c4e9a2b1d80'
down_revision: Union[str, Sequence[str], None] = '2f38eb9be1ad'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "document_chunks_content_fts_idx",
        "document_chunks",
        [
            sa.text(
                "to_tsvector('english', content)"
            )
        ],
        postgresql_using="gin",
    )


def downgrade() -> None:
    op.drop_index(
        "document_chunks_content_fts_idx",
        table_name="document_chunks",
    )
