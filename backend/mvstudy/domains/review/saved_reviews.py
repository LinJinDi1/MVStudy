"""Authenticated reviews. The caller owns the database transaction."""
import re
from datetime import timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from mvstudy.domains.submissions import get_submission, read_submission_text

from .records import ReviewRecord
from .review_service import review_payload, review_source, rule_version_for


class ReviewNotFound(Exception):
    """Do not distinguish a private resource from a missing one."""


class InvalidReviewSource(ValueError):
    """The selected attachment has no reviewable text."""


def valid_ids(*values):
    return all(isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_-]+", v) for v in values)


def _require_teacher(actor: dict) -> None:
    # S2/S3 also allow students to access their own files. Reviews are teacher-only.
    if actor["role_id"] != "teacher" or "grade.write" not in actor["permissions"]:
        raise ReviewNotFound


def _response(record: ReviewRecord):
    return {
        **review_payload(record.review_id, record.submission_id, record.language, record.rule_version,
                          record.findings, record.created_at.astimezone(timezone.utc)),
        "file_id": record.file_id,
    }


def _save(session: Session, actor: dict, source: str, language: str, *,
          submission_id: str | None = None, file_id: str | None = None,
          filename: str | None = None) -> dict:
    findings = review_source(source, language)
    if filename is not None:
        for finding in findings:
            finding["file"] = filename
    record = ReviewRecord(
        review_id=str(uuid4()), creator_id=actor["user_id"],
        mode="submission" if submission_id is not None else "paste",
        submission_id=submission_id, file_id=file_id, language=language,
        rule_version=rule_version_for(language), status="completed", findings=findings,
    )
    session.add(record)
    session.flush()
    return _response(record)


def review_paste(session: Session, actor: dict, source: str, language: str) -> dict:
    return _save(session, actor, source, language)


def review_submission(session: Session, actor: dict, submission_id: str, file_id: str) -> dict:
    if not valid_ids(submission_id, file_id):
        raise InvalidReviewSource("请提供有效的提交编号和文件编号。")
    _require_teacher(actor)
    snapshot = read_submission_text(session, actor, submission_id, file_id)
    if not snapshot["source"].strip():
        raise InvalidReviewSource("作业文件为空，请选择有代码的文件。")
    return _save(session, actor, snapshot["source"], snapshot["language"],
                 submission_id=submission_id, file_id=file_id, filename=snapshot["name"])


def get_review(session: Session, actor: dict, review_id: str) -> dict:
    record = session.get(ReviewRecord, review_id)
    if record is None:
        raise ReviewNotFound
    if record.mode == "paste":
        if record.creator_id != actor["user_id"]:
            raise ReviewNotFound
    else:
        _require_teacher(actor)
        # S2 rechecks access to the original version without reading source bytes.
        submission = get_submission(session, actor, record.submission_id)
        if not any(file["file_id"] == record.file_id for file in submission["files"]):
            raise ReviewNotFound
    return _response(record)
