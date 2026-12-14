"""Persistent records for authenticated paste and submission reviews."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from ...db import Base


class ReviewRecord(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint(
            "(mode = 'paste' AND submission_id IS NULL AND file_id IS NULL) OR "
            "(mode = 'submission' AND submission_id IS NOT NULL AND file_id IS NOT NULL)",
            name="ck_reviews_source",
        ),
        ForeignKeyConstraint(
            ["submission_id", "file_id"],
            ["submission_files.submission_id", "submission_files.file_id"],
            name="fk_reviews_submission_file",
        ),
        CheckConstraint("status = 'completed'", name="ck_reviews_completed"),
    )

    review_id: Mapped[str] = mapped_column(Text, primary_key=True)
    creator_id: Mapped[str] = mapped_column(
        ForeignKey("users.user_id", name="fk_reviews_creator"), nullable=False,
    )
    mode: Mapped[str] = mapped_column(Text, nullable=False)
    submission_id: Mapped[str | None] = mapped_column(Text)
    file_id: Mapped[str | None] = mapped_column(
        ForeignKey("files.file_id", name="fk_reviews_file"),
    )
    language: Mapped[str] = mapped_column(Text, nullable=False)
    rule_version: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    findings: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
