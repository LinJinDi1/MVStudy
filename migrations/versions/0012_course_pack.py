"""为自制课程追加六个 v1 绑定目标，不改写已有案例。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB, insert

from mvstudy.domains.experiments.course_catalog import ADDITIONAL_ALGORITHMS

revision = "0012_course_pack"
down_revision = "0011_pending_tool_events"
branch_labels = None
depends_on = None

algorithms = sa.table(
    "algorithms", sa.column("algorithm_id", sa.Text), sa.column("algorithm_version", sa.Text),
    sa.column("name", sa.Text), sa.column("input_schema", JSONB), sa.column("output_schema", JSONB),
    sa.column("timeout_s", sa.Integer), sa.column("deployed", sa.Boolean),
)


def upgrade() -> None:
    conn = op.get_bind()
    for spec in ADDITIONAL_ALGORITHMS:
        row = {key: spec[key] for key in algorithms.c.keys() if key != "deployed"}
        conn.execute(insert(algorithms).values(**row, deployed=False).on_conflict_do_nothing())
        saved = conn.execute(sa.select(algorithms).where(
            algorithms.c.algorithm_id == row["algorithm_id"],
            algorithms.c.algorithm_version == row["algorithm_version"],
        )).mappings().one()
        if any(saved[key] != value for key, value in row.items()):
            raise RuntimeError(f"算法版本已有不同定义，不能覆盖：{row['algorithm_id']}/1")
    # 从 0008 重新升级时，0009 会把保留的行默认置为已部署。
    _take_offline()


def downgrade() -> None:
    # 老案例和运行记录可能仍引用这些版本，只下线，不删除。
    _take_offline()


def _take_offline() -> None:
    keys = [(item["algorithm_id"], item["algorithm_version"]) for item in ADDITIONAL_ALGORITHMS]
    op.get_bind().execute(algorithms.update().where(
        sa.tuple_(algorithms.c.algorithm_id, algorithms.c.algorithm_version).in_(keys)
    ).values(deployed=False))
