"""工单 26 集成测试：E2/E3 从真实业务表读数，而不是假快照。

用 SQLite 内存库 + 真实的 SQLAlchemy Session 走完整 HTTP 请求，验证：
- 完成率按应交名单去重、重交只算一次；
- 运行成功率只算结束时间落在区间的终态运行；
- 高频知识点只数 5 号 question.answered 事件，且按 event_id 去重；
- 切班级/切区间重算、未知班级 404、空班级无分母显示 null；
- 学生与跨班访问被拒；周报带 as_of 且指标可复算。

注意：本项目生产库是 PostgreSQL，其中 roles.permissions 用了 ARRAY 类型，
SQLite 无法 create_all 全表，故这里只手动建本测试需要的六张表（SQL 与
real_snapshot 完全一致），这也是仓库其他域用隔离/ mock 测试的同类做法。
"""
from __future__ import annotations

import json
import unittest
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from .routes import create_analytics_demo

SH = timezone(timedelta(hours=8))
FROM = "2026-11-16T00:00:00+08:00"
TO = "2026-11-23T00:00:00+08:00"
# 区间外的时间，用于验证过滤
OUTSIDE = "2026-12-01T10:00:00+08:00"

TEACHER_C1 = {"user_id": "t1", "role_id": "teacher", "permissions": ["analytics.read"],
              "classes": [{"class_id": "c1", "relation": "teacher"}]}
ADMIN_FULL = {"user_id": "a1", "role_id": "admin", "permissions": ["analytics.read"]}
STUDENT = {"user_id": "u1", "role_id": "student", "permissions": [],
           "classes": [{"class_id": "c1", "relation": "student"}]}

DDL = (
    "CREATE TABLE classes (class_id TEXT PRIMARY KEY, name TEXT)",
    "CREATE TABLE assignments (assignment_id TEXT PRIMARY KEY, teacher_id TEXT, "
    "class_id TEXT, case_id TEXT, version INT, kind TEXT, title TEXT, "
    "instructions TEXT, due_at TEXT, published_at TEXT)",
    "CREATE TABLE assignment_recipients (assignment_id TEXT, student_id TEXT)",
    "CREATE TABLE submissions (submission_id TEXT PRIMARY KEY, assignment_id TEXT, "
    "student_id TEXT, revision INT, submitted_at TEXT)",
    "CREATE TABLE runs (run_id TEXT PRIMARY KEY, class_id TEXT, status TEXT, ended_at TEXT)",
    "CREATE TABLE learning_events (event_id TEXT PRIMARY KEY, type TEXT, occurred_at TEXT, "
    "user_id TEXT, class_id TEXT, case_id TEXT, version INT, assignment_id TEXT, "
    "submission_id TEXT, run_id TEXT, status TEXT, topic TEXT, source TEXT, tool TEXT)",
    "CREATE TABLE grades (submission_id TEXT PRIMARY KEY, score REAL)",
)


def iso(day: int) -> str:
    return datetime(2026, 11, day, 10, 0, tzinfo=SH).isoformat()


def head(actor: dict) -> dict[str, str]:
    return {"X-Actor": json.dumps(actor, ensure_ascii=False)}


class RealSnapshotIntegrationTest(unittest.TestCase):
    def setUp(self):
        # StaticPool 让所有连接共享同一个内存库，否则每次 factory() 都拿到空的新库
        engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.session_factory = sessionmaker(bind=engine)
        session = self.session_factory()
        for stmt in DDL:
            session.execute(text(stmt))
        self._seed(session)
        session.close()
        self.client = create_analytics_demo(session_factory=self.session_factory).test_client()

    def _seed(self, session):
        # 两个班：c1 有完整数据，c2 只有 1 个名额，c3 不存在
        session.execute(text(
            "INSERT INTO classes (class_id, name) VALUES ('c1','一班'),('c2','二班')"
        ))
        # c1 的作业 a1 在区间内发布；a2 在区间外发布（应被排除）
        session.execute(text(
            "INSERT INTO assignments VALUES "
            "('a1','t1','c1','case',1,'experiment','A','x',:p,:p),"
            "('a2','t1','c1','case',1,'experiment','B','x',:o,:o),"
            "('a3','t1','c2','case',1,'experiment','C','x',:p,:p)"
        ), {"p": iso(16), "o": OUTSIDE})
        # a1 应交 4 人；a2 也在区间外发布但其名单存在（验证不会被算进来）
        session.execute(text(
            "INSERT INTO assignment_recipients VALUES "
            "('a1','u1'),('a1','u2'),('a1','u3'),('a1','u4'),('a2','u1'),('a3','v1')"
        ))
        # u1 交两次（重交只算一次）、u2 交一次 -> c1 完成率 2/4
        # u3 在区间外提交（不应计入分子）
        session.execute(text(
            "INSERT INTO submissions VALUES "
            "('s1','a1','u1',1,:d18),('s2','a1','u1',2,:d19),"
            "('s3','a1','u2',1,:d20),('s4','a1','u3',1,:outside),"
            "('s5','a2','u1',1,:d20),('s6','a3','v1',1,:d20)"
        ), {"d18": iso(18), "d19": iso(19), "d20": iso(20), "outside": OUTSIDE})
        # c1 运行：区间内 2 成功 1 失败 + 1 排队(无 ended_at) + 1 区间外成功
        # -> 运行成功率 2/3，排队和区间外都不计分母
        session.execute(text(
            "INSERT INTO runs VALUES "
            "('r1','c1','succeeded',:d18),('r2','c1','succeeded',:d19),"
            "('r3','c1','failed',:d20),('r4','c1','queued',NULL),"
            "('r5','c1','succeeded',:outside),('r6','c2','succeeded',:d18)"
        ), {"d18": iso(18), "d19": iso(19), "d20": iso(20), "outside": OUTSIDE})
        # 问答事件：阈值 x2、边缘检测 x1；一条区间外、一条 6 号 tool.finished（不应计入）。
        # learning_events 的 event_id 是主键，天然去重；E1 写入层幂等由 15 号测试覆盖，
        # 这里只验证查询层按 type/class/区间过滤。
        session.execute(text(
            "INSERT INTO learning_events "
            "(event_id,type,occurred_at,user_id,class_id,status,topic) VALUES "
            "('e1','question.answered',:d18,'u1','c1','answered','阈值'),"
            "('e2','question.answered',:d19,'u2','c1','answered','阈值'),"
            "('e3','question.answered',:d20,'u3','c1','answered','边缘检测'),"
            "('e4','question.answered',:outside,'u1','c1','answered','过期知识点'),"
            "('e5','tool.finished',:d18,'u1','c1','succeeded','阈值')"
        ), {"d18": iso(18), "d19": iso(19), "d20": iso(20), "outside": OUTSIDE})
        # 成绩：最新提交 s2=95、s3=75；s1 是旧版不计；s5 属区间外任务不计
        session.execute(text(
            "INSERT INTO grades VALUES ('s2',95),('s3',75),('s1',10),('s5',100)"
        ))
        session.commit()

    def e2(self, class_id="c1", actor=TEACHER_C1, query=None):
        params = {"from": FROM, "to": TO} if query is None else query
        return self.client.get(
            f"/api/classes/{class_id}/analytics",
            query_string=params, headers=head(actor),
        )

    def test_e2_reads_real_tables_with_all_metrics(self):
        resp = self.e2()
        self.assertEqual(resp.status_code, 200)
        d = resp.json
        self.assertEqual(d["assigned_pairs"], 4)       # 4 名额（区间外任务被排除）
        self.assertEqual(d["submitted_pairs"], 2)      # u1 重交只算一次 + u2
        self.assertEqual(d["completion_rate"], 0.5)
        self.assertAlmostEqual(d["run_success_rate"], 2 / 3)  # 排队/区间外不计
        self.assertEqual(d["top_topics"], [
            {"topic": "阈值", "count": 2},
            {"topic": "边缘检测", "count": 1},
        ])  # 只数 5 号事件；E1 去重；区间外和 tool.finished 不计
        self.assertEqual(d["scores"], [
            {"band": "<60", "count": 0},
            {"band": "60–<80", "count": 1},   # 75
            {"band": "80–<90", "count": 0},
            {"band": "90–100", "count": 1},   # 95
        ])
        self.assertTrue(d["as_of"])

    def test_switch_class_and_empty_denominator(self):
        c2 = self.e2("c2", actor=ADMIN_FULL).json
        self.assertEqual(c2["assigned_pairs"], 1)
        self.assertEqual(c2["submitted_pairs"], 1)
        self.assertEqual(c2["completion_rate"], 1.0)
        self.assertEqual(c2["run_success_rate"], 1.0)  # 只算 c2 的 r6，不串到 c1
        # 未知班级 404；无任务的区间 -> 无分母显示 null
        self.assertEqual(self.e2("c999", actor=ADMIN_FULL).status_code, 404)
        empty_range = self.e2(query={"from": "2027-01-01T00:00:00+08:00",
                                     "to": "2027-01-08T00:00:00+08:00"})
        self.assertEqual(empty_range.status_code, 200)
        self.assertEqual(empty_range.json["assigned_pairs"], 0)
        self.assertIsNone(empty_range.json["completion_rate"])
        self.assertEqual(empty_range.json["top_topics"], [])

    def test_permission_boundaries_on_real_data(self):
        self.assertEqual(self.e2(actor=STUDENT).status_code, 403)
        self.assertEqual(self.e2("c2", actor=TEACHER_C1).status_code, 404)
        self.assertEqual(self.e2("c1", actor={"user_id": "x", "role_id": "admin", "permissions": []}).status_code, 403)
        self.assertEqual(self.e2("c1", actor={}).status_code, 401)
        self.assertEqual(self.e2("c1", actor=ADMIN_FULL).status_code, 200)

    def test_e3_weekly_report_recomputable_from_real_data(self):
        resp = self.client.post(
            "/api/classes/c1/weekly-report",
            json={"from": FROM, "to": TO}, headers=head(TEACHER_C1),
        )
        self.assertEqual(resp.status_code, 200)
        report = resp.json
        self.assertEqual(report["from"], FROM)
        self.assertEqual(report["to"], TO)
        self.assertEqual(report["summary"], "4 个应交名额中已有 2 个提交。")
        self.assertEqual(report["metrics"]["completion_rate"], 0.5)
        self.assertEqual(report["as_of"], report["metrics"]["as_of"])
        self.assertTrue(report["suggestions"])


if __name__ == "__main__":
    unittest.main()
