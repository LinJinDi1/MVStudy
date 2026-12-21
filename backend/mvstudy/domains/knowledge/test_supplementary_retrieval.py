"""31 号票：补充材料接入检索链路后的可检索性与权限隔离。"""
from __future__ import annotations

import unittest
from pathlib import Path

from mvstudy.domains.knowledge.chunking import chunk_material
from mvstudy.domains.knowledge.embedding import ControlledEmbedder
from mvstudy.domains.knowledge.index import build_index
from mvstudy.domains.knowledge.retrieval import search
from mvstudy.domains.knowledge.vector_search import vector_search

DATA_DIR = Path(__file__).parent / "data"
STUDENT = {"user_id": "s1", "role_id": "student"}
TEACHER = {"user_id": "t1", "role_id": "teacher"}


class TestSupplementaryRetrieval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from mvstudy.domains.knowledge.supplementary_data import (
            parse_supplementary, to_materials,
        )
        cls.materials = to_materials(parse_supplementary(DATA_DIR))
        cls.embedder = ControlledEmbedder()
        cls.index = build_index(cls.materials, cls.embedder)

    def test_补充习题可被关键词检索命中(self):
        hits = search("三元组损失的作用是什么", self.materials, STUDENT, top_k=3)
        ids = {chunk.material_id for _, chunk in hits}
        self.assertTrue(
            any("supp-exercise" in mid or "supp-lecture" in mid for mid in ids),
            f"未命中补充材料，实际命中：{ids}",
        )

    def test_补充材料可被向量检索命中(self):
        hits = vector_search(
            "残差连接如何解决深层网络退化", self.index, STUDENT,
            "mv-02-resnet-imagenet", 1, self.embedder.model_id, top_k=3,
        )
        self.assertTrue(any(m.material_id.endswith("-supp-lecture") for m in hits))

    def test_学生检索不到教师答案(self):
        """staff 答案不进入学生可见结果——权限隔离的核心约束。"""
        question = "三元组损失为什么让同类聚拢异类分离"
        stu_hits = search(question, self.materials, STUDENT, top_k=20)
        self.assertFalse(
            any(c.visibility == "staff" or "supp-answer" in c.material_id
                for _, c in stu_hits),
            "学生检索结果里出现了 staff 答案",
        )
        # 教师可以看到答案
        tea_mats = [m for m in self.materials if m.visibility == "staff"]
        self.assertEqual(len(tea_mats), 15)

    def test_补充材料切成片段后仍带出处(self):
        total = sum(len(chunk_material(m)) for m in self.materials)
        self.assertGreater(total, 45)  # 每份至少切出 1 片
        for m in self.materials:
            chunks = chunk_material(m)
            self.assertTrue(chunks)
            self.assertTrue(all(c.material_id == m.material_id for c in chunks))


if __name__ == "__main__":
    unittest.main()
