"""持久运行、F1 产物引用及 E1 接收表。只追加课程 v1 登记，不改既有版本。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB, insert

from mvstudy.domains.experiments.course_catalog import COURSE_ALGORITHMS

revision = "0009_experiments_runs"
down_revision = "0008_case_algorithms"
branch_labels = None
depends_on = None


def upgrade() -> None:
    algorithms = sa.table(
        "algorithms", sa.column("algorithm_id", sa.Text), sa.column("algorithm_version", sa.Text),
        sa.column("name", sa.Text), sa.column("input_schema", JSONB),
        sa.column("output_schema", JSONB), sa.column("timeout_s", sa.Integer),
    )
    bind = op.get_bind()
    for spec in COURSE_ALGORITHMS:
        row = {key: spec[key] for key in algorithms.c.keys()}
        bind.execute(insert(algorithms).values(**row).on_conflict_do_nothing())
        saved = bind.execute(sa.select(algorithms).where(
            algorithms.c.algorithm_id == row["algorithm_id"],
            algorithms.c.algorithm_version == row["algorithm_version"],
        )).mappings().one()
        if saved != row:
            raise RuntimeError(f"算法版本已有不同定义，不能覆盖：{row['algorithm_id']}/1")

    # 保留 0008 已可用的样例。课程版本等独立 worker 自检后再开放。
    op.add_column("algorithms", sa.Column("deployed", sa.Boolean, nullable=False, server_default=sa.true()))
    algorithms.append_column(sa.column("deployed", sa.Boolean))
    keys = [(item["algorithm_id"], item["algorithm_version"]) for item in COURSE_ALGORITHMS]
    bind.execute(algorithms.update().where(
        sa.tuple_(algorithms.c.algorithm_id, algorithms.c.algorithm_version).in_(keys)
    ).values(deployed=False))

    op.create_table(
        "runs",
        sa.Column("run_id", sa.Text, primary_key=True),
        sa.Column("owner_id", sa.Text, sa.ForeignKey("users.user_id", name="fk_runs_owner"), nullable=False),
        sa.Column("class_id", sa.Text, sa.ForeignKey("classes.class_id", name="fk_runs_class")),
        sa.Column("case_id", sa.Text, nullable=False),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("algorithm_id", sa.Text, nullable=False),
        sa.Column("algorithm_version", sa.Text, nullable=False),
        sa.Column("input_file_id", sa.Text, sa.ForeignKey("files.file_id", name="fk_runs_input_file"), nullable=False),
        sa.Column("params", JSONB, nullable=False),
        sa.Column("timeout_s", sa.Integer, nullable=False),
        sa.Column("status", sa.Text, nullable=False, server_default="queued"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("ended_at", sa.DateTime(timezone=True)),
        sa.Column("error_code", sa.Text),
        sa.Column("error_message", sa.Text),
        sa.Column("event_delivered", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.ForeignKeyConstraint(
            ["case_id", "version", "algorithm_id", "algorithm_version"],
            ["case_algorithms.case_id", "case_algorithms.version",
             "case_algorithms.algorithm_id", "case_algorithms.algorithm_version"],
            name="fk_runs_binding",
        ),
        sa.CheckConstraint("status IN ('queued','running','succeeded','failed')", name="ck_runs_status"),
        sa.CheckConstraint("timeout_s > 0", name="ck_runs_timeout"),
    )
    op.create_index("ix_runs_status_created", "runs", ["status", "created_at"])
    op.create_index("ix_runs_owner", "runs", ["owner_id", "created_at"])
    op.create_index("ix_runs_pending_events", "runs", ["ended_at"],
                    postgresql_where=sa.text("NOT event_delivered AND status IN ('succeeded','failed')"))
    op.create_table(
        "run_outputs",
        sa.Column("run_id", sa.Text, sa.ForeignKey("runs.run_id", name="fk_run_outputs_run"), primary_key=True),
        sa.Column("file_id", sa.Text, sa.ForeignKey("files.file_id", name="fk_run_outputs_file"), primary_key=True),
        sa.Column("label", sa.Text, nullable=False),
    )
    op.create_table(
        "learning_events",
        sa.Column("event_id", sa.Text, primary_key=True),
        sa.Column("type", sa.Text, nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("user_id", sa.Text, sa.ForeignKey("users.user_id", name="fk_event_user"), nullable=False),
        sa.Column("class_id", sa.Text, sa.ForeignKey("classes.class_id", name="fk_event_class")),
        sa.Column("case_id", sa.Text),
        sa.Column("version", sa.Integer),
        sa.Column("assignment_id", sa.Text, sa.ForeignKey("assignments.assignment_id", name="fk_event_assignment")),
        sa.Column("submission_id", sa.Text, sa.ForeignKey("submissions.submission_id", name="fk_event_submission")),
        sa.Column("run_id", sa.Text, sa.ForeignKey("runs.run_id", name="fk_event_run")),
        sa.Column("status", sa.Text, nullable=False),
        sa.Column("topic", sa.Text),
        sa.Column("source", sa.Text),
        sa.Column("tool", sa.Text),
        sa.CheckConstraint("(case_id IS NULL) = (version IS NULL)", name="ck_event_case_version"),
        sa.ForeignKeyConstraint(["case_id", "version"], ["case_versions.case_id", "case_versions.version"],
                                name="fk_event_case_version"),
    )
    op.create_index("uq_run_finished", "learning_events", ["run_id"], unique=True,
                    postgresql_where=sa.text("type = 'run.finished'"))


def downgrade() -> None:
    op.drop_table("learning_events")
    op.drop_table("run_outputs")
    op.drop_table("runs")
    op.drop_column("algorithms", "deployed")
    # 旧版案例仍可能引用这些版本，不能级联删除登记、绑定或 F1 文件。
