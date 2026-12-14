"""正式 G1 运行工具：与实验页共用 A1–A3 和当前请求的身份。"""

import asyncio
from functools import partial
from time import monotonic

from flask import after_this_request, current_app, g
from sqlalchemy import text

from mvstudy.domains.experiments import RunError, catalog, enqueue_run, get_run

from .events import deliver_pending, stage_event
from .turns import AssistantError


def _call(tool, actor, params):
    with current_app.extensions["session_factory"]() as session:
        remaining_ms = max(1, int((g.assistant_deadline - monotonic()) * 1000))
        session.execute(text("SELECT set_config('statement_timeout', :ms, true)"), {"ms": str(remaining_ms)})
        if tool == "catalog":
            return catalog(session, actor, params["case_id"], params["version"])
        try:
            if tool == "run_algorithm":
                result = enqueue_run(session, actor, params)
            else:
                result = get_run(session, actor, params["run_id"])
            stage_event(session, tool, actor, params, result)
            session.flush()
            # 取消协程不会中止数据库线程，过期后不能再把任务交给 worker。
            if monotonic() >= g.assistant_deadline:
                raise TimeoutError
            session.commit()
            return result
        except Exception:
            session.rollback()
            session.execute(text("SET LOCAL statement_timeout = '1s'"))
            stage_event(session, tool, actor, params, None)
            session.commit()
            raise


def _publish(response):
    # 结果已确定，E1 故障不能把已经受理的任务变成 503。
    try:
        with current_app.extensions["session_factory"]() as session:
            deliver_pending(session)
    except Exception:
        current_app.logger.warning("工具事件待补发。")
    return response


async def _invoke(tool, actor, **params):
    if tool != "catalog":
        after_this_request(_publish)
    try:
        return await asyncio.to_thread(_call, tool, actor, params)
    except RunError as error:
        raise AssistantError(error.code, str(error), error.status) from error


async def run_catalog(actor, params):
    choices = await _invoke("catalog", actor, **params)
    items = choices["items"]
    if not items:
        if choices.get("unavailable"):
            raise AssistantError("service_unavailable", "该案例的算法尚未部署。", 503)
        raise AssistantError("not_found", "该案例版本未绑定算法。", 404)
    return "请选择算法和版本：" + "、".join(
        f"{item['name']}（{item['algorithm_id']}/{item['algorithm_version']}）" for item in items
    )


RUN_TOOLS = {name: partial(_invoke, name) for name in ("run_algorithm", "get_run")}
