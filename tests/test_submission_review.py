"""Ticket 24: real T1, F1, S1–S3 and R1/R2 on an isolated PostgreSQL schema."""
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
