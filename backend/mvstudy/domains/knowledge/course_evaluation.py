"""31 号票：在真实课程材料上对照关键词 / 字面哈希向量 / 语义向量三套方案。

与 21 号票 evaluation.py 的区别：
  - 21 号票：自制材料、单一 case_id、哈希替身，只验证"评测流程能跑"。
  - 31 号票：真实案例正文、每题带自己的 case_id+version、可插入真语义模型，
             并给向量方案加拒绝阈值，让"无依据题"能真正被拒绝。

能证明什么：在真实讲义正文上，语义模型相对关键词/字面哈希的 top-3 命中
差异，以及无依据题的拒绝情况。
不能证明什么：题目是本项目围绕正文构造的，不是课程方标注 gold set；
              命中率只反映"材料中能否定位到出处"，不等于回答表述忠实度。
"""
from __future__ import annotations

from typing import Any

from .index import build_index
from .retrieval import search
from .vector_search import vector_search_scored


def _hit(scored: list[tuple[float, Any]], expected: dict | None) -> bool:
    """有出处题：top-3 里是否出现 expected 的材料+定位。"""
    if expected is None:
        return False
    for _, chunk in scored:
        if chunk.material_id != expected["material_id"]:
            continue
        locator = expected.get("locator")
        if locator is None or locator in chunk.locator:
            return True
    return False


def _rejected(scored: list[tuple[float, Any]], expected: dict | None) -> bool:
    """无依据题：检索结果为空（低于阈值）才算正确拒绝。"""
    return expected is None and not scored


def _summarize(details: list[dict]) -> dict[str, Any]:
    grounded = [d for d in details if d["expected"] is not None]
    no_basis = [d for d in details if d["expected"] is None]
    return {
        "grounded_total": len(grounded),
        "grounded_hits": sum(int(d["hit"]) for d in grounded),
        "grounded_rate": (
            round(sum(int(d["hit"]) for d in grounded) / len(grounded), 3)
            if grounded else 0.0
        ),
        "no_basis_total": len(no_basis),
        "no_basis_rejected": sum(int(d["rejected"]) for d in no_basis),
        "supported_and_hit": sum(
            int(d["hit"]) for d in grounded
        ),  # 命中即视为回答有真实出处支撑
    }


def _by_kind(details: list[dict]) -> dict[str, dict]:
    buckets: dict[str, dict] = {}
    for d in details:
        b = buckets.setdefault(
            d["kind"], {"total": 0, "hits": 0, "rejected": 0, "no_basis": 0}
        )
        b["total"] += 1
        if d["expected"] is None:
            b["no_basis"] += 1
            b["rejected"] += int(d["rejected"])
        else:
            b["hits"] += int(d["hit"])
    for b in buckets.values():
        b["rate"] = (
            round(b["hits"] / (b["total"] - b["no_basis"]), 3)
            if b["total"] > b["no_basis"] else 0.0
        )
    return buckets


def _keyword_scored(question, materials, actor, case_id, top_k):
    """关键词方案：复用 21 号票的 search，包装成 (score, chunk) 统一结构。

    search 自带 MIN_SCORE=0.3 的命中线；无依据题（case_id=None）时在全部
    材料上搜，仍必须过 0.3 才算命中。
    """
    scope = [m for m in materials if m.case_id == case_id] if case_id else materials
    hits = search(question, scope, actor, top_k=top_k)
    return [(1.0, chunk) for _, chunk in hits]


def evaluate_scheme(
    questions: list[dict],
    materials: list[Any],
    actor: dict,
    scheme: str,
    embedder: Any | None = None,
    min_score: float = 0.0,
    top_k: int = 3,
) -> dict[str, Any]:
    """跑单一方案，返回逐题明细 + 分类统计 + 汇总。

    scheme:
      - "keyword"  : 字面 n-gram，走 retrieval.search（自带 0.3 命中线）
      - "hash"     : 字面哈希嵌入（受控替身）
      - "semantic" : 语义嵌入模型（embedder 必填）
    min_score 是向量方案的拒绝阈值：低于它的相似度不算命中，无依据题据此拒绝。

    有出处题带 case_id/version，只在自己案例版本内检索；
    无依据题不带 case_id，跨全部材料检索以证明"任何地方都无支撑"。
    """
    if scheme not in {"keyword", "hash", "semantic"}:
        raise ValueError(f"unknown scheme: {scheme}")
    if scheme in {"hash", "semantic"} and embedder is None:
        raise ValueError(f"{scheme} scheme requires an embedder")

    index = build_index(materials, embedder) if embedder is not None else None
    details: list[dict[str, Any]] = []

    for item in questions:
        question = item["question"]
        case_id = item.get("case_id")       # None = 跨全部案例
        version = item.get("version")       # None = 不限版本
        expected = item.get("expected")

        if scheme == "keyword":
            scored = _keyword_scored(question, materials, actor, case_id, top_k)
        else:
            scored = vector_search_scored(
                question, index, actor, case_id, version, embedder.model_id,
                top_k=top_k, min_score=min_score,
            )

        details.append({
            "question": question,
            "kind": item["kind"],
            "case_id": case_id,
            "expected": expected,
            "hit": _hit(scored, expected),
            "rejected": _rejected(scored, expected),
            "top_scores": [round(s, 3) for s, _ in scored],
        })

    return {
        "scheme": scheme,
        "details": details,
        "by_kind": _by_kind(details),
        "summary": _summarize(details),
    }


def compare(
    questions: list[dict],
    materials: list[Any],
    actor: dict,
    hash_embedder: Any,
    semantic_embedder: Any | None = None,
    min_score: float = 0.0,
    top_k: int = 3,
) -> dict[str, Any]:
    """跑关键词 / 哈希 / 语义（若提供）三套方案并并排汇总。"""
    reports = {
        "keyword": evaluate_scheme(questions, materials, actor, "keyword", top_k=top_k),
        "hash": evaluate_scheme(
            questions, materials, actor, "hash", hash_embedder,
            min_score=min_score, top_k=top_k,
        ),
    }
    if semantic_embedder is not None:
        reports["semantic"] = evaluate_scheme(
            questions, materials, actor, "semantic", semantic_embedder,
            min_score=min_score, top_k=top_k,
        )
    return {
        "reports": reports,
        "model_ids": {
            "hash": hash_embedder.model_id,
            "semantic": getattr(semantic_embedder, "model_id", None),
        },
        "min_score": min_score,
    }
