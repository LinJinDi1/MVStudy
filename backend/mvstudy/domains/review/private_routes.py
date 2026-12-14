"""Authenticated R1–R3 endpoints. The demo has its own in-memory routes."""
from __future__ import annotations

import re

from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge

from mvstudy.domains.submissions import SubmissionError

from .diff_service import compare_submission, compare_text, is_text_pair
from .saved_reviews import InvalidReviewSource, ReviewNotFound, get_review, review_paste, review_submission
from .routes import _error, _validate_paste

private_review_api = Blueprint("private_review", __name__, url_prefix="/api")
MAX_REVIEW_BYTES = 512 * 1024


@private_review_api.errorhandler(RequestEntityTooLarge)
def _too_large(_error_obj):
    return _error("payload_too_large", "请求内容不能超过512KB。", 413)


def _read_json():
    # Use a separate JSON limit; multipart uploads have their own larger limit.
    if request.content_length is not None and request.content_length > MAX_REVIEW_BYTES:
        raise RequestEntityTooLarge()
    if not request.is_json:
        return None
    raw = request.stream.read(MAX_REVIEW_BYTES + 1)
    if len(raw) > MAX_REVIEW_BYTES:
        raise RequestEntityTooLarge()
    try:
        return current_app.json.loads(raw)
    except ValueError:
        return None


@private_review_api.errorhandler(ReviewNotFound)
def _not_found(_exc):
    return _error("not_found", "评审记录不存在。", 404)


@private_review_api.errorhandler(SubmissionError)
def _submission_error(exc):
    if exc.status == 404:
        return _not_found(exc)
    return _error(exc.code, str(exc), exc.status)


@private_review_api.errorhandler(InvalidReviewSource)
def _invalid_source(exc):
    return _error("invalid_source", str(exc), 400)


def _valid_ids(body):
    return all(isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_-]+", v) for v in body.values())


@private_review_api.post("/reviews")
def create_private_review():
    actor = g.current_actor
    if actor is None:
        return _error("unauthenticated", "请先登录。", 401)
    body = _read_json()
    if not isinstance(body, dict):
        return _error("invalid_json", "请求内容必须是 JSON 对象。", 400)

    with current_app.extensions["session_factory"].begin() as session:
        if set(body) == {"submission_id", "file_id"}:
            if not _valid_ids(body):
                return _error("invalid_source", "请提供有效的提交编号和文件编号。", 400)
            payload = review_submission(session, actor, body["submission_id"], body["file_id"])
        elif body.keys() <= {"source", "language"}:
            parsed, error = _validate_paste(body)
            if error:
                return error
            source, language = parsed
            if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9+.-]*://\S+", source.strip()):
                return _error("invalid_source", "请粘贴代码文本，不能使用文件链接。", 400)
            payload = review_paste(session, actor, source, language)
        else:
            return _error("invalid_source", "请只提交粘贴代码，或只提交作业版本和文件编号。", 400)
        return jsonify(payload), 201


@private_review_api.get("/reviews/<review_id>")
def get_private_review(review_id: str):
    actor = g.current_actor
    if actor is None:
        return _error("unauthenticated", "请先登录。", 401)
    with current_app.extensions["session_factory"]() as session:
        return jsonify(get_review(session, actor, review_id)), 200, {"Cache-Control": "no-store"}


@private_review_api.post("/reviews/diff")
def compare_reviews():
    actor = g.current_actor
    if actor is None:
        return _error("unauthenticated", "请先登录。", 401)
    body = _read_json()
    if not isinstance(body, dict):
        return _error("invalid_json", "请求内容必须是 JSON 对象。", 400)

    ids = {"submission_id", "file_id"}
    if is_text_pair(body):
        payload = compare_text(**body)
    elif set(body) in (ids, ids | {"reference_file_id"}) and _valid_ids(body):
        with current_app.extensions["session_factory"]() as session:
            payload = compare_submission(session, actor, **body)
    else:
        return _error("invalid_diff", "请提供两段文本，或提供提交和文件编号，不能混用。", 400)
    return jsonify(payload), 200, {"Cache-Control": "no-store"}
