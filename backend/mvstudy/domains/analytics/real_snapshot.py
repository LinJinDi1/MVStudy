"""工单 26：从真实业务表读取班级快照，供 E2/E3 使用。

与 ``fake_snapshot`` 返回完全相同的六字段结构，因此 ``metrics.py`` 的统计
口径与 ``routes.py`` 的权限/区间校验都不用改。造假数据只为了联调，真数据
接入就是把 ``load_snapshot`` 的数据来源从字典换成下面这组 SQL 查询。

设计要点：
- 只用 class_id + 发布区间定位"所选任务"，再由任务关联提交、成绩，
  由班级直接关联运行和事件；凡是拿不到 class_id 的记录都不进入快照，
  避免把个人学习记录或其他班级的数据算进来。
- 时间过滤放在 Python 层（用 metrics._parse 统一解析），不写进 SQL：
  PostgreSQL 的 timestamptz 与 SQLite 的 naive datetime 行为不同，
  统一到 Python 才能保证口径在真库和测试库上一致、可复算。
- 未知班级返回 None（路由据此回 404）；存在的空班级返回空列表（200）。
- 不导入任何其他业务域的模型，只用原生 SQL 按表名读取，遵守跨域导入约束。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

from .metrics import SHANGHAI, _in_range, _parse


def _class_exists(session: Session, class_id: str) -> bool:
    row = session.execute(
        text("SELECT 1 FROM classes WHERE class_id = :cid"), {"cid": class_id}
    ).first()
    return row is not None


def _assignment_ids(session: Session, class_id: str, start: datetime, end: datetime) -> list[str]:
    """所选任务：本班 + 发布时间落在 [start, end)。"""
    rows = session.execute(
        text(
            "SELECT assignment_id, published_at FROM assignments "
            "WHERE class_id = :cid"
        ),
        {"cid": class_id},
    ).mappings()
    return [
        row["assignment_id"]
        for row in rows
        if row["published_at"] is not None
        and _in_range(row["published_at"], start, end)
    ]


def _recipients(session: Session, assignment_ids: list[str], start: datetime, end: datetime) -> list[dict[str, Any]]:
    if not assignment_ids:
        return []
    rows = session.execute(
        text(
            "SELECT r.student_id, r.assignment_id, a.published_at "
            "FROM assignment_recipients r "
            "JOIN assignments a ON a.assignment_id = r.assignment_id"
        ),
    ).mappings()
    wanted = set(assignment_ids)
    return [
        {
            "student_id": row["student_id"],
            "assignment_id": row["assignment_id"],
            "published_at": _parse(row["published_at"]).isoformat(),
        }
        for row in rows
        if row["assignment_id"] in wanted
        and _in_range(row["published_at"], start, end)
    ]


def _submissions(session: Session, assignment_ids: list[str]) -> list[dict[str, Any]]:
    if not assignment_ids:
        return []
    rows = session.execute(
        text(
            "SELECT submission_id, student_id, assignment_id, revision, submitted_at "
            "FROM submissions"
        ),
    ).mappings()
    wanted = set(assignment_ids)
    return [
        {
            "submission_id": row["submission_id"],
            "student_id": row["student_id"],
            "assignment_id": row["assignment_id"],
            "revision": row["revision"],
            "submitted_at": _parse(row["submitted_at"]).isoformat(),
        }
        for row in rows
        if row["assignment_id"] in wanted
    ]


def _runs(session: Session, class_id: str, start: datetime, end: datetime) -> list[dict[str, Any]]:
    """运行按结束时间入区间；排队/运行中 ended_at 为空，不计入分母。"""
    rows = session.execute(
        text("SELECT status, ended_at FROM runs WHERE class_id = :cid"),
        {"cid": class_id},
    ).mappings()
    return [
        {"status": row["status"]}
        for row in rows
        if row["ended_at"] is not None and _in_range(row["ended_at"], start, end)
    ]


def _events(session: Session, class_id: str, start: datetime, end: datetime) -> list[dict[str, Any]]:
    """高频知识点只数 5 号的 question.answered；E1 已按 event_id 去重。"""
    rows = session.execute(
        text(
            "SELECT type, topic, occurred_at FROM learning_events "
            "WHERE class_id = :cid AND type = 'question.answered'"
        ),
        {"cid": class_id},
    ).mappings()
    return [
        {"type": row["type"], "topic": row["topic"]}
        for row in rows
        if row["occurred_at"] is not None and _in_range(row["occurred_at"], start, end)
    ]


def _grades(session: Session, submission_ids: set[str]) -> list[dict[str, Any]]:
    if not submission_ids:
        return []
    rows = session.execute(
        text("SELECT submission_id, score FROM grades"),
    ).mappings()
    return [
        {"submission_id": row["submission_id"], "score": float(row["score"])}
        for row in rows
        if row["submission_id"] in submission_ids and row["score"] is not None
    ]


def load_snapshot(
    class_id: str,
    session: Session,
    start: datetime,
    end: datetime,
) -> dict[str, Any] | None:
    """读取授权班级的真实快照；未知班级返回 None，存在的空班级返回空数据。"""
    if not _class_exists(session, class_id):
        return None

    assignment_ids = _assignment_ids(session, class_id, start, end)
    recipients = _recipients(session, assignment_ids, start, end)
    submissions = _submissions(session, assignment_ids)
    grades = _grades(session, {row["submission_id"] for row in submissions})

    return {
        "as_of": datetime.now(SHANGHAI).isoformat(),
        "recipients": recipients,
        "submissions": submissions,
        "runs": _runs(session, class_id, start, end),
        "events": _events(session, class_id, start, end),
        "grades": grades,
    }
