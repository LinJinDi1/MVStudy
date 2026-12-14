"""R3 text compatibility and counting boundaries."""
import pytest

from mvstudy.app import create_app, create_review_demo


@pytest.mark.parametrize("count", [1, 997, 998, 1200])
def test_full_counts_with_capped_detail(count):
    client = create_review_demo().test_client()
    response = client.post("/api/reviews/diff", json={"before": "", "after": "x\n" * count})
    assert response.status_code == 200
    data = response.json
    assert (data["status"], data["added"], data["removed"]) == ("completed", count, 0)
    # Unified diff includes two filenames and one hunk header.
    assert len(data["diff"]) == min(1000, count + 3)
    assert data["truncated"] == (count + 3 > 1000)


def test_text_diff_preserves_legacy_fields_and_handles_marker_lines():
    client = create_review_demo().test_client()
    response = client.post("/api/reviews/diff", json={"before": "--x\r\n", "after": "++x\n"})
    assert response.json["summary"] == "共 1 行新增，1 行删除。"
    assert response.json["diff"][-2:] == ["---x", "+++x"]
    assert response.json["added"] == response.json["removed"] == 1
    same = client.post("/api/reviews/diff", json={"before": "a\r\n", "after": "a\n"}).json
    assert same["diff"] == [] and same["status"] == "completed" and not same["truncated"]
    assert client.post("/api/reviews/diff", json={"before": "a", "after": "b", "file_id": "f"}).status_code == 400


def test_formal_diff_needs_login():
    app = create_app({"TESTING": True})
    try:
        assert app.test_client().post("/api/reviews/diff", json={"before": "", "after": "x"}).status_code == 401
    finally:
        app.extensions["engine"].dispose()
