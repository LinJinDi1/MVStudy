"""仅无库演示宿主使用的样例执行器；正式运行由 worker 领取。"""
from __future__ import annotations

import os
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from flask import Flask

from . import events, store
from .operator import ENTRYPOINTS

_POOL = ThreadPoolExecutor(max_workers=4, thread_name_prefix="exp-run")


def _iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def execute(app: Flask, run_id: str) -> None:
    """提交一个运行到后台执行单元，完成后原子更新终态与产物。"""
    _POOL.submit(_run, app, run_id)


def _run(app: Flask, run_id: str) -> None:
    run = store.get_run(app, run_id)
    if not run:
        return
    started = store.now()
    store.update_run(app, run_id, status="running", started_at=_iso())
    spec = run["spec"]
    output_dir = app.extensions.get("experiments_output_dir") or tempfile.gettempdir()
    output_path = os.path.join(output_dir, f"{run_id}.png")
    try:
        entry = ENTRYPOINTS[spec["entry"]]
        info = entry(run["input_path"], run["params"], output_path)
        file_id = store.new_id("file")
        with store._lock(app):
            store._files(app)[file_id] = {
                "file_id": file_id, "owner_id": run["owner_id"],
                "path": output_path, "media_type": "image/png",
            }
        elapsed_ms = int((store.now() - started) * 1000)
        store.update_run(
            app, run_id, status="succeeded", ended_at=_iso(),
            elapsed_ms=elapsed_ms,
            outputs=[{"file_id": file_id, "label": "边缘图"}],
            error=None, detail=info,
        )
    except Exception as exc:
        elapsed_ms = int((store.now() - started) * 1000)
        store.update_run(
            app, run_id, status="failed", ended_at=_iso(),
            elapsed_ms=elapsed_ms, outputs=[],
            error={"code": "algorithm_error", "message": str(exc)[:300] or "算法执行失败。"},
        )
    events.emit_run_finished(store.get_run(app, run_id))
