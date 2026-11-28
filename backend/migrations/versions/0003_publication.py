"""Keep generated/reviewed candidates separate from published lesson records."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "lesson_units", sa.Column("publication_state", sa.String(), nullable=False, server_default="generated")
    )
    op.add_column("lesson_units", sa.Column("publication", sa.JSON(), nullable=False, server_default="{}"))
    op.add_column("lesson_units", sa.Column("published_at", sa.String(), nullable=True))
    op.create_table(
        "lesson_drafts",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("unit_id", sa.String(), nullable=False),
        sa.Column("topic_id", sa.String(), sa.ForeignKey("topics.id"), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("tier", sa.String(), nullable=False),
        sa.Column("content_hash", sa.String(), nullable=False),
        sa.Column("content", sa.JSON(), nullable=False),
        sa.Column("state", sa.String(), nullable=False),
        sa.Column("review", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.String(), nullable=False),
    )
    op.create_index("ix_lesson_drafts_topic", "lesson_drafts", ["topic_id"])
    op.create_index("ix_lesson_drafts_unit", "lesson_drafts", ["unit_id"])


def downgrade():
    op.drop_table("lesson_drafts")
    op.drop_column("lesson_units", "published_at")
    op.drop_column("lesson_units", "publication")
    op.drop_column("lesson_units", "publication_state")
