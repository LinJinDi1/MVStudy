"""A1–A3 共用一组路由。正式宿主使用 PostgreSQL + F1，独立样例保留内存执行。"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from io import BytesIO

from flask import Blueprint, current_app, g, jsonify, request, send_file

from mvstudy.domains.platform import FileTooLarge, InvalidFile, create_file

from . import executor, jobs, registry, store

experiments_api = Blueprint("experiments", __name__, url_prefix="/api")


@experiments_api.errorhandler(jobs.RunError)
def run_error(error):
    return jsonify({"error": {"code": error.code, "message": str(error)}}), error.status


@experiments_api.before_request
def require_experiment_access():
    if request.method == "OPTIONS":
        return  # 跨域预检不带令牌，交给宿主 CORS；实际请求仍逐次鉴权。
    g.run_sessions = current_app.extensions.get("session_factory")
    actor = getattr(g, "current_actor", None)
    if g.run_sessions is None and current_app.config.get("EXPERIMENTS_DEMO"):
        if not actor:
            try:
                actor = json.loads(request.headers.get("X-Actor", "null"))
            except ValueError:
                actor = None
        if not isinstance(actor, dict) or not actor.get("user_id"):
            raise jobs.RunError("unauthenticated", "请先登录。", 401)
    else:
        jobs.require_access(actor, create=request.method == "POST")
    g.run_actor = actor


def _case_filter():
    case_id = request.args.get("case_id")
    raw = request.args.get("version")
    if case_id is None and raw is None:
        return None, None
    version = request.args.get("version", type=int)
    jobs.validate_case(case_id, version)
    return case_id, version


@experiments_api.get("/algorithms")
def list_algorithms_route():
    case_id, version = _case_filter()
    if g.run_sessions:
        with g.run_sessions() as session:
            return jsonify(jobs.catalog(session, g.run_actor, case_id, version))
    if case_id and not registry.case_version_visible(case_id, version):
        raise jobs.RunError("not_found", "案例版本不可见。", 404)
    return jsonify({"items": registry.list_algorithms(case_id, version)})


@experiments_api.post("/experiments/local-files")
def register_local_upload():
    """旧实验页也能取得新队列认识的 F1 文件号。"""
    file = request.files.get("file")
    if file is None or not file.filename:
        raise jobs.RunError("invalid_file", "缺少上传文件。")
    if file.mimetype not in ("image/png", "image/jpeg"):
        raise jobs.RunError("file_type_not_allowed", "仅支持 PNG/JPEG 图片。", 415)
    limit = current_app.config.get("MAX_FILE_BYTES", 512 * 1024)
    data = file.stream.read(limit + 1)
    if len(data) > limit:
        raise jobs.RunError("payload_too_large", "文件超过大小限制。", 413)
    if g.run_sessions:
        with g.run_sessions() as session:
            try:
                row = create_file(session, g.run_actor, name=file.filename, media_type=file.mimetype, data=data)
            except (FileTooLarge, InvalidFile) as error:
                raise jobs.RunError(error.code, error.message, error.status) from error
            return jsonify({"file_id": row.file_id}), 201

    output_dir = current_app.extensions["experiments_output_dir"]
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, f"in_{store.new_id('upload')}")
    output = open(path, "xb")
    try:
        with output:
            output.write(data)
    except OSError:
        os.remove(path)
        raise
    file_id = store.register_local_file(path, g.run_actor["user_id"], file.mimetype)
    return jsonify({"file_id": file_id}), 201


@experiments_api.post("/runs")
def submit_run():
    body = request.get_json(silent=True)
    if g.run_sessions:
        with g.run_sessions() as session:
            return jsonify(jobs.submit_run(session, g.run_actor, body)), 202

    spec, params = jobs.validate_input(body)
    if spec not in registry.list_algorithms(body["case_id"], body["version"]):
        raise jobs.RunError("not_found", "该案例版本未绑定此算法。", 404)
    actor_id = g.run_actor["user_id"]
    infile = store.get_file(current_app, body["input_file_id"])
    if not infile or infile["owner_id"] != actor_id:
        raise jobs.RunError("not_found", "输入文件不存在。", 404)
    run_id = store.new_id("run")
    run = {
        **body, "run_id": run_id, "owner_id": actor_id, "input_path": infile["path"],
        "params": params, "spec": spec, "status": "queued",
        "created_at": datetime.now(timezone.utc).isoformat(), "started_at": None, "ended_at": None,
        "elapsed_ms": None, "outputs": [], "error": None,
    }
    store.create_run(current_app, run)
    executor.execute(current_app._get_current_object(), run_id)
    return jsonify({"run_id": run_id, "status": "queued"}), 202


def _local_run(run_id):
    run = store.get_run(current_app, run_id)
    if run is None or run["owner_id"] != g.run_actor["user_id"]:
        raise jobs.RunError("not_found", "运行记录不存在。", 404)
    return run


def _public_run(run):
    return {k: run[k] for k in ("run_id", "status", "outputs", "elapsed_ms", "error")}


@experiments_api.get("/runs/<run_id>")
def get_run_route(run_id):
    if g.run_sessions:
        with g.run_sessions() as session:
            return jsonify(jobs.get_run(session, g.run_actor, run_id))
    return jsonify(_public_run(_local_run(run_id)))


@experiments_api.get("/runs")
def list_runs_route():
    case_id, version = _case_filter()
    if g.run_sessions:
        with g.run_sessions() as session:
            items = jobs.list_runs(session, g.run_actor, case_id, version)
    else:
        items = [_public_run(r) for r in store.list_runs(current_app, g.run_actor["user_id"])
                 if not case_id or (r["case_id"], r["version"]) == (case_id, version)]
    return jsonify({"items": items, "total": len(items)})


@experiments_api.get("/runs/<run_id>/outputs/<file_id>")
def download_output(run_id, file_id):
    if g.run_sessions:
        with g.run_sessions() as session:
            data = jobs.read_output(session, g.run_actor, run_id, file_id)
        return send_file(BytesIO(data), mimetype="image/png", download_name=f"{run_id}.png")
    run = _local_run(run_id)
    if not any(item["file_id"] == file_id for item in run.get("outputs", [])):
        raise jobs.RunError("not_found", "产物不存在。", 404)
    f = store.get_file(current_app, file_id)
    if f is None or f["owner_id"] != g.run_actor["user_id"] or not os.path.isfile(f["path"]):
        raise jobs.RunError("not_found", "产物已失效。", 404)
    return send_file(f["path"], mimetype=f["media_type"])
