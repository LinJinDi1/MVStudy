"""E2/E3 HTTP 入口。正式宿主只信任 U2；独立演示允许 X-Actor。"""
from __future__ import annotations

import json
from contextlib import nullcontext
from typing import Any

from flask import Blueprint, Flask, current_app, g, jsonify, request

from .metrics import build_weekly_report
from .summary import AnalyticsError, class_summary

analytics_api = Blueprint("analytics", __name__, url_prefix="/api")


@analytics_api.errorhandler(AnalyticsError)
def _error(error):
    return jsonify({"error": {"code": error.code, "message": str(error)}}), error.status


def _actor() -> dict[str, Any] | None:
    if hasattr(g, "current_actor"):
        return g.current_actor
    raw = request.headers.get("X-Actor")
    if raw:
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else None
        except (ValueError, TypeError):
            return None
    return None


def _metrics_for(class_id: str, period) -> dict:
    factory = current_app.extensions.get("session_factory")
    with (factory() if factory else nullcontext()) as session:
        return class_summary(session, _actor(), class_id, period)


@analytics_api.get("/classes/<class_id>/analytics")
def class_analytics(class_id: str):
    return jsonify(_metrics_for(class_id, request.args))


@analytics_api.post("/classes/<class_id>/weekly-report")
def weekly_report(class_id: str):
    body: Any = request.get_json(silent=True)
    report = build_weekly_report(_metrics_for(class_id, body))
    report["from"] = body["from"]
    report["to"] = body["to"]
    return jsonify(report)


def create_analytics_demo(session_factory=None) -> Flask:
    """本地联调/测试最小宿主；正式 host 注册 analytics_api 即可。

    传入 session_factory 时 E2/E3 改读真实业务表（工单 26 集成测试用），
    不传则沿用假快照。
    """
    app = Flask(__name__)
    if session_factory is not None:
        app.extensions["session_factory"] = session_factory
    app.register_blueprint(analytics_api)
    return app
