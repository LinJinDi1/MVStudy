"""31 号票第二类验收：三类图像（普通图片/标注图/训练曲线）的获准理解路径。

诚实边界（务必先读）：
  2 号交付的 material_ledger.csv 里，图像类材料登记的是"来源链接 + 许可 + 可见范围"，
  **没有任何图片文件本体，也没有获准的视觉理解模型或许可**。cases.md 第七节也写明
  "材料落库与 file_id 绑定"仍缺件。因此本模块只做两件能被真实验证的事：
    1. 把三类图各自的真实台账条目、许可、可见范围登记成结构化记录，供核对；
    2. 用权限规则验证"谁能看到哪类图像材料"，防止 staff 材料泄露给学生。
  对"给出图像回答/判断依据"这一项：因无真实输入、无获准模型，一律返回
  insufficient_evidence + 明确的缺件原因，绝不编造看图结论。

三类图的真实映射（来自台账，均为公开来源、course 可见）：
  - 普通图片 plain_image : MNIST 手写数字（mv-01，公开下载）
  - 标注图   annotated   : COCO 2017 含实例掩码+关键点标注（mv-06/11，CC BY 4.0）
  - 训练曲线 curve       : ResNet 官方 Caffe 训练曲线（mv-02，代码条目，可直连）

接入获准模型后如何扩展：
  给 understand() 注入一个满足 `(image_bytes, question, actor) -> dict` 的视觉适配器，
  并把它的 model_id / 许可写进记录。当前默认适配器永远返回缺件状态。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from .retrieval import STAFF_ROLES

PLAIN_IMAGE = "plain_image"
ANNOTATED = "annotated"
CURVE = "curve"
IMAGE_KINDS = (PLAIN_IMAGE, ANNOTATED, CURVE)


@dataclass(frozen=True)
class ImageMaterial:
    """一条图像材料的真实台账登记（来自 material_ledger.csv）。"""
    kind: str              # plain_image / annotated / curve
    case_id: str
    version: int
    title: str
    source: str
    url: str
    license: str
    visibility: str        # course / staff
    ledger_status: str     # 台账里的状态，如"可直连"/"缺件"
    has_local_file: bool = False   # 是否已有受控存储中的图片本体（当前全为 False）


# 真实台账条目的登记（数值逐字来自 material_ledger.csv / cases.md）
IMAGE_MATERIALS: tuple[ImageMaterial, ...] = (
    ImageMaterial(
        kind=PLAIN_IMAGE, case_id="mv-01-lenet-mnist", version=1,
        title="MNIST 手写数字库（60k/10k，28×28）", source="LeCun 官方 MNIST 页",
        url="http://yann.lecun.com/exdb/mnist/", license="公开下载，无注册",
        visibility="course", ledger_status="可直连", has_local_file=False,
    ),
    ImageMaterial(
        kind=ANNOTATED, case_id="mv-06-maskrcnn-coco", version=1,
        title="COCO 2017（118k 训练 / 5k 验证，80 类，含实例掩码）", source="COCO 官方站",
        url="https://cocodataset.org/", license="CC BY 4.0（图片版权归原主）",
        visibility="course", ledger_status="可直连", has_local_file=False,
    ),
    ImageMaterial(
        kind=ANNOTATED, case_id="mv-11-hrnet-pose", version=1,
        title="COCO Keypoints 2017（17 关键点标注）", source="COCO 官方站",
        url="https://cocodataset.org/", license="CC BY 4.0（图片版权归原主）",
        visibility="course", ledger_status="可直连", has_local_file=False,
    ),
    ImageMaterial(
        kind=CURVE, case_id="mv-02-resnet-imagenet", version=1,
        title="作者官方 Caffe 网络定义与训练曲线（非 PyTorch）",
        source="KaimingHe/deep-residual-networks",
        url="https://github.com/KaimingHe/deep-residual-networks", license="MIT",
        visibility="course", ledger_status="可直连", has_local_file=False,
    ),
)


def visible_image_materials(actor: dict) -> list[ImageMaterial]:
    """按身份过滤可见的图像材料：学生只见 course，教师/admin 见全部。"""
    if actor.get("role_id") in STAFF_ROLES:
        return list(IMAGE_MATERIALS)
    return [m for m in IMAGE_MATERIALS if m.visibility == "course"]


@dataclass
class UnderstandingRecord:
    """一次图像理解的留痕：输入/许可/模型版本/回答/判断依据/权限。"""
    kind: str
    material: ImageMaterial | None
    actor: dict
    question: str
    status: str                     # insufficient_evidence / answered
    answer: str = ""
    basis: str = ""
    model_id: str | None = None
    model_license: str | None = None
    missing: list[str] = field(default_factory=list)


def _default_vision_adapter(image_bytes, question, actor):
    """默认适配器：没有获准模型与图片本体，无法看图，返回缺件原因。"""
    return {
        "status": "insufficient_evidence",
        "answer": "",
        "basis": "",
        "model_id": None,
        "model_license": None,
        "missing": ["local_image_file", "authorized_vision_model", "model_license"],
    }


def understand(
    kind: str,
    question: str,
    actor: dict,
    case_id: str,
    vision_adapter: Callable | None = None,
) -> UnderstandingRecord:
    """处理一次图像理解请求，并留下可核对的记录。

    步骤：先验类别与权限，再取材料，最后交给视觉适配器。
    任何环节缺件都会体现在记录的 missing 字段里，不伪造回答。
    """
    if kind not in IMAGE_KINDS:
        raise ValueError(f"unknown image kind: {kind}")

    candidates = [m for m in visible_image_materials(actor)
                  if m.kind == kind and m.case_id == case_id]
    if not candidates:
        return UnderstandingRecord(
            kind=kind, material=None, actor=actor, question=question,
            status="insufficient_evidence",
            missing=["no_visible_material_for_case"],
        )

    material = candidates[0]
    adapter = vision_adapter or _default_vision_adapter
    result = adapter(None, question, actor)
    return UnderstandingRecord(
        kind=kind, material=material, actor=actor, question=question,
        status=result["status"], answer=result.get("answer", ""),
        basis=result.get("basis", ""), model_id=result.get("model_id"),
        model_license=result.get("model_license"),
        missing=list(result.get("missing", [])),
    )
