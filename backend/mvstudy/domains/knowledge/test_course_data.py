"""31 号票：把 2 号交付的三份材料解析成案例结构（TDD 契约）。"""
from __future__ import annotations

import unittest
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

SECTION_NAMES = {
    "应用场景", "问题背景", "数据来源", "所用模型或网络",
    "训练与评估方式", "关键结果指标", "实际应用价值",
}


class TestCourseData(unittest.TestCase):
    def test_parse_15_cases(self):
        """三份文件应解析出 15 个案例。"""
        from mvstudy.domains.knowledge.course_data import parse_course_data
        cases = parse_course_data(DATA_DIR)
        self.assertEqual(len(cases), 15)

    def test_case_identity_and_fields(self):
        """案例元信息来自登记 CSV，字段齐全。"""
        from mvstudy.domains.knowledge.course_data import parse_course_data
        cases = parse_course_data(DATA_DIR)
        first = cases[0]
        self.assertEqual(first.case_id, "mv-01-lenet-mnist")
        self.assertEqual(first.version, 1)
        self.assertEqual(first.category, "图像分类")
        self.assertEqual(first.level, "入门")
        self.assertIn("MNIST", first.title)
        self.assertTrue(first.source_url.startswith("https://"))

    def test_each_case_has_seven_sections(self):
        """每个案例的七段正文齐全，来自 md。"""
        from mvstudy.domains.knowledge.course_data import parse_course_data
        cases = parse_course_data(DATA_DIR)
        for case in cases:
            self.assertEqual(
                set(case.sections), SECTION_NAMES,
                f"{case.case_id} 段落不齐: {set(case.sections)}",
            )
            for name, text in case.sections.items():
                self.assertTrue(text.strip(), f"{case.case_id}/{name} 正文为空")

    def test_ledger_rows_and_visibility(self):
        """台账解析出 99 条，答案类 staff，且能按案例查到。"""
        from mvstudy.domains.knowledge.course_data import parse_course_data
        cases = parse_course_data(DATA_DIR)
        total = sum(len(c.ledger) for c in cases)
        self.assertEqual(total, 99)
        case01 = next(c for c in cases if c.case_id == "mv-01-lenet-mnist")
        kinds = {row["kind"] for row in case01.ledger}
        self.assertIn("lecture", kinds)
        self.assertIn("answer", kinds)
        for row in case01.ledger:
            if row["kind"] == "answer":
                self.assertEqual(row["visibility"], "staff")

    def test_to_materials_for_retrieval(self):
        """转成检索链路能吃的 Material：15 份讲义，字段正确、正文带 ## 段标题。"""
        from mvstudy.domains.knowledge.course_data import parse_course_data, cases_to_materials
        cases = parse_course_data(DATA_DIR)
        materials = cases_to_materials(cases)
        self.assertEqual(len(materials), 15)
        first = materials[0]
        self.assertEqual(first.case_id, "mv-01-lenet-mnist")
        self.assertEqual(first.version, 1)
        self.assertEqual(first.kind, "lecture")
        self.assertEqual(first.visibility, "course")
        self.assertIn("## 问题背景", first.content)
        self.assertIn("## 关键结果指标", first.content)

    def test_no_staff_content_material(self):
        """诚实约束：答案全缺件，不产出任何 staff 可见的正文材料。"""
        from mvstudy.domains.knowledge.course_data import parse_course_data, cases_to_materials
        cases = parse_course_data(DATA_DIR)
        materials = cases_to_materials(cases)
        self.assertFalse(any(m.visibility == "staff" for m in materials))


if __name__ == "__main__":
    unittest.main()
