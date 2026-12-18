"""31 号票：项目组补齐的缺件材料解析（TDD 契约）。

诚实边界：这是项目组联网核实的补充材料，不是课程方 gold set；
答案 staff 可见，学生不可见；指标口径与台账不一致处单独标注、不改台账。
"""
from __future__ import annotations

import unittest
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"


class TestSupplementaryData(unittest.TestCase):
    def test_parse_all_15_cases(self):
        from mvstudy.domains.knowledge.supplementary_data import parse_supplementary
        data = parse_supplementary(DATA_DIR)
        self.assertEqual(len(data), 15)

    def test_each_case_has_lecture_exercise_answer(self):
        from mvstudy.domains.knowledge.supplementary_data import parse_supplementary
        data = parse_supplementary(DATA_DIR)
        for item in data:
            self.assertTrue(item.lecture.strip(), f"{item.case_id} 讲义为空")
            self.assertTrue(item.exercise.strip(), f"{item.case_id} 习题为空")
            self.assertTrue(item.answer.strip(), f"{item.case_id} 答案为空")
            self.assertTrue(item.source.strip(), f"{item.case_id} 来源为空")

    def test_case_ids_match_registry(self):
        from mvstudy.domains.knowledge.supplementary_data import parse_supplementary
        from mvstudy.domains.knowledge.course_data import parse_course_data
        supp_ids = {x.case_id for x in parse_supplementary(DATA_DIR)}
        registry_ids = {c.case_id for c in parse_course_data(DATA_DIR)}
        self.assertEqual(supp_ids, registry_ids)

    def test_to_materials_visibility(self):
        """讲义/习题 course 可见；答案 staff 可见，学生拿不到。"""
        from mvstudy.domains.knowledge.supplementary_data import parse_supplementary, to_materials
        mats = to_materials(parse_supplementary(DATA_DIR))
        # 15 案例 × 3 类 = 45 份
        self.assertEqual(len(mats), 45)
        answers = [m for m in mats if m.kind == "answer"]
        self.assertEqual(len(answers), 15)
        self.assertTrue(all(m.visibility == "staff" for m in answers))
        lectures = [m for m in mats if m.kind == "lecture"]
        exercises = [m for m in mats if m.kind == "exercise"]
        self.assertTrue(all(m.visibility == "course" for m in lectures + exercises))

    def test_source_and_caveat_recorded(self):
        """来源与口径差异要随材料保留，供引用与核对。"""
        from mvstudy.domains.knowledge.supplementary_data import parse_supplementary
        data = {x.case_id: x for x in parse_supplementary(DATA_DIR)}
        patchcore = data["mv-14-patchcore-mvtec"]
        self.assertIn("CVPR 2022", patchcore.source)
        self.assertIn("99.6", patchcore.caveat)  # 口径差异被记录


if __name__ == "__main__":
    unittest.main()
