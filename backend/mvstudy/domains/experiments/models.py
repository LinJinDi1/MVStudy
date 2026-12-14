"""登记版本、持久队列与受控产物引用。"""

from datetime import datetime

from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Index,
    Integer, Text, false, func, text, true,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from mvstudy.db import Base


class Algorithm(Base):
    __tablename__ = "algorithms"

    algorithm_id: Mapped[str] = mapped_column(Text, primary_key=True)
    algorithm_version: Mapped[str] = mapped_column(Text, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    input_schema: Mapped[dict] = mapped_column(JSONB, nullable=False)
    output_schema: Mapped[dict] = mapped_column(JSONB, nullable=False)
    timeout_s: Mapped[int] = mapped_column(Integer, nullable=False)
    deployed: Mapped[bool] = mapped_column(Boolean, server_default=true())


class Run(Base):
    __tablename__ = "runs"
    __table_args__ = (
        ForeignKeyConstraint(
            ["case_id", "version", "algorithm_id", "algorithm_version"],
            ["case_algorithms.case_id", "case_algorithms.version",
             "case_algorithms.algorithm_id", "case_algorithms.algorithm_version"],
            name="fk_runs_binding",
        ),
        CheckConstraint("status IN ('queued','running','succeeded','failed')", name="ck_runs_status"),
        CheckConstraint("timeout_s > 0", name="ck_runs_timeout"),
        Index("ix_runs_status_created", "status", "created_at"),
        Index("ix_runs_owner", "owner_id", "created_at"),
        Index("ix_runs_pending_events", "ended_at",
              postgresql_where=text("NOT event_delivered AND status IN ('succeeded','failed')")),
    )

    run_id: Mapped[str] = mapped_column(Text, primary_key=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.user_id", name="fk_runs_owner"))
    class_id: Mapped[str | None] = mapped_column(ForeignKey("classes.class_id", name="fk_runs_class"))
    case_id: Mapped[str] = mapped_column(Text)
    version: Mapped[int]
    algorithm_id: Mapped[str] = mapped_column(Text)
    algorithm_version: Mapped[str] = mapped_column(Text)
    input_file_id: Mapped[str] = mapped_column(ForeignKey("files.file_id", name="fk_runs_input_file"))
    params: Mapped[dict] = mapped_column(JSONB)
    timeout_s: Mapped[int]
    status: Mapped[str] = mapped_column(Text, server_default="queued")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_code: Mapped[str | None] = mapped_column(Text)
    error_message: Mapped[str | None] = mapped_column(Text)
    event_delivered: Mapped[bool] = mapped_column(Boolean, server_default=false())
    outputs: Mapped[list["RunOutput"]] = relationship()


class RunOutput(Base):
    __tablename__ = "run_outputs"

    run_id: Mapped[str] = mapped_column(ForeignKey("runs.run_id", name="fk_run_outputs_run"), primary_key=True)
    file_id: Mapped[str] = mapped_column(ForeignKey("files.file_id", name="fk_run_outputs_file"), primary_key=True)
    label: Mapped[str] = mapped_column(Text)
