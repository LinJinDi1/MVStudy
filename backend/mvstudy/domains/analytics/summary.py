"""E2、E3 和 G1 共用的班级授权、时间区间和统计快照。"""

from collections.abc import Mapping
from datetime import datetime

from sqlalchemy.orm import Session

from .fake_snapshot import load_snapshot as load_demo_snapshot
from .metrics import build_analytics


class AnalyticsError(Exception):
    def __init__(self, code: str, message: str, status: int):
        super().__init__(message)
        self.code, self.status = code, status


def _authorize(actor: dict | None, class_id: str) -> None:
    if not actor or not actor.get("user_id"):
        raise AnalyticsError("unauthenticated", "请先登录。", 401)
    role = actor.get("role_id")
    if role == "student":
        raise AnalyticsError("forbidden", "学生无权查看班级学情。", 403)
    if "analytics.read" not in (actor.get("permissions") or []):
        raise AnalyticsError("forbidden", "缺少学情读取权限。", 403)
    if role == "admin":
        return
    if role == "teacher":
        classes = actor.get("classes") or []
        if any(c.get("class_id") == class_id and c.get("relation") == "teacher"
               for c in classes if isinstance(c, dict)):
            return
        raise AnalyticsError("not_found", "班级不存在或不在可读范围。", 404)
    raise AnalyticsError("forbidden", "当前角色无权查看班级学情。", 403)


def _parse_range(source):
    if not isinstance(source, Mapping):
        raise AnalyticsError("invalid_range", "请求内容必须是 JSON 对象。", 400)
    try:
        start = datetime.fromisoformat(source["from"])
        end = datetime.fromisoformat(source["to"])
        if start.tzinfo and end.tzinfo and start < end:
            return start, end
    except (ValueError, TypeError, KeyError):
        pass
    raise AnalyticsError("invalid_range", "from/to 必填、需带时区且 from 早于 to。", 400)


def class_summary(session: Session | None, actor: dict | None, class_id: str, period) -> dict:
    _authorize(actor, class_id)
    start, end = _parse_range(period)
    if session is None:
        snap = load_demo_snapshot(class_id)
    else:
        # 数据提供方也要引用 E1，避免在导入事件接口时初始化所有业务域。
        from .real_snapshot import load_snapshot

        snap = load_snapshot(class_id, session, start, end)
    if snap is None:
        raise AnalyticsError("not_found", "班级不存在。", 404)
    return build_analytics(class_id=class_id, start=start, end=end, **snap)
