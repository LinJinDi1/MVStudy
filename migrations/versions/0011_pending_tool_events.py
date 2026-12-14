"""Keep undelivered assistant tool events across restarts."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision = "0011_pending_tool_events"
down_revision = "0010_merge_runs_reviews"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "pending_tool_events",
        sa.Column("event_id", sa.Text, primary_key=True),
        sa.Column("payload", JSONB, nullable=False),
    )


def downgrade() -> None:
    if op.get_bind().scalar(sa.text("SELECT EXISTS (SELECT FROM pending_tool_events)")):
        raise RuntimeError("请先补发待送达的助教工具事件。")
    op.drop_table("pending_tool_events")
