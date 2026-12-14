"""Tickets 24 and 25: assignment reviews on an isolated PostgreSQL schema."""
import os
from datetime import datetime, timedelta, timezone
from io import BytesIO
from uuid import uuid4
from zipfile import ZipFile

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError

from mvstudy.app import create_app
from mvstudy.domains.cases.seed import seed as seed_case
from mvstudy.domains.platform.seed import seed


@pytest.fixture
def app(monkeypatch, tmp_path):
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set TEST_DATABASE_URL to a disposable PostgreSQL database.")
    schema = "review_test_" + uuid4().hex
    engine = create_engine(url)
    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA {schema}"))
    try:
        scoped = make_url(url).update_query_dict({"options": f"-csearch_path={schema}"})
        dsn = scoped.render_as_string(hide_password=False)
        monkeypatch.setenv("DATABASE_URL", dsn)
        command.upgrade(Config("alembic.ini"), "head")
        instance = create_app({
            "TESTING": True, "DATABASE_URL": dsn, "FILE_STORAGE_DIR": str(tmp_path),
            "JWT_SECRET": uuid4().hex,
        })
        try:
            with instance.app_context(), instance.extensions["session_factory"]() as session:
                seed(session)
                instance.config["CASE_ID"] = seed_case(session)
            yield instance
        finally:
            instance.extensions["engine"].dispose()
    finally:
        with engine.begin() as conn:
            conn.execute(text(f"DROP SCHEMA {schema} CASCADE"))
        engine.dispose()


def login(client, name, password):
    response = client.post("/api/login", json={"login": name, "password": password})
    assert response.status_code == 200
    return {"Authorization": "Bearer " + response.json["access_token"]}


def test_review_specific_file_and_recheck_access(app):
    client = app.test_client()
    teacher = login(client, "t01", "Teach@123")
    outside = login(client, "t02", "Teach@123")
    student = login(client, "s01", "Stud@123")
    assignment = client.post("/api/assignments", headers=teacher, json={
        "class_id": "c1", "case_id": app.config["CASE_ID"], "version": 1, "kind": "experiment",
        "title": "代码评审", "instructions": "上传源码",
        "due_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
    })
    assert assignment.status_code == 201
    endpoint = f"/api/assignments/{assignment.json['assignment_id']}/submissions"

    def submit(name, data, kind="code"):
        upload = client.post("/api/files", headers=student, data={"file": (BytesIO(data), name)})
        assert upload.status_code == 201
        version = client.post(endpoint, headers=student, json={
            "files": [{"file_id": upload.json["file_id"], "kind": kind}],
        })
        assert version.status_code == 201
        detail = client.get("/api/submissions/" + version.json["submission_id"], headers=teacher)
        assert detail.status_code == 200
        file = next(f for f in detail.json["files"] if f["kind"] == "code")
        return {"submission_id": version.json["submission_id"], "file_id": file["file_id"]}

    first = submit("edge.py", b"# private_marker\nprint(threshold)\n")
    created = client.post("/api/reviews", headers=teacher, json=first)
    assert created.status_code == 201, created.json
    review = created.json
    assert review["submission_id"] == first["submission_id"] and review["file_id"] == first["file_id"]
    assert review["execution_performed"] is False and review["is_ai_assisted"] is False
    finding, = review["findings"]
    assert (finding["file"], finding["line_start"], finding["rule"]) == ("edge.py", 2, "python/undefined-name")
    path = "/api/reviews/" + review["review_id"]

    package = BytesIO()
    with ZipFile(package, "w") as archive:
        archive.writestr("src/Filter.java", "class Filter {\n" + "int value = 1\n" * 21 + "}")
    second = submit("code.zip", package.getvalue(), "archive")
    current = client.post("/api/reviews", headers=teacher, json=second)
    assert current.status_code == 201
    assert current.json["language"] == "java" and "前 20 条" in current.json["summary"]
    assert {item["file"] for item in current.json["findings"]} == {"src/Filter.java"}
    assert client.get("/api/reviews/" + current.json["review_id"], headers=teacher).json == current.json
    assert client.get(path, headers=teacher).json == review

    for actor in (outside, student):
        assert client.post("/api/reviews", headers=actor, json=first).status_code == 404
        denied = client.get(path, headers=actor)
        assert denied.status_code == 404 and denied.json == client.get("/api/reviews/unknown", headers=actor).json
    mixed = {**first, "file_id": second["file_id"]}
    assert client.post("/api/reviews", headers=teacher, json=mixed).status_code == 404
    for invalid in (
        {**first, "source": "x=1"}, {**first, "language": "python"}, {"submission_id": "s1"},
        {"source": "https://example.invalid/code.py"},
        {**first, "url": "https://example.invalid/a.py"}, {"url": "https://example.invalid"},
        {**first, "file_id": "https://example.invalid"}, {**first, "file_id": []},
    ):
        assert client.post("/api/reviews", headers=teacher, json=invalid).status_code == 400

    factory = app.extensions["session_factory"]
    with factory() as session:
        rows = session.execute(text("SELECT * FROM reviews")).all()
        assert len(rows) == 2 and "private_marker" not in str(rows)
    with pytest.raises(IntegrityError), factory.begin() as session:
        session.execute(text("UPDATE reviews SET file_id=:file_id WHERE submission_id=:submission_id"), mixed)
    # A different teacher who gains access to the original class can reopen this report.
    with factory.begin() as session:
        session.execute(text("INSERT INTO class_members (class_id,user_id,relation) VALUES ('c1','u-t02','teacher')"))
    assert client.get(path, headers=outside).json == review
    with factory.begin() as session:
        session.execute(text("DELETE FROM class_members WHERE user_id='u-t01' AND class_id='c1'"))
    denied = client.get(path, headers=teacher)
    assert denied.status_code == 404 and denied.json == client.get("/api/reviews/unknown", headers=teacher).json
    assert client.post("/api/reviews", headers=teacher, json=first).status_code == 404


def test_diff_uses_bound_reference_and_original_submission(app):
    client = app.test_client()
    teacher = login(client, "t01", "Teach@123")
    outside = login(client, "t02", "Teach@123")
    student = login(client, "s01", "Stud@123")
    path = "/api/reviews/diff"

    def upload(actor, code):
        result = client.post("/api/files", headers=actor, data={
            "file": (BytesIO(code), "edge.py", "text/plain"),
        })
        assert result.status_code == 201
        return result.json["file_id"]

    def publish(reference):
        result = client.post(f"/api/cases/{app.config['CASE_ID']}/versions", headers=teacher, json={
            "title": "图像处理", "category": "边缘", "level": "入门", "description": "实验",
            "materials": [{"kind": "reference", "title": "参考", "file_id": reference, "visibility": "staff"}],
        })
        assert result.status_code == 201, result.json

    def submit(reference):
        assignment = client.post("/api/assignments", headers=teacher, json={
            "class_id": "c1", "case_id": app.config["CASE_ID"], "version": 2, "kind": "experiment",
            "title": "对比", "instructions": "上传源码", "reference_file_id": reference,
            "due_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
        })
        assert assignment.status_code == 201, assignment.json
        file_id = upload(student, b"x=2\n")
        result = client.post(f"/api/assignments/{assignment.json['assignment_id']}/submissions",
                             headers=student, json={"files": [{"file_id": file_id, "kind": "code"}]})
        assert result.status_code == 201
        return {"submission_id": result.json["submission_id"], "file_id": file_id}

    reference = upload(teacher, b"x=1\n")
    publish(reference)
    target = submit(reference)
    unbound = submit(None)
    newer = upload(teacher, b"x=3\n")
    publish(newer)
    # Follow the teacher's actual selection path from T2/T3 through S2 to R3.
    assignments = client.get("/api/assignments", headers=teacher).json["items"]
    for row in assignments:
        endpoint = "/api/assignments/" + row["assignment_id"]
        task = client.get(endpoint, headers=teacher).json
        if task.get("reference_file_id") == reference:
            break
    else:
        pytest.fail("The published reference assignment is missing from the teacher's list")
    gradebook = client.get(endpoint + "/gradebook", headers=teacher).json
    selected = next(row for row in gradebook["items"] if row["submission_id"] == target["submission_id"])
    versions = client.get(endpoint + "/submissions", headers=teacher,
                          query_string={"student_id": selected["student_id"]}).json["items"]
    version = next(item for item in versions if item["submission_id"] == selected["submission_id"])
    file, = version["files"]
    assert file["encoding"] == "utf-8" and file["kind"] == "code"
    pair = {"submission_id": version["submission_id"], "file_id": file["file_id"],
            "reference_file_id": task["reference_file_id"]}
    result = client.post(path, headers=teacher, json=pair)
    assert result.status_code == 200, result.json
    assert result.json["diff"][-2:] == ["-x=1", "+x=2"]
    assert result.json["added"] == result.json["removed"] == 1
    assert result.cache_control.no_store
    assert client.get(endpoint + "/gradebook", headers=teacher).json == gradebook
    for body in (unbound, target):
        absent = client.post(path, headers=teacher, json=body).json
        assert absent["status"] == "no_reference" and absent["added"] is absent["removed"] is None
        assert absent["diff"] == [] and absent["truncated"] is False
    for invalid in ({**pair, "reference_file_id": newer}, {**unbound, "reference_file_id": reference},
                    {**pair, "file_id": unbound["file_id"]}, {**pair, "reference_file_id": "invalid"}):
        assert client.post(path, headers=teacher, json=invalid).status_code == 404
    for actor in (student, outside):
        for body in (pair, unbound):
            assert client.post(path, headers=actor, json=body).status_code == 404
    for body in ({**pair, "before": "x", "after": "y"}, {"file_id": "f"}, {**pair, "reference_file_id": None}):
        assert client.post(path, headers=teacher, json=body).json["error"]["code"] == "invalid_diff"
    assert client.post(path, headers=teacher, json={"before": "x", "after": "y"}).json["added"] == 1
    assert client.post(path, headers=teacher, json={"before": "", "after": "a" * 524288}).status_code == 413
    with app.extensions["session_factory"].begin() as session:
        session.execute(text("DELETE FROM class_members WHERE user_id='u-t01' AND class_id='c1'"))
    assert client.post(path, headers=teacher, json=pair).status_code == 404
