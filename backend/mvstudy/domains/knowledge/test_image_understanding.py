"""31 号票第二类验收：三类图像的登记、权限与缺件留痕。"""
from __future__ import annotations

import unittest

from mvstudy.domains.knowledge.image_understanding import (
    ANNOTATED, CURVE, IMAGE_KINDS, IMAGE_MATERIALS, PLAIN_IMAGE,
    understand, visible_image_materials,
)

STUDENT = {"user_id": "s1", "role_id": "student"}
TEACHER = {"user_id": "t1", "role_id": "teacher"}


class ImageUnderstandingTest(unittest.TestCase):
    def test_三类图都有真实台账登记(self):
        for kind in IMAGE_KINDS:
            rows = [m for m in IMAGE_MATERIALS if m.kind == kind]
            self.assertTrue(rows, f"{kind} 没有真实台账条目")
            for m in rows:
                self.assertTrue(m.source)
                self.assertTrue(m.url.startswith("http"))
                self.assertTrue(m.license)
                self.assertIn(m.visibility, ("course", "staff"))

    def test_登记条目均来自案例且带版本(self):
        for m in IMAGE_MATERIALS:
            self.assertTrue(m.case_id.startswith("mv-"))
            self.assertEqual(m.version, 1)

    def test_无权访问时按身份过滤(self):
        # 当前三类图在台账里都是 course 可见，师生都看得到；
        # 若某条目被标为 staff，学生列表里必须没有它。
        student_visible = visible_image_materials(STUDENT)
        teacher_visible = visible_image_materials(TEACHER)
        self.assertTrue(all(m.visibility == "course" for m in student_visible))
        self.assertGreaterEqual(len(teacher_visible), len(student_visible))
        # 反事实校验：临时造一条 staff 图，确认过滤规则会挡住学生
        from mvstudy.domains.knowledge.image_understanding import ImageMaterial
        staff_only = ImageMaterial(
            kind=CURVE, case_id="mv-x", version=1, title="教师专用图",
            source="内部", url="https://example.org", license="内部",
            visibility="staff", ledger_status="缺件",
        )
        import mvstudy.domains.knowledge.image_understanding as iu
        original = iu.IMAGE_MATERIALS
        try:
            iu.IMAGE_MATERIALS = original + (staff_only,)
            self.assertNotIn(staff_only, visible_image_materials(STUDENT))
            self.assertIn(staff_only, visible_image_materials(TEACHER))
        finally:
            iu.IMAGE_MATERIALS = original

    def test_无获准模型时如实返回缺件(self):
        for kind, case_id in (
            (PLAIN_IMAGE, "mv-01-lenet-mnist"),
            (ANNOTATED, "mv-06-maskrcnn-coco"),
            (CURVE, "mv-02-resnet-imagenet"),
        ):
            rec = understand(kind, "这张图在讲什么", STUDENT, case_id)
            self.assertEqual(rec.status, "insufficient_evidence")
            self.assertEqual(rec.answer, "")
            self.assertIn("authorized_vision_model", rec.missing)
            self.assertIn("model_license", rec.missing)
            self.assertIsNone(rec.model_id)

    def test_本地已有图片时不谎称图片缺件(self):
        """MNIST 样本已落库：缺的是获准模型，不是图片本体。"""
        from mvstudy.domains.knowledge.image_understanding import local_image_path
        rec = understand(PLAIN_IMAGE, "图中是什么", STUDENT, "mv-01-lenet-mnist")
        mnist = next(m for m in IMAGE_MATERIALS
                     if m.case_id == "mv-01-lenet-mnist" and m.kind == PLAIN_IMAGE)
        self.assertTrue(mnist.has_local_file)
        self.assertIsNotNone(local_image_path(mnist))
        self.assertNotIn("local_image_file", rec.missing)
        self.assertIn("authorized_vision_model", rec.missing)

    def test_已落库的标注图不再报图片缺件(self):
        """COCO 真实样本已落库：缺的是模型而非图片本体。"""
        from mvstudy.domains.knowledge.image_understanding import local_image_path
        rec = understand(ANNOTATED, "图中是什么", STUDENT, "mv-06-maskrcnn-coco")
        coco = next(m for m in IMAGE_MATERIALS
                    if m.case_id == "mv-06-maskrcnn-coco" and m.kind == ANNOTATED)
        self.assertTrue(coco.has_local_file)
        self.assertIsNotNone(local_image_path(coco))
        self.assertNotIn("local_image_file", rec.missing)
        self.assertIn("authorized_vision_model", rec.missing)

    def test_训练曲线图已落库(self):
        """ResNet Figure4 训练曲线从论文提取落库，图片本体不再缺。"""
        from mvstudy.domains.knowledge.image_understanding import local_image_path
        rec = understand(CURVE, "图中是什么", STUDENT, "mv-02-resnet-imagenet")
        curve = next(m for m in IMAGE_MATERIALS
                     if m.case_id == "mv-02-resnet-imagenet" and m.kind == CURVE)
        self.assertTrue(curve.has_local_file)
        self.assertIsNotNone(local_image_path(curve))
        self.assertNotIn("local_image_file", rec.missing)

    def test_接入获准适配器后能形成完整留痕(self):
        def fake_vision(image_bytes, question, actor):
            return {
                "status": "answered", "answer": "图中是手写数字 7",
                "basis": "MNIST 样例图", "model_id": "vision:test-v1",
                "model_license": "获准", "missing": [],
            }
        rec = understand(PLAIN_IMAGE, "图中是什么", STUDENT,
                         "mv-01-lenet-mnist", vision_adapter=fake_vision)
        self.assertEqual(rec.status, "answered")
        self.assertEqual(rec.model_id, "vision:test-v1")
        self.assertEqual(rec.material.kind, PLAIN_IMAGE)


if __name__ == "__main__":
    unittest.main()
