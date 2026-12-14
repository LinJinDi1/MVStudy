"""终态行即待发清单。E1 确认和已送达标记在同一事务提交。"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from mvstudy.domains.analytics import record_event

from .models import Run

log = logging.getLogger(__name__)
_publisher: Callable[[dict], None] | None = None


def build_run_finished(run: dict) -> dict:
    return {
        "event_id": f"run.finished:{run['run_id']}",
        "type": "run.finished",
        "occurred_at": run.get("ended_at") or datetime.now(timezone.utc).isoformat(),
        "user_id": run["owner_id"],
        "class_id": run.get("class_id"),
        "case_id": run.get("case_id"),
        "version": run.get("version"),
        "run_id": run["run_id"],
        "status": run["status"],
    }


def deliver_pending(session: Session) -> None:
    pending = select(Run).where(
        Run.status.in_(("succeeded", "failed")), ~Run.event_delivered,
    ).order_by(Run.ended_at)
    with session.begin():
        for row in session.scalars(pending):
            event = build_run_finished({
                "run_id": row.run_id, "status": row.status, "owner_id": row.owner_id,
                "case_id": row.case_id, "version": row.version, "class_id": row.class_id,
                "ended_at": row.ended_at.isoformat(),
            })
            try:
                with session.begin_nested():
                    record_event(event, session)
                    row.event_delivered = True
            except Exception:
                log.exception("终态事件待补发：%s", event["event_id"])


def set_publisher(fn: Callable[[dict], None] | None) -> None:
    """无数据库演示宿主的回调。"""
    global _publisher
    _publisher = fn


def emit_run_finished(run: dict) -> dict:
    event = build_run_finished(run)
    if _publisher is not None:
        _publisher(event)
    return event
