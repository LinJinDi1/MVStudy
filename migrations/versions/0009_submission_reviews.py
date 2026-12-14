"""Bind each assignment review to an immutable submission file (ticket 24)."""
from alembic import op

revision = "0009_submission_reviews"
down_revision = "0008_case_algorithms"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint("ck_reviews_paste_only", "reviews", type_="check")
    op.create_check_constraint(
        "ck_reviews_source", "reviews",
        "(mode = 'paste' AND submission_id IS NULL AND file_id IS NULL) OR "
        "(mode = 'submission' AND submission_id IS NOT NULL AND file_id IS NOT NULL)",
    )
    op.create_foreign_key(
        "fk_reviews_submission_file", "reviews", "submission_files",
        ["submission_id", "file_id"], ["submission_id", "file_id"],
    )


def downgrade() -> None:
    # Validate first. Never silently delete or relabel saved submission reviews.
    op.create_check_constraint(
        "ck_reviews_paste_only", "reviews",
        "mode = 'paste' AND submission_id IS NULL AND file_id IS NULL",
    )
    op.drop_constraint("fk_reviews_submission_file", "reviews", type_="foreignkey")
    op.drop_constraint("ck_reviews_source", "reviews", type_="check")
