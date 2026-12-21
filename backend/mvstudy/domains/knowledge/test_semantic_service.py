"""反馈 2：正式问答默认走语义检索（不再是关键词）。

用注入的假嵌入器验证语义路径被真正调用，避免加载 6-7GB 模型；
同时验证权限过滤先于打分、无依据题阈值拒绝、retriever 留痕。
"""
import unittest

from flask import Flask

from .fixtures import COURSE_MATERIALS, STUDENT, TEACHER
from .routes import knowledge_api
from .service import DEFAULT_RETRIEVER, answer_question


class FakeEmbedder:
    """可控假嵌入器：主题文本给同向向量，无依据问题给零向量（余弦为 0）。"""

    model_id = "fake:semantic"

    def __init__(self):
        self.calls = []

    def embed(self, text):
        self.calls.append(text)
        hits = ("高阈值", "边缘", "双阈值", "canny", "滤波", "降噪")
        if any(k in text for k in hits):
            return (1.0, 0.0)
        # 无关文本（如"量子纠缠"）给零向量：归一后余弦为 0，必被阈值拒绝。
        return (0.0, 0.0)


class SemanticServiceTest(unittest.TestCase):
    def test_default_retriever_is_semantic(self):
        self.assertEqual(DEFAULT_RETRIEVER, "semantic")

    def test_answer_uses_semantic_path_with_injected_embedder(self):
        """默认路径调用语义检索：注入的 embedder 收到查询文本。"""
        import mvstudy.domains.knowledge.semantic_service as ss

        fake = FakeEmbedder()
        orig_embedder, orig_cache = ss._EMBEDDER, dict(ss._INDEX_CACHE)
        try:
            ss._EMBEDDER = fake
            ss._INDEX_CACHE.clear()
            result = answer_question("高阈值的作用", COURSE_MATERIALS, STUDENT)
            self.assertEqual(result["status"], "answered")
            self.assertEqual(result["retriever"], "semantic")
            self.assertTrue(fake.calls, "语义嵌入器应收到查询文本")
        finally:
            ss._EMBEDDER, ss._INDEX_CACHE = orig_embedder, orig_cache

    def test_no_basis_rejected_by_threshold(self):
        """无依据题：所有片段相似度低于阈值，正确拒绝。"""
        import mvstudy.domains.knowledge.semantic_service as ss

        fake = FakeEmbedder()
        orig_embedder, orig_cache = ss._EMBEDDER, dict(ss._INDEX_CACHE)
        try:
            ss._EMBEDDER = fake
            ss._INDEX_CACHE.clear()
            result = answer_question("量子纠缠的哲学意义", COURSE_MATERIALS, STUDENT)
            self.assertEqual(result["status"], "insufficient_evidence")
        finally:
            ss._EMBEDDER, ss._INDEX_CACHE = orig_embedder, orig_cache

    def test_staff_answer_not_visible_to_student(self):
        """权限过滤先于打分：学生检索不会命中 staff 答案片段。"""
        import mvstudy.domains.knowledge.semantic_service as ss

        fake = FakeEmbedder()
        orig_embedder, orig_cache = ss._EMBEDDER, dict(ss._INDEX_CACHE)
        try:
            ss._EMBEDDER = fake
            ss._INDEX_CACHE.clear()
            result = answer_question("高阈值", COURSE_MATERIALS, STUDENT)
            for citation in result["citations"]:
                self.assertNotEqual(citation["material_id"], "m-answer")
        finally:
            ss._EMBEDDER, ss._INDEX_CACHE = orig_embedder, orig_cache


class SemanticRouteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Flask(__name__)
        cls.app.extensions["knowledge_materials"] = COURSE_MATERIALS
        cls.app.extensions["knowledge_actor"] = STUDENT
        # 路由默认 semantic；用 app 覆盖为 keyword 验证可注入降级。
        cls.app.extensions["knowledge_retriever"] = "keyword"
        cls.app.register_blueprint(knowledge_api)
        cls.client = cls.app.test_client()

    def test_http_injects_keyword_retriever(self):
        response = self.client.post("/api/questions", json={"question": "高阈值的作用"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["retriever"], "keyword")

    def test_retriever_default_is_semantic_without_override(self):
        """未覆盖时路由应走默认语义（不设 knowledge_retriever）。"""
        app = Flask(__name__)
        app.extensions["knowledge_materials"] = COURSE_MATERIALS
        app.extensions["knowledge_actor"] = STUDENT
        import mvstudy.domains.knowledge.semantic_service as ss

        fake = FakeEmbedder()
        orig_embedder, orig_cache = ss._EMBEDDER, dict(ss._INDEX_CACHE)
        try:
            ss._EMBEDDER = fake
            ss._INDEX_CACHE.clear()
            app.register_blueprint(knowledge_api)
            resp = app.test_client().post("/api/questions", json={"question": "高阈值的作用"})
            self.assertEqual(resp.get_json()["retriever"], "semantic")
        finally:
            ss._EMBEDDER, ss._INDEX_CACHE = orig_embedder, orig_cache


if __name__ == "__main__":
    unittest.main()
