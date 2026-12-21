"""向量检索：先验模型/版本/权限，再按余弦相似度取前三。

顺序很关键：先过滤再打分，跟 05 号票"权限过滤必须在检索之前"一致——
如果先打分后过滤，被排除的材料（如教师答案）也会参与排序，可能通过分数侧信道泄露。
"""
from __future__ import annotations

from .index import VectorIndex
from .models import Chunk
from .retrieval import STAFF_ROLES

MIN_SCORE = 0.0  # 可控嵌入下只要相似度 > 0 就算命中；真模型阶段再用评测数据定阈值


def _cosine(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    """两个都是单位向量，点积即余弦相似度。"""
    return sum(x * y for x, y in zip(a, b))


def vector_search_scored(
    question: str,
    index: VectorIndex,
    actor: dict,
    case_id: str | None,
    version: int | None,
    model_id: str,
    top_k: int = 3,
    min_score: float = MIN_SCORE,
) -> list[tuple[float, Chunk]]:
    """与 vector_search 同样的过滤与打分，但保留相似度分数。

    31 号票评测需要分数来定"无依据题"的拒绝阈值：真模型下任意两句话
    余弦都可能 > 0，不能沿用 MIN_SCORE=0，否则无依据题永远误命中。
    """
    if not question or not question.strip():
        return []
    # 同版模型校验：查询模型与建索引模型不一致时，向量不可比，直接拒绝
    if model_id != index.model_id:
        return []

    question_vector = index.embedder.embed(question)
    is_staff = actor.get("role_id") in STAFF_ROLES

    scored: list[tuple[float, Chunk]] = []
    for entry in index.entries:
        chunk = entry.chunk
        # case_id/version 为 None 表示"跨全部案例"（无依据题要证明任何地方都没有支撑）
        if case_id is not None and chunk.case_id != case_id:
            continue
        if version is not None and chunk.version != version:
            continue
        if not is_staff and chunk.visibility != "course":
            continue
        score = _cosine(question_vector, entry.vector)
        if score > min_score:
            scored.append((score, chunk))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:top_k]


def vector_search(
    question: str,
    index: VectorIndex,
    actor: dict,
    case_id: str,
    version: int,
    model_id: str,
    top_k: int = 3,
) -> list[Chunk]:
    """在提问者可见的范围内，用同版模型找出与问题最相似的片段。"""
    return [
        chunk
        for _, chunk in vector_search_scored(
            question, index, actor, case_id, version, model_id, top_k
        )
    ]
