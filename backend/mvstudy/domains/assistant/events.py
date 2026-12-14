"""E1 只补发已完成工具的最少元数据，绝不重放工具本身。"""

import logging
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Text, select, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Mapped, Session, mapped_column

from mvstudy.db import Base
from mvstudy.domains.analytics import record_event

log = logging.getLogger(__name__)


class PendingToolEvent(Base):
    __tablename__ = "pending_tool_events"

    event_id: Mapped[str] = mapped_column(Text, primary_key=True)
    payload: Mapped[dict] = mapped_column(JSONB)


def stage_event(session: Session, tool: str, actor: dict, params: dict, result: dict | None) -> None:
    event = {
        "event_id": f"tool.finished:{uuid4().hex}", "type": "tool.finished",
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        "user_id": actor["user_id"], "tool": tool,
        "status": "succeeded" if result is not None else "failed",
        "run_id": result["run_id"] if result is not None else None,
    }
    if result is not None and tool == "run_algorithm":
        event.update({key: params.get(key) for key in ("case_id", "version", "class_id")})
    session.add(PendingToolEvent(event_id=event["event_id"], payload=event))


def deliver_pending(session: Session) -> None:
    pending = select(PendingToolEvent).limit(100).with_for_update(skip_locked=True)
    with session.begin():
        session.execute(text("SET LOCAL statement_timeout = '1s'"))
        for row in session.scalars(pending):
            try:
                with session.begin_nested():
                    record_event(row.payload, session)
                    session.delete(row)
            except OperationalError:
                log.warning("E1 暂不可用，保留待补发事件。")
                break
            except Exception:
                log.warning("工具事件待补发：%s", row.event_id)
