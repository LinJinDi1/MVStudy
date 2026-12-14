"""A1–A3 / C2 / F1 / E1: real PostgreSQL, a private schema and a disposable file volume."""

import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from io import BytesIO
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from PIL import Image
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

from mvstudy.app import create_app
from mvstudy.domains.platform.seed import ACCOUNTS, seed


@contextmanager
def private_database(tmp_path_factory):
    dsn = os.getenv("TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("Set TEST_DATABASE_URL to a disposable PostgreSQL database.")
    schema = f"runs_test_{uuid4().hex}"
    base = create_engine(dsn)
    url = make_url(dsn).update_query_dict({"options": f"-csearch_path={schema}"})
    with base.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA {schema}"))
    try:
        with pytest.MonkeyPatch.context() as env:
            env.setenv("DATABASE_URL", url.render_as_string(hide_password=False))
            env.setenv("FILE_STORAGE_DIR", str(tmp_path_factory.mktemp("experiments")))
            yield Config("alembic.ini")
    finally:
        with base.begin() as conn:
            conn.execute(text(f"DROP SCHEMA {schema} CASCADE"))
        base.dispose()


@pytest.fixture(scope="module")
def app(tmp_path_factory):
    with private_database(tmp_path_factory) as config:
        command.upgrade(config, "head")
        instance = create_app({"TESTING": True})
        try:
            with instance.extensions["session_factory"]() as session:
                seed(session)
            yield instance
        finally:
            instance.extensions["engine"].dispose()


def test_migration_history_has_one_head():
    from alembic.script import ScriptDirectory

    heads = ScriptDirectory.from_config(Config("alembic.ini")).get_heads()
    assert len(heads) == 1, heads


@pytest.mark.parametrize("branch", ["0009_experiments_runs", "0009_submission_reviews"])
def test_upgrade_preserves_original_and_new_bindings(tmp_path_factory, branch):
    from mvstudy.db import build_engine, build_session_factory
    from mvstudy.domains.cases.seed import seed as seed_cases

    with private_database(tmp_path_factory) as config:
        command.upgrade(config, "0008_case_algorithms")
        engine = build_engine()
        try:
            with build_session_factory(engine)() as session:
                seed(session)
                seed_cases(session)
            with engine.begin() as conn:
                conn.execute(text("INSERT INTO algorithms VALUES ('custom','9','keep','{}','{}',17)"))
                conn.execute(text("INSERT INTO case_algorithms VALUES ('demo-edge',1,'edge','1')"))
                before = conn.execute(text("SELECT * FROM materials ORDER BY material_id")).all()

            command.upgrade(config, branch)
            command.upgrade(config, "head")
            command.check(config)
            with engine.begin() as conn:
                conn.execute(text("INSERT INTO case_algorithms VALUES ('demo-edge',1,'sobel','1')"))
            command.downgrade(config, "0008_case_algorithms")
            assert "runs" not in inspect(engine).get_table_names()
            command.upgrade(config, "head")
            with engine.connect() as conn:
                assert conn.execute(text("SELECT * FROM materials ORDER BY material_id")).all() == before
                assert conn.scalar(text("SELECT count(*) FROM algorithms")) == 17
                assert conn.scalar(text("SELECT timeout_s FROM algorithms WHERE algorithm_id='custom'")) == 17
                assert conn.scalars(text("SELECT algorithm_id FROM case_algorithms ORDER BY algorithm_id")).all() == ["edge", "sobel"]
        finally:
            engine.dispose()


def login(client, user):
    password = next(row[4] for row in ACCOUNTS if row[1] == user)
    response = client.post("/api/login", json={"login": user, "password": password})
    assert response.status_code == 200
    return {"Authorization": "Bearer " + response.json["access_token"]}


@pytest.fixture(scope="module")
def accounts(app):
    client = app.test_client()
    admin = login(client, "a01")
    r = client.patch("/api/admin/roles/student", headers=admin,
                     json={"permissions": ["case.read", "run.create", "submission.write"]})
    assert r.status_code == 200
    return {user: login(client, user) for user in ("s01", "s02", "t01")}


def upload(client, headers, data, name="in.png"):
    r = client.post("/api/files", headers=headers, data={"file": (BytesIO(data), name)})
    assert r.status_code == 201, r.json
    return r.json["file_id"]


def png(width=8):
    data = BytesIO()
    image = Image.new("L", (width, 8), 0)
    image.paste(255, (width // 2, 0, width, 8))
    image.save(data, "PNG")
    return data.getvalue()


def publish(client, teacher, case_id, algorithms):
    material = upload(client, teacher, b"# Lab", "lesson.md")
    result = client.post("/api/cases", headers=teacher, json={
        "case_id": case_id, "title": "lab", "category": "cv", "level": "basic",
        "description": "fixture", "materials": [{"kind": "lecture", "title": "lesson",
            "file_id": material, "visibility": "course"}],
        "algorithms": [{"algorithm_id": aid, "algorithm_version": "1"} for aid in algorithms],
    })
    assert result.status_code == 201, result.json


@pytest.fixture
def lab(app, accounts):
    client = app.test_client()
    with app.extensions["engine"].begin() as conn:
        conn.execute(text("TRUNCATE learning_events, run_outputs, runs"))
    case_id = "lab-" + uuid4().hex[:10]
    publish(client, accounts["t01"], case_id, ["edge"])
    return {"case_id": case_id, "version": 1, "algorithm_id": "edge",
            "algorithm_version": "1", "input_file_id": upload(client, accounts["s01"], png()),
            "params": {"low": 50, "high": 150}}


def test_registered_versions_are_publishable(app, accounts, monkeypatch):
    from mvstudy.domains.experiments.course_catalog import COURSE_ALGORITHMS
    from mvstudy.domains.experiments.worker import run_forever
    pytest.importorskip("cv2")
    for key in list(os.environ):
        if key.startswith("WEIGHTS_"):
            monkeypatch.delenv(key)
    client = app.test_client()
    headers = accounts["s01"]
    publish(client, accounts["t01"], "lab-all", [item["algorithm_id"] for item in COURSE_ALGORITHMS])
    assert run_forever(once=True) == 0
    data = client.get("/api/algorithms?case_id=lab-all&version=1", headers=headers).json
    assert {i["algorithm_id"] for i in data["items"]} == {
        i["algorithm_id"] for i in COURSE_ALGORITHMS if i["kind"] == "classical_cv"
    }
    assert len(data["unavailable"]) == 7
    assert all("entry" not in item for item in data["items"])
    response = client.post("/api/runs", headers=headers, json={
        "case_id": "lab-all", "version": 1, "algorithm_id": "deep-classify",
        "algorithm_version": "1", "input_file_id": upload(client, headers, png()), "params": {},
    })
    assert response.status_code == 503
    assert client.get("/api/runs?case_id=lab-all&version=1", headers=headers).json["total"] == 0


def test_identity_file_class_and_image_checks(app, accounts, lab):
    client = app.test_client()
    student = accounts["s01"]
    for path in ("/api/algorithms", "/api/runs", "/api/runs/r1/outputs/f1"):
        preflight = client.options(path, headers={
            "Origin": app.config["WEB_ORIGIN"],
            "Access-Control-Request-Method": "POST" if path == "/api/runs" else "GET",
            "Access-Control-Request-Headers": "authorization,content-type",
        })
        assert preflight.status_code == 200
        assert preflight.headers["Access-Control-Allow-Origin"] == app.config["WEB_ORIGIN"]
        assert client.get(path, headers={"X-Actor": '{"user_id":"u-s01"}'}).status_code == 401
    assert client.post("/api/runs", json=lab, headers=accounts["t01"]).status_code == 403
    assert client.post("/api/runs", json=lab, headers=accounts["s02"]).status_code == 404
    animation = BytesIO()
    Image.new("L", (8, 8), 0).save(animation, "PNG", save_all=True,
                                    append_images=[Image.new("L", (8, 8), 255)])
    for overrides, status in [
        ({"params": {"high": 300}}, 400), ({"class_id": "c2"}, 404),
        ({"version": True}, 400), ({"owner_id": "u-s02"}, 400),
        ({"input_file_id": upload(client, student, b"not a PNG")}, 400),
        ({"input_file_id": upload(client, student, png()[:-12])}, 400),
        ({"input_file_id": upload(client, student, animation.getvalue())}, 400),
        ({"input_file_id": upload(client, student, png(4097))}, 413),
    ]:
        r = client.post("/api/runs", json={**lab, **overrides}, headers=student)
        assert r.status_code == status, r.json
    assert client.get("/api/runs", headers=student).json["items"] == []


def test_legacy_upload_and_new_app_share_f1_and_runs(app, accounts, lab):
    from mvstudy.domains.experiments import get_run, submit_run
    from mvstudy.domains.platform import load_current_actor

    client = app.test_client()
    headers = accounts["s01"]
    image = BytesIO()
    Image.new("RGB", (12, 12), "red").save(image, "JPEG")
    data = image.getvalue()
    response = client.post("/api/experiments/local-files", headers=headers,
                           data={"file": (BytesIO(data), "test.jpg")})
    assert response.status_code == 201
    file_id = response.json["file_id"]
    assert client.get(f"/api/files/{file_id}", headers=headers).data == data
    with app.extensions["session_factory"]() as session:
        actor = load_current_actor(session, "u-s01")
        rid = submit_run(session, actor, {**lab, "input_file_id": file_id})["run_id"]
        queued = get_run(session, actor, rid)
    fresh = create_app({"TESTING": True})
    try:
        assert fresh.test_client().get(f"/api/runs/{rid}", headers=headers).json == queued
    finally:
        fresh.extensions["engine"].dispose()


def test_two_students_job_lifecycle(app, accounts, lab):
    from mvstudy.domains.experiments.worker import run_forever

    def submit(user):
        client = app.test_client()
        headers = accounts[user]
        body = {**lab, "class_id": "c1", "input_file_id": upload(client, headers, png())}
        r = client.post("/api/runs", json=body, headers=headers)
        assert r.status_code == 202 and r.json["status"] == "queued", r.json
        return r.json["run_id"]

    with ThreadPoolExecutor(2) as pool:
        a, b = pool.map(submit, ("s01", "s02"))
    assert a != b
    client = app.test_client()
    for rid in (a, b):
        assert run_forever(once=True) == 1
    for rid, user, other in [(a, "s01", "s02"), (b, "s02", "s01")]:
        path = f"/api/runs/{rid}"
        headers = accounts[user]
        result = client.get(path, headers=headers).json
        assert result["status"] == "succeeded" and result["elapsed_ms"] >= 0, result
        file_id = result["outputs"][0]["file_id"]
        data = client.get(f"{path}/outputs/{file_id}", headers=headers)
        assert data.data == client.get(f"/api/files/{file_id}", headers=headers).data
        with Image.open(BytesIO(data.data)) as image:
            assert list(image.convert("L").crop((0, 0, 8, 1)).getdata()) == [0, 0, 0, 255, 255, 0, 0, 0]
        assert client.get(f"{path}/outputs/{lab['input_file_id']}", headers=headers).status_code == 404
        for target in (path, f"{path}/outputs/{file_id}", f"/api/files/{file_id}"):
            assert client.get(target, headers=accounts[other]).status_code == 404
        assert client.get("/api/runs?case_id=missing&version=1", headers=headers).json["items"] == []
        assert client.get("/api/runs", headers=headers).json["items"] == [result]
    with app.extensions["engine"].connect() as conn:
        events = conn.execute(text("SELECT run_id, class_id, status FROM learning_events "
                                   "WHERE type='run.finished'")).all()
        assert sorted(events) == sorted([(a, "c1", "succeeded"), (b, "c1", "succeeded")])


def enqueue(client, headers, lab):
    response = client.post("/api/runs", json=lab, headers=headers)
    assert response.status_code == 202, response.json
    return response.json["run_id"]


def test_teacher_can_read_submitted_output_but_not_private_run(app, accounts, lab):
    from mvstudy.domains.experiments.worker import run_forever

    client = app.test_client()
    teacher, student = accounts["t01"], accounts["s01"]
    assignment = client.post("/api/assignments", headers=teacher, json={
        "class_id": "c1", "case_id": lab["case_id"], "version": lab["version"],
        "kind": "experiment", "title": "边缘检测", "instructions": "提交结果图",
        "due_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
    })
    assert assignment.status_code == 201, assignment.json
    run_id = enqueue(client, student, lab)
    assert run_forever(once=True) == 1
    run = client.get(f"/api/runs/{run_id}", headers=student).json
    assert run["status"] == "succeeded", run
    output = run["outputs"][0]["file_id"]
    submitted = client.post(f"/api/assignments/{assignment.json['assignment_id']}/submissions",
                            headers=student, json={"files": [{"file_id": output, "kind": "image"}]})
    assert submitted.status_code == 201, submitted.json
    files = f"/api/submissions/{submitted.json['submission_id']}/files"
    result = client.get(f"{files}/{output}", headers=teacher)
    assert result.status_code == 200
    assert result.data == client.get(f"/api/files/{output}", headers=student).data
    assert client.get(f"{files}/{output}", headers=accounts["s02"]).status_code == 404
    assert client.get(f"{files}/{lab['input_file_id']}", headers=teacher).status_code == 404
    assert client.get(f"/api/files/{output}", headers=teacher).status_code == 404
    assert client.get(f"/api/runs/{run_id}", headers=teacher).status_code == 404


@pytest.mark.parametrize("failure", ["timeout", "start_failed", "output_too_large", "algorithm_error"])
def test_worker_fails_safely_then_accepts_retry(app, accounts, lab, monkeypatch, failure):
    from mvstudy.domains.experiments import worker

    client = app.test_client()
    student = accounts["s01"]
    rid = enqueue(client, student, lab)
    with app.extensions["engine"].begin() as conn:
        files = conn.scalar(text("SELECT count(*) FROM files"))
        conn.execute(text("UPDATE runs SET timeout_s=1 WHERE run_id=:rid"), {"rid": rid})
    with monkeypatch.context() as env:
        if failure == "timeout":
            env.setattr(worker, "COMMAND", [sys.executable, "-c", "import time; time.sleep(20)"])
        elif failure == "start_failed":
            env.setattr(worker, "COMMAND", ["missing-experiment-interpreter-qa03"])
        elif failure == "algorithm_error":
            env.setattr(worker, "COMMAND", [sys.executable, "-c", "raise RuntimeError('private input')"])
        else:
            env.setenv("MAX_CONTENT_LENGTH", "1")
            with app.extensions["engine"].begin() as conn:
                conn.execute(text("UPDATE runs SET timeout_s=30 WHERE run_id=:rid"), {"rid": rid})
        started = time.monotonic()
        assert worker.run_forever(once=True) == 1
        if failure == "timeout":
            assert 0.9 <= time.monotonic() - started < 10
    outcome = client.get(f"/api/runs/{rid}", headers=student).json
    assert outcome["status"] == "failed" and outcome["outputs"] == []
    assert outcome["error"]["code"] == failure, outcome
    assert "private input" not in outcome["error"]["message"]
    with app.extensions["engine"].connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM files")) == files
        assert conn.scalar(text("SELECT count(*) FROM run_outputs")) == 0
        assert conn.execute(text("SELECT run_id, status FROM learning_events")).one() == (rid, "failed")
    retry = enqueue(client, student, lab)
    assert worker.run_forever(once=True) == 1
    assert client.get(f"/api/runs/{retry}", headers=student).json["status"] == "succeeded"


def test_restart_and_exclusive_claim(app, accounts, lab, monkeypatch):
    from mvstudy.domains.experiments import worker

    client = app.test_client()
    headers = accounts["s01"]
    lost, locked, next_id = (enqueue(client, headers, lab) for _ in range(3))
    # 在领取已提交、尚未返回产物时直接退出，验证会话锁释放和真实的重启恢复。
    crash = subprocess.run([
        sys.executable, "-c",
        "import os; from mvstudy.domains.experiments import worker; "
        "worker.compute = lambda *_: os._exit(73); worker.run_forever(once=True)",
    ], timeout=15)
    assert crash.returncode == 73
    assert client.get(f"/api/runs/{lost}", headers=headers).json["status"] == "running"
    execute = worker.compute

    def observe(*args):
        status = client.get(f"/api/runs/{next_id}", headers=headers).json
        assert status == {"run_id": next_id, "status": "running", "elapsed_ms": None,
                          "outputs": [], "error": None}
        with pytest.raises(RuntimeError, match="调度器"):
            worker.run_forever(once=True)
        return execute(*args)

    with app.extensions["engine"].begin() as conn, monkeypatch.context() as env:
        conn.execute(text("SELECT run_id FROM runs WHERE run_id=:id FOR UPDATE"), {"id": locked})
        env.setattr(worker, "compute", observe)
        assert worker.run_forever(once=True) == 1
    assert client.get(f"/api/runs/{lost}", headers=headers).json["error"]["code"] == "worker_lost"
    assert client.get(f"/api/runs/{locked}", headers=headers).json["status"] == "queued"
    assert client.get(f"/api/runs/{next_id}", headers=headers).json["status"] == "succeeded"
    assert worker.run_forever(once=True) == 1
    assert client.get(f"/api/runs/{locked}", headers=headers).json["status"] == "succeeded"
    with app.extensions["engine"].connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM learning_events")) == 3


def test_retry_uses_immutable_terminal_event(app, accounts, lab, monkeypatch):
    from mvstudy.domains.analytics import EventConflict, record_event
    from mvstudy.domains.experiments import events, worker

    rid = enqueue(app.test_client(), accounts["s01"], lab)
    attempted = []

    def refuse(event, store):
        attempted.append(event)
        record_event(event, store)
        raise RuntimeError("retry E1")

    with monkeypatch.context() as env:
        env.setattr(events, "record_event", refuse)
        assert worker.run_forever(once=True) == 1
    with app.extensions["engine"].connect() as conn:
        assert conn.execute(text("SELECT status, event_delivered FROM runs")).one() == ("succeeded", False)
        assert conn.scalar(text("SELECT count(*) FROM learning_events")) == 0
    assert worker.run_forever(once=True) == 0
    event, = attempted
    assert event["run_id"] == rid and "params" not in event and "input_file_id" not in event
    with app.extensions["session_factory"]() as session:
        assert session.scalar(text("SELECT event_delivered FROM runs"))
        assert session.scalar(text("SELECT count(*) FROM learning_events")) == 1
        assert not record_event(event, session)["inserted"]
        with pytest.raises(EventConflict):
            record_event({**event, "status": "failed"}, session)
        with pytest.raises(EventConflict):
            record_event({**event, "event_id": "other"}, session)

def test_eight_course_operators_through_published_versions(app, accounts, lab):
    pytest.importorskip("cv2")
    from mvstudy.domains.experiments.worker import run_forever

    client = app.test_client()
    headers = accounts["s01"]
    assert run_forever(once=True) == 0
    image = Image.new("L", (64, 64))
    for y in range(8):
        for x in range(8):
            if (x + y) % 2 == 0:
                image.paste(255, (x * 8, y * 8, x * 8 + 8, y * 8 + 8))
    source = BytesIO()
    image.save(source, "PNG")
    file_id = upload(client, headers, source.getvalue())
    for aid in ("preprocess", "camera-calib", "image-annotate", "binary-segment",
                "template-ocr", "sobel", "orb", "morphology"):
        case_id = f"fixture-{aid}"
        publish(client, accounts["t01"], case_id, [aid])
        catalog = client.get(f"/api/algorithms?case_id={case_id}&version=1", headers=headers).json
        item, = catalog["items"]
        assert (item["algorithm_id"], item["algorithm_version"]) == (aid, "1")
        rid = enqueue(client, headers, {**lab, "case_id": case_id, "algorithm_id": aid,
                                       "input_file_id": file_id, "params": {}})
        assert run_forever(once=True) == 1
        result = client.get(f"/api/runs/{rid}", headers=headers).json
        assert result["status"] == "succeeded", (aid, result)
        output, = result["outputs"]
        response = client.get("/api/files/" + output["file_id"], headers=headers)
        with Image.open(BytesIO(response.data)) as actual:
            assert actual.size == (64, 64) and actual.format == "PNG"
            actual.load()
    with app.extensions["engine"].connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM learning_events WHERE status='succeeded'")) == 8


def test_storage_failure_rolls_back_bytes_and_metadata(app, accounts, lab):
    from pathlib import Path
    from mvstudy.domains.experiments.worker import run_forever

    client = app.test_client()
    headers = accounts["s01"]
    rid = enqueue(client, headers, lab)
    root = Path(app.config["FILE_STORAGE_DIR"])
    before = {path for path in root.rglob("*") if path.is_file()}
    with app.extensions["engine"].begin() as conn:
        count = conn.scalar(text("SELECT count(*) FROM files"))
        conn.execute(text("ALTER TABLE run_outputs ADD CONSTRAINT fixture_reject CHECK(false)"))
    try:
        assert run_forever(once=True) == 1
    finally:
        with app.extensions["engine"].begin() as conn:
            conn.execute(text("ALTER TABLE run_outputs DROP CONSTRAINT fixture_reject"))
    result = client.get(f"/api/runs/{rid}", headers=headers).json
    assert result["status"] == "failed" and result["error"]["code"] == "storage_error"
    assert result["outputs"] == []
    with app.extensions["engine"].connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM files")) == count
    assert {path for path in root.rglob("*") if path.is_file()} == before
