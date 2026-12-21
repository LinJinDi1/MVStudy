"""31 号票：本地视觉适配器契约测试（不加载真模型，用注入的假 model/processor）。"""
from __future__ import annotations

import unittest
from io import BytesIO

from PIL import Image

from mvstudy.domains.knowledge.visual_adapter import (
    LocalVisionAdapter,
    MODEL_ID,
    MODEL_LICENSE,
    build_qwen_prompt,
)


STUDENT = {"user_id": "s1", "role_id": "student"}


def _real_png_bytes() -> bytes:
    """生成一张真实可解码的 1x1 PNG，供测试替身通过 PIL 解码。"""
    buf = BytesIO()
    Image.new("RGB", (1, 1), (255, 0, 0)).save(buf, format="PNG")
    return buf.getvalue()


class FakeProcessor:
    """记录调用参数的假 processor，返回 transformers 风格的张量字典。"""
    def __init__(self):
        self.calls = []

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=True):
        return "<|im_start|>user<|vision_start|><|image_pad|><|vision_end|>图中是什么？<|im_end|>"

    def __call__(self, text=None, images=None, **kwargs):
        self.calls.append({"text": text, "images": images})
        return {"input_ids": [[1, 2, 3]]}

    def batch_decode(self, ids, skip_special_tokens=True):
        return ["图中是一个饭盒，里面有西兰花、面包和肉丸。我看到的是饭盒里的食物。"]


class FakeModel:
    def __init__(self):
        self.generate_calls = 0

    def generate(self, **kwargs):
        self.generate_calls += 1
        return [[1, 2, 3, 4]]


class VisualAdapterTest(unittest.TestCase):
    def test_模型标识与许可是真实声明(self):
        self.assertEqual(MODEL_ID, "Qwen/Qwen2.5-VL-3B-Instruct")
        self.assertIn("Apache", MODEL_LICENSE)

    def test_构造提示词带问题且要求依据可见内容(self):
        prompt = build_qwen_prompt("这张图里有什么食物？")
        self.assertIn("这张图里有什么食物？", prompt)
        self.assertIn("依据", prompt)

    def test_正常看图返回answered带模型版本与依据(self):
        proc, model = FakeProcessor(), FakeModel()
        adapter = LocalVisionAdapter(processor=proc, model=model)
        result = adapter(_real_png_bytes(), "这张图里有什么食物？", STUDENT)
        self.assertEqual(result["status"], "answered")
        self.assertEqual(result["model_id"], MODEL_ID)
        self.assertEqual(result["model_license"], MODEL_LICENSE)
        self.assertTrue(result["answer"])
        self.assertTrue(result["basis"])
        self.assertEqual(result["missing"], [])
        self.assertEqual(model.generate_calls, 1)
        self.assertEqual(len(proc.calls), 1)

    def test_无图片字节时如实返回缺件不伪造回答(self):
        proc, model = FakeProcessor(), FakeModel()
        adapter = LocalVisionAdapter(processor=proc, model=model)
        result = adapter(None, "这张图里有什么？", STUDENT)
        self.assertEqual(result["status"], "insufficient_evidence")
        self.assertEqual(result["answer"], "")
        self.assertIn("local_image_file", result["missing"])
        self.assertEqual(model.generate_calls, 0)

    def test_模型抛错时降级为缺件不崩溃(self):
        class BoomModel(FakeModel):
            def generate(self, **kwargs):
                raise RuntimeError("oom")

        adapter = LocalVisionAdapter(processor=FakeProcessor(), model=BoomModel())
        result = adapter(_real_png_bytes(), "图里有什么？", STUDENT)
        self.assertEqual(result["status"], "insufficient_evidence")
        self.assertTrue(any("vision_model_error" in m for m in result["missing"]))


if __name__ == "__main__":
    unittest.main()
