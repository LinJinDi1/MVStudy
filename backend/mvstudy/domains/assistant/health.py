"""H1：匿名只查 Web 存活，运维详情读取正式调度器状态。"""

from flask import Blueprint, current_app, g
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from mvstudy.domains.experiments import runner_online

from .events import PendingToolEvent, failure_kind

health_api = Blueprint("health", __name__, url_prefix="/api")


@health_api.get("/health")
def live():
    return {"status": "ok"}


@health_api.errorhandler(SQLAlchemyError)
def unavailable(error):
    current_app.logger.warning("健康检查未就绪 (%s)", failure_kind(error))
    return {"status": "down", "error": {"code": "service_unavailable", "message": "服务尚未就绪。"}}, 503


@health_api.get("/admin/health")
def details():
    actor = g.current_actor
    if not actor:
        return {"error": {"code": "unauthenticated", "message": "请先登录。"}}, 401
    if actor["role_id"] != "admin" or "admin.health" not in actor["permissions"]:
        return {"error": {"code": "forbidden", "message": "需要运维权限。"}}, 403
    with current_app.extensions["session_factory"]() as session:
        session.execute(text("SET LOCAL statement_timeout = '1s'"))
        # 身份表可用不代表助教所需的迁移已完成。
        session.execute(select(PendingToolEvent.event_id).limit(1))
        try:
            online = runner_online(session)
        except Exception as error:
            current_app.logger.warning("调度器探测失败 (%s)", failure_kind(error))
            online = False
    return {
        "status": "ok" if online else "degraded",
        "services": [
            {"name": "database", "status": "ok"},
            {"name": "runner", "status": "ok" if online else "down"},
        ],
    }
