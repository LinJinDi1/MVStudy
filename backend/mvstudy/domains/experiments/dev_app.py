"""不连接数据库的 edge/1 演示宿主，正式应用使用 mvstudy.app:create_app。"""
from __future__ import annotations

import tempfile

from flask import Flask

from .routes import experiments_api


def create_experiments_app() -> Flask:
    app = Flask(__name__)
    app.config["EXPERIMENTS_DEMO"] = True  # 只在本测试宿主允许 X-Actor 身份兜底
    app.extensions["experiments_output_dir"] = tempfile.gettempdir()
    app.register_blueprint(experiments_api)
    return app
