"""Q1 的 HTTP 面：POST /api/questions。"""
from flask import Blueprint, current_app, g, jsonify, request

from mvstudy.domains.cases import CatalogError

from .course import QuestionError, ask_course
from .service import answer_question

knowledge_api = Blueprint("knowledge", __name__, url_prefix="/api")


@knowledge_api.post("/questions")
def post_question():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": {"code": "invalid_json", "message": "请求内容必须是 JSON 对象。"}}), 400

    question = body.get("question")
    if not isinstance(question, str) or not question.strip():
        return jsonify({"error": {"code": "empty_question", "message": "question 不能为空。"}}), 400

    factory = current_app.extensions.get("session_factory")
    if factory is None:
        materials = current_app.extensions.get("knowledge_materials", [])
        actor = current_app.extensions.get("knowledge_actor", {"role_id": "student"})
        return jsonify(answer_question(question, materials, actor))
    try:
        with factory.begin() as session:
            return jsonify(ask_course(session, g.current_actor, body))
    except (CatalogError, QuestionError) as error:
        return jsonify({"error": {"code": error.code, "message": str(error)}}), error.status
