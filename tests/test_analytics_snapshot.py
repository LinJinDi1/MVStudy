"""E2/E3 与 G1 共用迁移后的 PostgreSQL；固定时间覆盖发布区间和重交边界。"""

import pytest
from alembic import command
from sqlalchemy import text

from mvstudy.app import create_app
from mvstudy.domains.analytics import record_event
from mvstudy.domains.platform.seed import seed
from test_experiment_runs import login, png, private_database, publish, upload

PERIOD = {"from": "2026-11-16T00:00:00+08:00", "to": "2026-11-23T00:00:00+08:00"}


def _seed(session, image, other_image):
    times = {"start": PERIOD["from"], "end": PERIOD["to"], "late": "2026-12-01T10:00:00+08:00",
             "d18": "2026-11-18T10:00:00+08:00", "d19": "2026-11-19T10:00:00+08:00",
             "d20": "2026-11-20T10:00:00+08:00"}
    session.execute(text("""
        INSERT INTO assignments (assignment_id, teacher_id, class_id, case_id, version,
                                 kind, title, instructions, due_at, published_at) VALUES
        ('a1','u-t01','c1','lab',1,'experiment','A','x',:late,:start),
        ('a2','u-t01','c1','lab',1,'experiment','B','x',:late,:end),
        ('a3','u-t02','c2','lab',1,'experiment','C','x',:late,:start),
        ('a4','u-t01','c1','lab',1,'homework','D','x',:late,:start)
    """), times)
    session.execute(text("""
        INSERT INTO assignment_recipients (assignment_id, student_id) VALUES
        ('a1','u-s01'),('a1','u-s02'),('a1','u-s03'),('a1','u-s04'),
        ('a2','u-s01'),('a3','u-s05'),('a4','u-s04')
    """))
    session.execute(text("""
        INSERT INTO submissions (submission_id, assignment_id, student_id, revision, submitted_at) VALUES
        ('s1','a1','u-s01',1,:d18),('s2','a1','u-s01',2,:d19),('s3','a1','u-s02',1,:d20),
        ('s4','a1','u-s03',1,:late),('s5','a2','u-s01',1,:end),('s6','a3','u-s05',1,:d20),
        ('s7','a4','u-s04',1,:d18),('s8','a1','u-s04',1,:end),('s9','a1','u-s01',3,:late)
    """), times)
    session.execute(text("""
        INSERT INTO grades (submission_id, grader_id, score) VALUES
        ('s2','u-t01',95),('s3','u-t01',75),('s1','u-t01',10),('s5','u-t01',100),
        ('s7','u-t01',40),('s9','u-t01',30)
    """))
    session.execute(text("""
        INSERT INTO runs (run_id, owner_id, class_id, case_id, version, algorithm_id, algorithm_version,
                          input_file_id, params, timeout_s, status, ended_at) VALUES
        ('r1','u-s01','c1','lab',1,'edge','1',:image,'{}',30,'succeeded',:d18),
        ('r2','u-s01','c1','lab',1,'edge','1',:image,'{}',30,'succeeded',:d19),
        ('r3','u-s01','c1','lab',1,'edge','1',:image,'{}',30,'failed',:d20),
        ('r4','u-s01','c1','lab',1,'edge','1',:image,'{}',30,'queued',NULL),
        ('r5','u-s01','c1','lab',1,'edge','1',:image,'{}',30,'succeeded',:end),
        ('r6','u-s05','c2','lab',1,'edge','1',:other_image,'{}',30,'succeeded',:d18)
    """), {**times, "image": image, "other_image": other_image})
    for event_id, when, topic in (("e1", "d18", "阈值"), ("e2", "d19", "阈值"),
                                  ("e3", "d20", "边缘检测"), ("e4", "late", "过期知识点"),
                                  ("e5", "d18", "阈值")):
        tool = event_id == "e5"
        event = {"event_id": event_id, "type": "tool.finished" if tool else "question.answered",
                 "occurred_at": times[when], "user_id": "u-s01", "class_id": "c1",
                 "status": "succeeded" if tool else "answered", "topic": topic}
        assert record_event(event, session)["inserted"]
        assert not record_event(event, session)["inserted"]


@pytest.fixture
def classroom(tmp_path_factory):
    with private_database(tmp_path_factory) as config:
        command.upgrade(config, "head")
        app = create_app({"TESTING": True, "ASSISTANT_API_KEY": ""})
        try:
            factory = app.extensions["session_factory"]
            with factory() as session:
                seed(session)
            client = app.test_client()
            users = {name: login(client, name) for name in ("t01", "a01", "s01")}
            publish(client, users["t01"], "lab", ["edge"])
            image = upload(client, users["s01"], png())
            other_image = upload(client, login(client, "s05"), png())
            with factory.begin() as session:
                _seed(session, image, other_image)
            yield client, users
        finally:
            app.extensions["engine"].dispose()


def test_e2_and_g1_exclude_homework_late_versions_and_other_classes(classroom):
    client, users = classroom
    teacher = users["t01"]
    response = client.get("/api/classes/c1/analytics", query_string=PERIOD, headers=teacher)
    assert response.status_code == 200, response.json
    data = response.json
    assert (data["assigned_pairs"], data["submitted_pairs"], data["completion_rate"]) == (4, 2, 0.5)
    assert data["weekly"] == [{"week": "2026-11-16", "assigned_pairs": 4, "submitted_pairs": 2}]
    assert data["run_success_rate"] == pytest.approx(2 / 3)
    assert data["top_topics"] == [{"topic": "阈值", "count": 2}, {"topic": "边缘检测", "count": 1}]
    assert data["scores"] == [{"band": "<60", "count": 0}, {"band": "60–<80", "count": 1},
                              {"band": "80–<90", "count": 0}, {"band": "90–100", "count": 1}]
    turn = client.post("/api/assistant/turns", headers=teacher, json={
        "message": "查看实验完成率", "intent": "analytics", "class_id": "c1", **PERIOD,
    })
    assert turn.status_code == 200, turn.json
    assert {**turn.json["result"], "as_of": data["as_of"]} == data


def test_switch_class_and_empty_denominator(classroom):
    client, users = classroom
    admin = users["a01"]
    c2 = client.get("/api/classes/c2/analytics", query_string=PERIOD, headers=admin).json
    assert (c2["assigned_pairs"], c2["submitted_pairs"], c2["completion_rate"]) == (1, 1, 1)
    assert c2["run_success_rate"] == 1 and c2["top_topics"] == []
    assert client.get("/api/classes/c999/analytics", query_string=PERIOD, headers=admin).status_code == 404
    empty = client.get("/api/classes/c1/analytics", headers=admin,
                       query_string={"from": "2027-01-01T00:00:00Z", "to": "2027-01-08T00:00:00Z"})
    assert empty.status_code == 200
    assert empty.json["assigned_pairs"] == 0 and empty.json["completion_rate"] is None
    assert empty.json["top_topics"] == []


def test_permission_boundaries_on_real_data(classroom):
    client, users = classroom
    url = "/api/classes/c1/analytics"
    assert client.get(url, query_string=PERIOD).status_code == 401
    assert client.get(url, query_string=PERIOD, headers=users["s01"]).status_code == 403
    assert client.get("/api/classes/c2/analytics", query_string=PERIOD, headers=users["t01"]).status_code == 404
    admin = users["a01"]
    assert client.get(url, query_string=PERIOD, headers=admin).status_code == 200
    changed = client.patch("/api/admin/roles/admin", headers=admin, json={"permissions": ["admin.roles"]})
    assert changed.status_code == 200, changed.json
    assert client.get(url, query_string=PERIOD, headers=admin).status_code == 403


def test_e3_weekly_report_recomputable_from_real_data(classroom):
    client, users = classroom
    response = client.post("/api/classes/c1/weekly-report", json=PERIOD, headers=users["t01"])
    assert response.status_code == 200, response.json
    report = response.json
    assert (report["from"], report["to"]) == (PERIOD["from"], PERIOD["to"])
    assert report["summary"] == "4 个应交名额中已有 2 个提交。"
    assert report["metrics"]["completion_rate"] == 0.5
    assert report["metrics"]["weekly"][0]["submitted_pairs"] == 2
    assert report["as_of"] == report["metrics"]["as_of"]
    assert report["suggestions"]
