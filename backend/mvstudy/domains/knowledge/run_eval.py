"""31 号票：在真实讲义正文上生成关键词 / 哈希 / 语义三方案对照报告。

运行：
  # 有语义模型（需先下载，国内可用 HF_ENDPOINT=https://hf-mirror.com）
  HF_ENDPOINT=https://hf-mirror.com PYTHONPATH=backend .venv/Scripts/python.exe \
      -m mvstudy.domains.knowledge.run_eval

  # 无语义模型时只跑关键词与哈希（报告会明确写「语义未验证」）
  PYTHONPATH=backend .venv/Scripts/python.exe -m mvstudy.domains.knowledge.run_eval --no-semantic

输出：data/eval_report.md（可复算：每次运行覆盖，含模型 id 与阈值）
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"


def _fmt_scores(scores):
    return ", ".join(f"{s:.3f}" for s in scores) if scores else "—"


def build_markdown(result: dict) -> str:
    reports = result["reports"]
    questions = result["questions"]
    order = ["keyword", "hash", "semantic"]
    names = {"keyword": "关键词检索", "hash": "字面哈希向量", "semantic": "语义向量模型"}
    active = [s for s in order if s in reports]
    lines = [
        "# 31 号票 · 真实课程材料检索对照评测",
        "",
        f"- 生成时间：{datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')}",
        f"- 语料：2 号交付的 15 个真实案例，切出 {result['chunk_count']} 个讲义片段",
        f"- 评测集：{result['question_count']} 题（按七段知识点 7 类各 5 题 + 无依据 5 题）",
        f"- 向量阈值 min_score：{result['min_score']}",
        f"- 模型标识：hash={result['model_ids']['hash']}；"
        f"semantic={result['model_ids'].get('semantic') or '未加载'}",
        "",
        "> **口径声明**：出处是真实的（每题指向 cases.md 的真实片段），但题目由本项目",
        "> 围绕正文构造，不是课程方标注的 gold set。命中率反映「能否定位到出处」，",
        "> 不等于「回答表述的忠实度」。真正的标注题与获准视觉模型仍缺件。",
        "",
        "## 汇总（有出处题 top-3 命中 / 分母，目标 ≥80%）",
        "",
        "| 方案 | 有出处命中 | 分母 | 命中率 | 无依据正确拒绝 |",
        "|---|---|---|---|---|",
    ]
    for scheme in active:
        s = reports[scheme]["summary"]
        lines.append(
            f"| {names[scheme]} | {s['grounded_hits']} | {s['grounded_total']} | "
            f"{s['grounded_rate']:.0%} | {s['no_basis_rejected']}/{s['no_basis_total']} |"
        )

    lines += [
        "", "## 分类明细（命中数/分母）", "",
        "| 类别 | " + " | ".join(names[s] for s in active) + " |",
        "|---|---|" + "---|" * len(active),
    ]
    kinds = list(reports["keyword"]["by_kind"].keys())
    for kind in kinds:
        cells = []
        for scheme in active:
            bucket = reports[scheme]["by_kind"].get(kind, {})
            grounded = bucket.get("total", 0) - bucket.get("no_basis", 0)
            cells.append(
                f"{bucket.get('hits', 0)}/{grounded} ({bucket.get('rate', 0):.0%})"
            )
        lines.append(f"| {kind} | " + " | ".join(cells) + " |")

    lines += [
        "", "## 逐题明细（命中/拒绝 + 各方案 top-3 相似度）", "",
        "| # | 类别 | 问题 | " + " | ".join(names[s] for s in active) + " |",
        "|---|---|---|" + "---|" * len(active),
    ]
    for i, q in enumerate(questions, 1):
        cells = []
        for scheme in active:
            d = reports[scheme]["details"][i - 1]
            mark = "拒绝✓" if d["rejected"] else ("命中✓" if d["hit"] else "✗")
            cells.append(f"{mark} [{_fmt_scores(d['top_scores'])}]")
        lines.append(
            f"| {i} | {q['kind']} | {q['question']} | " + " | ".join(cells) + " |"
        )

    semantic_line = (
        "- 语义方案已加载：以汇总表命中率与逐题 top_scores 为准，本脚本不预设结论。"
        if "semantic" in reports else
        "- 语义模型未加载：本次只验证关键词与字面哈希，语义优势未验证。"
    )
    lines += [
        "", "## 结论与未决", "",
        semantic_line,
        "- 无依据题的正确行为是「拒绝」（top-3 为空）；各方案在阈值下的拒绝数见汇总表。",
        "- 图像理解（普通图片/标注图/训练曲线）：无图片文件本体与获准视觉模型，"
        "当前按缺件返回 insufficient_evidence，见 image_understanding.py。",
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-semantic", action="store_true", help="不加载语义模型")
    parser.add_argument("--min-score", type=float, default=0.35,
                        help="向量方案拒绝阈值（默认 0.35）")
    args = parser.parse_args(argv)

    from .chunking import chunk_material
    from .course_data import cases_to_materials, parse_course_data
    from .course_eval_set import QUESTIONS
    from .course_evaluation import compare
    from .embedding import ControlledEmbedder

    materials = cases_to_materials(parse_course_data(DATA_DIR))
    chunk_count = sum(len(chunk_material(m)) for m in materials)
    hash_embedder = ControlledEmbedder()
    student = {"user_id": "s1", "role_id": "student"}

    semantic = None
    if not args.no_semantic:
        try:
            from .semantic_embedding import SemanticEmbedder
            semantic = SemanticEmbedder()
        except Exception as exc:  # noqa: BLE001 - 环境缺依赖/模型时降级并如实标注
            print(f"[warn] 语义模型不可用，降级为关键词/哈希两方案：{exc}", file=sys.stderr)

    result = compare(
        QUESTIONS, materials, student, hash_embedder, semantic,
        min_score=args.min_score, top_k=3,
    )
    result["questions"] = QUESTIONS
    result["chunk_count"] = chunk_count
    result["question_count"] = len(QUESTIONS)

    out = DATA_DIR / "eval_report.md"
    out.write_text(build_markdown(result), encoding="utf-8")
    print(f"报告已写入 {out}")
    for scheme, rep in result["reports"].items():
        s = rep["summary"]
        print(f"  {scheme}: 命中 {s['grounded_hits']}/{s['grounded_total']} "
              f"({s['grounded_rate']:.0%}), 无依据拒绝 {s['no_basis_rejected']}/{s['no_basis_total']}")


if __name__ == "__main__":
    main()
