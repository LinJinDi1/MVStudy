"""31 号票：图像评测报告生成测试（不依赖真模型）。"""
from __future__ import annotations

import unittest

from mvstudy.domains.knowledge.image_understanding import (
    ANNOTATED, ImageMaterial, PLAIN_IMAGE, UnderstandingRecord,
)
from mvstudy.domains.knowledge.run_image_eval import build_report

STUDENT = {"user_id": "s1", "role_id": "student"}
MAT = ImageMaterial(
    kind=PLAIN_IMAGE, case_id="mv-01-lenet-mnist", version=1,
    title="MNIST", source="LeCun", url="http://yann.lecun.com/exdb/mnist/",
    license="公开", visibility="course", ledger_status="可直连", has_local_file=True,
)


class RunImageEvalTest(unittest.TestCase):
    def test_报告含口径声明与逐条留痕(self):
        rec = UnderstandingRecord(
            kind=PLAIN_IMAGE, material=MAT, actor=STUDENT, question="图中是什么",
            status="answered", answer="手写数字 7", basis="可见笔画形状",
            model_id="Qwen/Qwen2.5-VL-3B-Instruct", model_license="Apache-2.0",
        )
        text = build_report([rec])
        self.assertIn("不外发", text)
        self.assertIn("Qwen/Qwen2.5-VL-3B-Instruct", text)
        self.assertIn("mv-01-lenet-mnist", text)
        self.assertIn("手写数字 7", text)
        self.assertIn("权限验证", text)
        self.assertIn("复现说明", text)

    def test_缺件记录如实呈现不伪造回答(self):
        rec = UnderstandingRecord(
            kind=ANNOTATED, material=None, actor=STUDENT, question="图中是什么",
            status="insufficient_evidence", missing=["no_visible_material_for_case"],
        )
        text = build_report([rec])
        self.assertIn("缺件", text)
        self.assertIn("（无回答）", text)


if __name__ == "__main__":
    unittest.main()
