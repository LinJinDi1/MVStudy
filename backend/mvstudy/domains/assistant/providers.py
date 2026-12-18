"""正式 G1 工具与各业务入口共用用例、授权和当前请求的身份。"""

import asyncio
from functools import partial
from time import monotonic

from flask import after_this_request, current_app, g

from mvstudy.domains.analytics import AnalyticsError, class_summary
from mvstudy.domains.cases import CatalogError
from mvstudy.domains.experiments import RunError, catalog, enqueue_run, get_run
from mvstudy.domains.knowledge import QuestionError, ask_course
from mvstudy.domains.review import InvalidReviewSource, ReviewNotFound, review_submission
from mvstudy.domains.submissions import SubmissionError

from .events import deliver_pending, failure_kind, limit_wait, stage_event
from .turns import AssistantError

_PROVIDERS = {
    "ask_course": ask_course,
    "run_algorithm": enqueue_run,
    "get_run": lambda session, actor, params: get_run(session, actor, params["run_id"]),
    "review_submission": lambda session, actor, params: review_submission(session, actor, **params),
    "class_summary": lambda session, actor, params: class_summary(session, actor, params["class_id"], params),
}


def _call(tool, actor, params):
    with current_app.extensions["session_factory"]() as session:
        limit_wait(session, g.assistant_deadline)
        if tool == "catalog":
            return catalog(session, actor, params["case_id"], params["version"])
        try:
            result = _PROVIDERS[tool](session, actor, params)
            stage_event(session, tool, actor, params, result)
            session.flush()
            # 取消协程不会中止数据库线程，过期后不能再把任务交给 worker。
            if monotonic() >= g.assistant_deadline:
                raise TimeoutError
            session.commit()
            return result
        except Exception:
            session.rollback()
            limit_wait(session, min(g.assistant_deadline, monotonic() + 1))
            stage_event(session, tool, actor, params, None)
            session.commit()
            raise


def _publish(response):
    # 结果已确定，E1 故障不能把已经受理的任务变成 503。
    try:
        with current_app.extensions["session_factory"]() as session:
            deliver_pending(session, g.assistant_deadline)
    except Exception as error:
        current_app.logger.warning("工具事件待补发 (%s)", failure_kind(error))
    return response


async def _invoke(tool, actor, **params):
    if tool != "catalog":
        after_this_request(_publish)
    try:
        return await asyncio.to_thread(_call, tool, actor, params)
    except ReviewNotFound as error:
        raise AssistantError("not_found", "评审记录不存在。", 404) from error
    except InvalidReviewSource as error:
        raise AssistantError("invalid_source", str(error)) from error
    except (AnalyticsError, CatalogError, QuestionError, RunError, SubmissionError) as error:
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


ASSISTANT_TOOLS = {name: partial(_invoke, name) for name in _PROVIDERS}
RUN_TOOLS = {name: ASSISTANT_TOOLS[name] for name in ("run_algorithm", "get_run")}
