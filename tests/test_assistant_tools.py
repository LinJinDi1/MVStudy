"""G1 through the formal host, with a private PostgreSQL schema and file volume."""

import json
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from threading import Thread

import pytest
from alembic import command
from PIL import Image
from sqlalchemy import text

from mvstudy.app import create_app
from mvstudy.domains.cases.seed import seed as seed_case
from mvstudy.domains.platform.seed import seed
from test_experiment_runs import login, png, private_database, publish, upload

TURNS = "/api/assistant/turns"
PERIOD = {"from": "2020-01-01T00:00:00Z", "to": "2099-01-01T00:00:00Z"}


@pytest.fixture
def app(tmp_path_factory):
    with private_database(tmp_path_factory) as config:
        command.upgrade(config, "head")
        instance = create_app({"TESTING": True, "ASSISTANT_API_KEY": ""})
        try:
            with instance.app_context(), instance.extensions["session_factory"]() as session:
                seed(session)
                instance.config["CASE_ID"] = seed_case(session)
            yield instance
        finally:
            instance.extensions["engine"].dispose()


@pytest.fixture
def accounts(app):
    return {name: login(app.test_client(), name) for name in ("t01", "t02", "s01", "a01")}


@pytest.fixture
def submission(app, accounts):
    client = app.test_client()
    assignment = client.post("/api/assignments", headers=accounts["t01"], json={
        "class_id": "c1", "case_id": app.config["CASE_ID"], "version": 1, "kind": "experiment",
        "title": "边缘实验", "instructions": "上传源码",
        "due_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
    })
    assert assignment.status_code == 201, assignment.json
    student = accounts["s01"]
    file_id = upload(client, student, b"# private_marker\nprint(threshold)\n", "edge.py")
    result = client.post(f"/api/assignments/{assignment.json['assignment_id']}/submissions",
                         headers=student, json={"files": [{"file_id": file_id, "kind": "code"}]})
    assert result.status_code == 201, result.json
    return {"submission_id": result.json["submission_id"], "file_id": file_id}


def test_review_is_the_saved_local_report_for_the_authorized_file(app, accounts, submission):
    client = app.test_client()
    body = {"message": "请评审这份作业", "intent": "review", **submission}
    response = client.post(TURNS, headers=accounts["t01"], json=body)
    assert response.status_code == 200, response.json
    report = response.json["result"]
    assert client.get("/api/reviews/" + report["review_id"], headers=accounts["t01"]).json == report
    assert report["execution_performed"] is report["is_ai_assisted"] is False
    assert report["findings"][0]["rule"] == "python/undefined-name"
    assert report["file_id"] == submission["file_id"]
    for user in ("t02", "s01"):
        denied = client.post(TURNS, headers=accounts[user], json=body)
        assert (denied.status_code, denied.json["error"]["code"]) == (404, "not_found")
    invalid = client.post(TURNS, headers=accounts["t01"], json={**body, "file_id": "https://invalid"})
    assert (invalid.status_code, invalid.json["error"]["code"]) == (400, "invalid_source")
    with app.extensions["engine"].connect() as conn:
        events = conn.execute(text(
            "SELECT status, run_id, class_id FROM learning_events "
            "WHERE type='tool.finished' AND tool='review_submission' ORDER BY occurred_at"
        )).all()
    assert events == [("succeeded", None, None)] + [("failed", None, None)] * 3


def test_class_summary_checks_identity_before_range_and_returns_e2(app, accounts, submission):
    client = app.test_client()
    body = {"message": "查看班级完成率", "intent": "analytics", "class_id": "c1", **PERIOD}
    url = "/api/classes/c1/analytics"
    expected = client.get(url, query_string=PERIOD, headers=accounts["t01"]).json
    assert expected["assigned_pairs"] == 4 and expected["submitted_pairs"] == 1
    for name in ("t01", "a01"):
        result = client.post(TURNS, headers=accounts[name], json=body)
        assert result.status_code == 200, result.json
        metrics = result.json["result"]
        assert datetime.fromisoformat(metrics["as_of"]).tzinfo
        assert metrics == {**expected, "as_of": metrics["as_of"]}
    for name, status, code in (("s01", 403, "forbidden"), ("t02", 404, "not_found"),
                               ("t01", 400, "invalid_range")):
        response = client.post(TURNS, headers=accounts[name], json={**body, "from": "bad"})
        assert (response.status_code, response.json["error"]["code"]) == (status, code)
    forged = {"X-Actor": '{"user_id":"a","role_id":"admin","permissions":["analytics.read"]}'}
    assert client.get(url, query_string=PERIOD, headers=forged).status_code == 401
    assert client.post(TURNS, headers=forged, json=body).status_code == 401
    revoked = client.patch("/api/admin/roles/teacher", headers=accounts["a01"],
                           json={"permissions": ["case.read", "grade.write"]})
    assert revoked.status_code == 200
    assert client.post(TURNS, headers=accounts["t01"], json=body).status_code == 403
    assert client.get(url, query_string=PERIOD, headers=accounts["t01"]).status_code == 403


def test_course_answer_is_q1_with_a_visible_versioned_citation_and_one_question_event(app, accounts):
    client = app.test_client()
    student = accounts["s01"]
    message = "高阈值负责什么？"
    context = {"case_id": app.config["CASE_ID"], "version": 1}
    body = {"message": message, "intent": "question", **context, "class_id": "c1"}
    turn = client.post(TURNS, headers=student, json=body)
    assert turn.status_code == 200, turn.json
    direct = client.post("/api/questions", headers=student, json={"question": message, **context})
    assert turn.json == {"intent": "question", "state": "completed", "result": direct.json}
    assert direct.json["status"] == "answered"
    assert '高阈值负责"起头"' in direct.json["answer"]
    assert direct.json["citations"][0] == {
        "material_id": "demo-edge-m1", "locator": "边缘检测入门/双阈值怎么选/第1段",
    }
    assert all(item["material_id"] != "demo-edge-m5" for item in direct.json["citations"])
    assert client.get("/api/runs", headers=student).json["total"] == 0
    metrics = client.get("/api/classes/c1/analytics", headers=accounts["t01"], query_string=PERIOD)
    assert sum(topic["count"] for topic in metrics.json["top_topics"]) == 1
    with app.extensions["engine"].connect() as conn:
        rows = conn.execute(text(
            "SELECT type, status, tool, class_id, topic FROM learning_events "
            "WHERE user_id='u-s01' AND (class_id='c1' OR tool='ask_course') "
            "AND type IN ('tool.finished', 'question.answered') ORDER BY occurred_at"
        )).all()
    assert rows == [("question.answered", "answered", None, "c1", None),
                    ("tool.finished", "succeeded", "ask_course", None, None)]


def test_question_uses_the_selected_version_and_the_same_notebook_location_as_c1(app, accounts):
    client = app.test_client()
    teacher, student = accounts["t01"], accounts["s01"]
    case = app.config["CASE_ID"]
    url = f"/api/cases/{case}/versions"
    hidden = upload(client, teacher, b"cv2.Canny new_staff_answer", "answer.txt")
    new = client.post(url, headers=teacher, json={
        "title": "新版", "category": "CV", "level": "beginner", "description": "新版答案",
        "materials": [{"kind": "answer", "title": "参考答案", "visibility": "staff", "file_id": hidden}],
    })
    assert new.status_code == 201, new.json
    body = {"message": "cv2.Canny", "intent": "question", "case_id": case, "version": 1}
    old = client.post(TURNS, headers=student, json=body).json["result"]
    assert "new_staff_answer" not in old["answer"]
    cite = old["citations"][0]
    source = client.get(f"{url}/1/materials/{cite['material_id']}", headers=student).json
    cell = next(c for c in source["cells"] if "cv2.Canny" in c["source"])
    assert cite["locator"] == f"单元格[{cell['index']}] code"
    latest = {**body, "version": 2}
    unavailable = client.post(TURNS, headers=student, json=latest).json["result"]
    assert unavailable["status"] == "insufficient_evidence" and unavailable["citations"] == []
    assert "new_staff_answer" in client.post(TURNS, headers=teacher, json=latest).json["result"]["answer"]
    for invalid in ({"version": 99}, {"class_id": "c2"}, {"file_id": hidden}):
        assert client.post(TURNS, headers=student, json={**body, **invalid}).status_code == 404


def test_q1_rejects_spoofed_context_and_never_invents_an_image_explanation(app, accounts):
    client = app.test_client()
    student = accounts["s01"]
    query = {"question": "高阈值的作用？", "case_id": app.config["CASE_ID"], "version": 1}
    assert client.post("/api/questions", json=query).status_code == 401
    for invalid in ({"role_id": "teacher"}, {"actor": {"role_id": "teacher"}}, {"version": True}):
        rejected = client.post("/api/questions", headers=student, json={**query, **invalid})
        assert rejected.status_code == 400
    picture = upload(client, student, png())
    unsupported = client.post("/api/questions", headers=student, json={**query, "file_id": picture})
    assert (unsupported.status_code, unsupported.json["error"]["code"]) == (503, "service_unavailable")


def test_q1_never_cites_a_broken_notebook_or_its_outputs(app, accounts, caplog):
    client = app.test_client()
    teacher = accounts["t01"]
    files = []
    for raw, name, media in (
        (b'{"cells": null}', "lesson.ipynb", "application/json"),
        (b'{"metadata": null, "cells": [{"source": "x=1", "outputs": ["private_output"]}]}',
         "valid.ipynb", "application/x-ipynb+json"),
        (b'{"cells":[{"outputs":["private_output"]}]', "broken.txt", "application/x-ipynb+json"),
        (b'{"cells":[{"outputs":["private_output"]}]', "broken.ipynb", "application/octet-stream"),
        (b"\xffprivate_output", "bad.py", "text/plain"),
    ):
        response = client.post("/api/files", headers=teacher, data={"file": (BytesIO(raw), name, media)})
        assert response.status_code == 201
        files.append(response.json["file_id"])
    case = client.post("/api/cases", headers=teacher, json={
        "case_id": "notebooks", "title": "代码", "category": "CV", "level": "basic",
        "description": "课堂笔记本",
        "materials": [{"kind": "code", "title": "实验", "visibility": "course", "file_id": file}
                      for file in files],
    })
    assert case.status_code == 201, case.json
    url = "/api/cases/notebooks/versions/1"
    materials = client.get(url, headers=accounts["s01"]).json["materials"]
    sources = [client.get(f"{url}/materials/{m['material_id']}", headers=accounts["s01"]).json
               for m in materials]
    assert sum(s["available"] for s in sources) == 1
    turn = client.post(TURNS, headers=accounts["s01"], json={
        "message": "private_output", "intent": "question", "case_id": "notebooks", "version": 1,
    })
    assert turn.status_code == 200, turn.json
    assert turn.json["result"]["status"] == "insufficient_evidence"
    assert turn.json["result"]["citations"] == []
    assert "notebook" in caplog.text and "UTF-8" in caplog.text and "private_output" not in caplog.text


def test_missing_material_is_a_service_failure_not_lack_of_evidence(app, accounts, tmp_path):
    app.config["FILE_STORAGE_DIR"] = str(tmp_path)
    client = app.test_client()
    context = {"case_id": app.config["CASE_ID"], "version": 1}
    question = "高阈值负责什么？"
    for url, body in (("/api/questions", {"question": question}),
                      (TURNS, {"intent": "question", "message": question})):
        response = client.post(url, headers=accounts["s01"], json={**context, **body})
        assert (response.status_code, response.json["error"]["code"]) == (503, "service_unavailable")
        assert str(tmp_path) not in response.get_data(as_text=True)
    with app.extensions["engine"].connect() as conn:
        assert conn.execute(text("SELECT type, status FROM learning_events")).all() == [("tool.finished", "failed")]


@pytest.fixture
def router(app, monkeypatch):
    """A loopback Chat Completions endpoint; even configured development machines stay offline."""
    calls = []
    choices: list[str] = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            calls.append((self.path, self.headers.get("Authorization"), data))
            if not choices:
                self.send_error(503, "private upstream failure")
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "id": "chatcmpl-fixed", "object": "chat.completion", "created": 1, "model": "fixed",
                "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {
                    "role": "assistant", "content": None, "tool_calls": [{
                        "id": "call1", "type": "function",
                        "function": {"name": choices.pop(0), "arguments": "{}"},
                    }],
                }}],
            }).encode())

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        monkeypatch.setenv("ASSISTANT_API_ENDPOINT", f"http://127.0.0.1:{server.server_port}/v1")
        monkeypatch.setenv("ASSISTANT_API_KEY", "offline-test")
        monkeypatch.setenv("ASSISTANT_MODEL", "fixed")
        host = create_app({"TESTING": True, "JWT_SECRET": app.config["JWT_SECRET"]})
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield host.test_client(), choices, calls
        finally:
            server.shutdown()
            thread.join()
            host.extensions["engine"].dispose()


def test_configured_router_gets_only_the_message_and_does_not_retry(router, accounts, submission):
    client, choices, calls = router
    body = {"message": "请评审已提交的作业。", **submission, "params": {"marker": "local_only"}}
    choices.append("review_submission")
    response = client.post(TURNS, headers=accounts["t01"], json=body)
    assert response.status_code == 200, response.json
    assert response.json["result"]["file_id"] == submission["file_id"]
    (path, authorization, request), = calls
    assert (path, authorization, request["model"]) == ("/v1/chat/completions", "Bearer offline-test", "fixed")
    system, user = request["messages"]
    assert system["role"] == "system" and user == {"role": "user", "content": body["message"]}
    assert {tool["function"]["name"] for tool in request["tools"]} == {
        "ask_course", "run_algorithm", "get_run", "review_submission", "class_summary",
    }
    for private in (*submission.values(), "private_marker", "local_only", "u-t01", "threshold"):
        assert private not in json.dumps(request)
    failed = client.post(TURNS, headers=accounts["t01"], json=body)
    assert (failed.status_code, failed.json["error"]["code"]) == (503, "service_unavailable")
    assert "private upstream" not in failed.text
    assert len(calls) == 2


QUESTION = "高阈值负责什么？"
RUN = "请对这张图片运行边缘检测算法。"
STATUS = "查一下刚才提交的实验的运行进度和结果。"
REVIEW = "请静态评审我选中的作业文件。"
SUMMARY = "请统计这个班的作业完成率和高频问题。"


def exercise_natural_turns(client, accounts, submission):
    """Six synthetic messages. Only the router is replaced in the offline run."""
    from mvstudy.domains.experiments.worker import run_forever

    teacher, student = accounts["t01"], accounts["s01"]
    grant = client.patch("/api/admin/roles/student", headers=accounts["a01"],
                         json={"permissions": ["case.read", "run.create", "submission.write"]})
    assert grant.status_code == 200
    publish(client, teacher, "assistant-lab", ["edge"])
    catalog = client.get("/api/algorithms?case_id=assistant-lab&version=1", headers=student)
    algorithm, = catalog.json["items"]
    selection = {"case_id": "assistant-lab", "version": 1, "class_id": "c1",
                 "algorithm_id": algorithm["algorithm_id"], "algorithm_version": algorithm["algorithm_version"],
                 "params": {"low": 50, "high": 150}}

    def turn(actor, message, intent, state="completed", **fields):
        response = client.post(TURNS, headers=actor, json={"message": message, **fields})
        assert response.status_code == 200, response.json
        assert (response.json["intent"], response.json["state"]) == (intent, state)
        return response.json

    question = turn(student, QUESTION, "question", case_id="demo-edge", version=1, class_id="c1")
    answer = question["result"]
    assert answer["status"] == "answered" and answer["citations"][0]["material_id"] == "demo-edge-m1"
    prompt = turn(student, RUN, "run", "needs_input", **selection)
    assert prompt["missing"] == ["input_file_id"]
    assert client.get("/api/runs", headers=student).json["total"] == 0
    image = upload(client, student, png())
    submitted = turn(student, RUN, "run", "submitted", **selection, input_file_id=image)
    rid = submitted["result"]["run_id"]
    assert run_forever(once=True) == 1
    run = turn(student, STATUS, "run_status", run_id=rid)["result"]
    assert run == client.get(f"/api/runs/{rid}", headers=student).json
    assert run["status"] == "succeeded" and client.get("/api/runs", headers=student).json["total"] == 1
    output, = run["outputs"]
    download = client.get("/api/files/" + output["file_id"], headers=student)
    with Image.open(BytesIO(download.data)) as edges:
        assert edges.size == (8, 8) and edges.convert("L").getextrema() == (0, 255)
    review = turn(teacher, REVIEW, "review", **submission)["result"]
    assert review == client.get("/api/reviews/" + review["review_id"], headers=teacher).json
    assert review["execution_performed"] is False and review["findings"][0]["rule"] == "python/undefined-name"
    metrics = turn(teacher, SUMMARY, "analytics", class_id="c1", **PERIOD)["result"]
    assert metrics["completion_rate"] == 0.25 and metrics["run_success_rate"] == 1
    assert sum(topic["count"] for topic in metrics["top_topics"]) == 1


def test_all_five_intents_and_follow_up_use_one_model_call_per_turn(router, accounts, submission):
    client, choices, calls = router
    choices.extend(["ask_course", "run_algorithm", "run_algorithm", "get_run", "review_submission", "class_summary"])
    exercise_natural_turns(client, accounts, submission)
    assert [request["messages"][1]["content"] for _, _, request in calls] == [
        QUESTION, RUN, RUN, STATUS, REVIEW, SUMMARY,
    ]
