"""E1 只接收学习事件的最少元信息。"""

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Index, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from mvstudy.db import Base


class LearningEvent(Base):
    __tablename__ = "learning_events"
    __table_args__ = (
        CheckConstraint("(case_id IS NULL) = (version IS NULL)", name="ck_event_case_version"),
        ForeignKeyConstraint(["case_id", "version"], ["case_versions.case_id", "case_versions.version"],
                             name="fk_event_case_version"),
        Index("uq_run_finished", "run_id", unique=True, postgresql_where=text("type = 'run.finished'")),
    )

    event_id: Mapped[str] = mapped_column(Text, primary_key=True)
    type: Mapped[str] = mapped_column(Text)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.user_id", name="fk_event_user"))
    class_id: Mapped[str | None] = mapped_column(Text, ForeignKey("classes.class_id", name="fk_event_class"))
    case_id: Mapped[str | None] = mapped_column(Text)
    version: Mapped[int | None]
    assignment_id: Mapped[str | None] = mapped_column(Text, ForeignKey("assignments.assignment_id", name="fk_event_assignment"))
    submission_id: Mapped[str | None] = mapped_column(Text, ForeignKey("submissions.submission_id", name="fk_event_submission"))
    run_id: Mapped[str | None] = mapped_column(Text, ForeignKey("runs.run_id", name="fk_event_run"))
    status: Mapped[str] = mapped_column(Text)
    topic: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str | None] = mapped_column(Text)
    tool: Mapped[str | None] = mapped_column(Text)
