"""R3: local, read-only comparison. Never store source or diff text."""
from difflib import unified_diff

from sqlalchemy.orm import Session

from mvstudy.domains.cases import CatalogError, read_case
from mvstudy.domains.platform import read_bytes
from mvstudy.domains.submissions import get_submission, read_submission_text
from mvstudy.domains.teaching import TeachingError, get_assignment

from .saved_reviews import ReviewNotFound, _require_teacher

DETAIL_LIMIT = 1000
MAX_REFERENCE_BYTES = 512 * 1024


def compare_text(before: str, after: str, *, names=("提交前", "提交后")) -> dict:
    lines = unified_diff(before.splitlines(), after.splitlines(), *names, lineterm="")
    detail = []
    added = removed = 0
    truncated = False
    for index, line in enumerate(lines):
        if index >= 2:  # Only the first two records are filename headers.
            if line.startswith("+"):
                added += 1
            elif line.startswith("-"):
                removed += 1
        if index < DETAIL_LIMIT:
            detail.append(line)
        else:
            truncated = True
    return {
        "status": "completed", "added": added, "removed": removed,
        "summary": f"共 {added} 行新增，{removed} 行删除。", "diff": detail, "truncated": truncated,
    }


def is_text_pair(body: dict) -> bool:
    return set(body) == {"before", "after"} and all(isinstance(value, str) for value in body.values())


def _reference_text(session: Session, actor: dict, assignment: dict, reference_id: str) -> str:
    if assignment.get("reference_file_id") != reference_id:
        raise ReviewNotFound
    # C1 filters materials by the current actor's visibility on this exact version.
    case = read_case(session, actor, assignment["case_id"], assignment["version"])
    if not any(item["kind"] == "reference" and item["file_id"] == reference_id for item in case["materials"]):
        raise ReviewNotFound
    try:
        data = read_bytes(session, reference_id)
        if len(data) > MAX_REFERENCE_BYTES or b"\0" in data:
            raise ReviewNotFound
        return data.decode("utf-8-sig")
    except (FileNotFoundError, ValueError) as exc:
        raise ReviewNotFound from exc


def compare_submission(session: Session, actor: dict, submission_id: str, file_id: str,
                       reference_file_id: str | None = None) -> dict:
    _require_teacher(actor)
    submission = get_submission(session, actor, submission_id)
    snapshot = read_submission_text(session, actor, submission_id, file_id)
    if reference_file_id is None:
        return {
            "status": "no_reference", "added": None, "removed": None,
            "summary": "未指定参考文件，无法比较。", "diff": [], "truncated": False,
        }
    try:
        assignment = get_assignment(session, actor, submission["assignment_id"])
        reference = _reference_text(session, actor, assignment, reference_file_id)
    except (TeachingError, CatalogError) as exc:
        if exc.status in (403, 404):
            raise ReviewNotFound from exc
        raise
    return compare_text(reference, snapshot["source"].removeprefix("\ufeff"), names=("参考实现", snapshot["name"]))
