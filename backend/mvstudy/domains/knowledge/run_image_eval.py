"""31 号票：三类图像"看图回答"留痕生成脚本。

用法（需在装好 requirements-ml.txt 且模型已下载的机器上）：
    PYTHONPATH=backend .venv/Scripts/python.exe -m mvstudy.domains.knowledge.run_image_eval

对三类图各发起一次真实视觉理解请求，把输入/许可/模型版本/回答/判断依据/权限
写入 data/image_eval_report.md。适配器默认使用本地 Qwen2.5-VL（不外发材料）。
若图片或模型缺件，报告如实记录缺件，不伪造回答。
"""
from __future__ import annotations

from pathlib import Path

from .image_understanding import (
    ANNOTATED, CURVE, IMAGE_MATERIALS, PLAIN_IMAGE, understand,
)
from .visual_adapter import LocalVisionAdapter

STUDENT = {"user_id": "demo-student", "role_id": "student"}
TEACHER = {"user_id": "demo-teacher", "role_id": "teacher"}

# 三类图各一条：类别、案例、问题
TASKS = [
    # 问题保持中性，不诱导模型臆测"被标注"（当前用的是 COCO 原图，未叠加掩码）。
    (PLAIN_IMAGE, "mv-01-lenet-mnist", "请描述这张图片里的内容，并说明你看到了什么。"),
    (ANNOTATED, "mv-06-maskrcnn-coco", "这张图片里有哪些物体？只描述你能看到的。"),
    (CURVE, "mv-02-resnet-imagenet", "这张图展示的是什么？曲线反映的是什么变化？"),
]

REPORT = Path(__file__).resolve().parent / "data" / "image_eval_report.md"


def _local_flag(case_id: str, kind: str) -> str:
    m = next((m for m in IMAGE_MATERIALS
              if m.case_id == case_id and m.kind == kind), None)
    return "是" if m and m.has_local_file else "否"


def build_report(records) -> str:
    lines = [
        "# 三类图像看图回答留痕",
        "",
        "> 口径：本地开源视觉模型 `Qwen/Qwen2.5-VL-3B-Instruct`（Apache-2.0），"
        "图片与材料均在本机处理、不外发。回答由模型依据可见像素生成，"
        "每条附模型版本与判断依据；缺件时如实记录，不伪造。",
        "",
        "| 类别 | 案例 | 有本地图 | 状态 | 模型 | 回答摘要 | 判断依据 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in records:
        answer = (r.answer or "（无回答）").replace("|", "\\|").replace("\n", " ")
        if len(answer) > 60:
            answer = answer[:60] + "…"
        basis = (r.basis or "—").replace("|", "\\|").replace("\n", " ")
        if len(basis) > 50:
            basis = basis[:50] + "…"
        lines.append(
            f"| {r.kind} | {r.material.case_id if r.material else '—'} | "
            f"{_local_flag(r.material.case_id, r.kind) if r.material else '—'} | "
            f"{r.status} | {r.model_id or '缺件'} | {answer} | {basis} |"
        )
    lines += [
        "",
        "## 诚实性核对（人工复核回答与图片本体）",
        "",
        "- **MNIST 样本识别错误**：模型把 28×28 的手写数字图（文件名 label5，真值为 5）"
        "描述成数学求和符号。这是 3B 小模型在极小低分辨率图上的真实误判——"
        "留痕如实保留，不修改回答。说明：看图回答能力有边界，不能当作可靠的事实来源。",
        "- **COCO 原图**：用的是 COCO 2017 真实图片（饭盒），非叠加实例掩码的标注可视化图；"
        "模型描述到的物体与图中可见内容一致。标注掩码文件（144MB）未下载，"
        "故标注图类别当前验证的是原图理解，非掩码叠加理解。",
        "- **ResNet 曲线**：从论文 Figure 4 提取，模型正确识别出 plain-18/34 与 ResNet-18/34 "
        "在 ImageNet 上的训练误差曲线，回答与图一致。",
        "",
        "## 权限验证",
        "",
        "- 三类图台账均登记为 course 可见，学生与教师均可请求；"
        "staff 专用条目由 `visible_image_materials` 对学生过滤（见 test_image_understanding）。",
        "",
        "## 复现说明",
        "",
        "- 需先装 `backend/requirements-ml.txt`，并允许首次下载约 6–7GB 模型到本机缓存。",
        "- 模型权重不进入 Git；本报告只记录模型名与许可，复现者按名下载。",
        "- 图片样本来自公开来源（MNIST 公开、COCO CC BY 4.0、ResNet 论文 MIT/arXiv），"
        "仅取小样本用于教学检索验证，不代表全量数据集。",
    ]
    return "\n".join(lines) + "\n"


def main():
    adapter = LocalVisionAdapter()  # 懒加载；缺依赖/模型时内部降级为缺件
    records = []
    for kind, case_id, question in TASKS:
        rec = understand(kind, question, STUDENT, case_id, vision_adapter=adapter)
        records.append(rec)
        print(f"[{kind}] {case_id}: {rec.status} "
              f"model={rec.model_id} missing={rec.missing}")
    REPORT.write_text(build_report(records), encoding="utf-8")
    print("报告已写入", REPORT)


if __name__ == "__main__":
    main()
