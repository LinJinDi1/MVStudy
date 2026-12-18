"""正式 Q1：按 C1 可见版本读取材料，答案与提问事件共用调用方事务。"""

from datetime import datetime, timezone
from uuid import uuid4

from mvstudy.domains.analytics import record_event
from mvstudy.domains.cases import read_case
from mvstudy.domains.platform import read_bytes, read_file

from .answer_events import make_answer_event
from .models import Material
from .service import answer_question


class QuestionError(Exception):
    def __init__(self, code: str, message: str, status: int):
        super().__init__(message)
        self.code, self.status = code, status


def _materials(session, actor, case_id, version):
    # F1 的内部读取不验权，只能用 C1 本次返回的可见文件编号。
    case = read_case(session, actor, case_id, version)
    for item in case["materials"]:
        kind = item["kind"]
        if kind not in ("lecture", "code", "exercise", "answer", "reference"):
            continue
        try:
            content = read_bytes(session, item["file_id"]).decode("utf-8")
        except (FileNotFoundError, ValueError):
            continue
        yield Material(item["material_id"], case_id, version, kind, item["title"],
                       item["visibility"], content)


def ask_course(session, actor, params):
    if not actor:
        raise QuestionError("unauthenticated", "请先登录。", 401)
    if params.keys() - {"question", "case_id", "version", "class_id", "file_id"}:
        raise QuestionError("invalid_params", "请求包含未知字段。", 400)
    case_id, version = params.get("case_id"), params.get("version")
    if not isinstance(case_id, str) or not case_id.strip() or type(version) is not int or not 1 <= version <= 2**31 - 1:
        raise QuestionError("invalid_params", "请选择案例和版本。", 400)
    class_id = params.get("class_id")
    if "class_id" in params and not any(c["class_id"] == class_id for c in actor["classes"]):
        raise QuestionError("not_found", "班级不存在或不在可读范围。", 404)
    if "file_id" in params:
        file_id = params["file_id"]
        if not isinstance(file_id, str) or not read_file(session, actor, file_id):
            raise QuestionError("not_found", "文件不存在或不可读。", 404)
        raise QuestionError("service_unavailable", "图像讲解尚未接入。", 503)

    result = answer_question(params["question"], _materials(session, actor, case_id, version), actor)
    event = make_answer_event(result, actor, f"question.answered:{uuid4().hex}",
                              class_id=class_id or "", occurred_at=datetime.now(timezone.utc).isoformat())
    record_event({**event, "case_id": case_id, "version": version}, session)
    return result
