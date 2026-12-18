"""31 号票：真实课程材料评测链路的 TDD 契约。

本文件的测试只用哈希嵌入，保证没有 ML 环境也能跑。
语义模型的对照在 tests 之外的评测脚本里做（见 data/eval_report.md）。
"""
from __future__ import annotations

import unittest
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"


class CourseEvalSetTest(unittest.TestCase):
    def test_每类至少五题(self):
        from mvstudy.domains.knowledge.course_eval_set import by_kind, KINDS
        grouped = by_kind()
        for kind in KINDS:
            self.assertGreaterEqual(
                len(grouped[kind]), 5, f"{kind} 不足 5 题"
            )

    def test_有出处题都指向真实案例版本(self):
        from mvstudy.domains.knowledge.course_eval_set import QUESTIONS
        for item in QUESTIONS:
            if item["expected"] is None:
                continue
            self.assertTrue(item["case_id"].startswith("mv-"))
            self.assertEqual(item["version"], 1)
            self.assertTrue(item["expected"]["material_id"].endswith("-lecture"))
            self.assertIn("locator", item["expected"])


class CourseEvaluationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from mvstudy.domains.knowledge.course_data import (
            cases_to_materials, parse_course_data,
        )
        from mvstudy.domains.knowledge.embedding import ControlledEmbedder
        cls.materials = cases_to_materials(parse_course_data(DATA_DIR))
        cls.embedder = ControlledEmbedder()
        cls.student = {"user_id": "s1", "role_id": "student"}

    def test_三方案对照含逐题明细与分类统计(self):
        from mvstudy.domains.knowledge.course_eval_set import QUESTIONS
        from mvstudy.domains.knowledge.course_evaluation import compare
        result = compare(QUESTIONS, self.materials, self.student, self.embedder)
        self.assertIn("keyword", result["reports"])
        self.assertIn("hash", result["reports"])
        keyword = result["reports"]["keyword"]
        self.assertEqual(len(keyword["details"]), len(QUESTIONS))
        self.assertIn("by_kind", keyword)
        self.assertIn("summary", keyword)

    def test_每题在自己案例版本内检索不串案例(self):
        from mvstudy.domains.knowledge.course_evaluation import evaluate_scheme
        questions = [{
            "question": "手写数字识别的错误率是多少",
            "kind": "关键结果指标", "case_id": "mv-01-lenet-mnist",
            "version": 1,
            "expected": {"material_id": "mv-01-lenet-mnist-lecture", "locator": "关键结果指标"},
        }]
        report = evaluate_scheme(
            questions, self.materials, self.student, "hash", self.embedder
        )
        detail = report["details"][0]
        # 检索被限制在本题自己的案例内，不会串到别的讲义
        self.assertEqual(detail["case_id"], "mv-01-lenet-mnist")

    def test_无依据题一律不命中且判为拒绝(self):
        from mvstudy.domains.knowledge.course_evaluation import evaluate_scheme
        # 无依据题不带 case_id：跨全部材料检索，证明任何地方都无支撑
        questions = [
            {"question": "量子纠缠的哲学意义", "kind": "none", "expected": None},
            {"question": "相对论里的时空弯曲如何直观解释", "kind": "none", "expected": None},
        ]
        # 关键词自带 0.3 命中线；字面哈希需给阈值才能拒绝。
        # 这里如实检查：关键词可拒绝，哈希在阈值 0 下拒绝不了（正是它要暴露的弱点）。
        kw = evaluate_scheme(questions, self.materials, self.student, "keyword")
        for detail in kw["details"]:
            self.assertFalse(detail["hit"])
            self.assertTrue(detail["rejected"])

        hash_low = evaluate_scheme(
            questions, self.materials, self.student, "hash", self.embedder, min_score=0.0
        )
        self.assertTrue(all(not d["rejected"] for d in hash_low["details"]))

        # 字面哈希要靠 0.7 这种很激进的阈值才拒绝得了，说明它并不懂语义
        hash_high = evaluate_scheme(
            questions, self.materials, self.student, "hash", self.embedder, min_score=0.7
        )
        self.assertTrue(all(d["rejected"] for d in hash_high["details"]))

    def test_阈值越高保留的命中越少(self):
        from mvstudy.domains.knowledge.course_evaluation import evaluate_scheme
        questions = [
            {"question": "手写数字的错误率", "kind": "关键结果指标",
             "case_id": "mv-01-lenet-mnist", "version": 1,
             "expected": {"material_id": "mv-01-lenet-mnist-lecture", "locator": "关键结果指标"}},
        ]
        low = evaluate_scheme(
            questions, self.materials, self.student, "hash", self.embedder,
            min_score=0.0,
        )
        high = evaluate_scheme(
            questions, self.materials, self.student, "hash", self.embedder,
            min_score=0.999,
        )
        self.assertGreaterEqual(
            len(low["details"][0]["top_scores"]),
            len(high["details"][0]["top_scores"]),
        )


if __name__ == "__main__":
    unittest.main()
