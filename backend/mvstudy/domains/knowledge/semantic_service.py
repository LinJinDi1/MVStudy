"""正式问答的语义检索策略。

把 31 号票评测验证过的 SemanticEmbedder + build_index + vector_search_scored
接进 Q1 正式链路，消除"评测用语义、正式用关键词"两张皮。

设计要点：
  - 复用同一模型与打分函数，评测结论可直接迁移到正式问答。
  - 先过滤后打分（visibility 在 vector_search_scored 内完成），权限不泄露。
  - 模型与索引懒加载 + 进程内缓存：首次问答才载入嵌入模型，之后复用，
    避免每题都重建索引。
  - 注入点：embedder 可由外部传入，测试用假模型即可验证语义路径，无需下载权重。
"""
from __future__ import annotations

from typing import Any

from .index import build_index
from .vector_search import vector_search_scored

# 与 31 号票 data/eval_report.md 的拒绝阈值一致：低于它视为无依据。
DEFAULT_MIN_SCORE = 0.45

_EMBEDDER: Any = None
_INDEX_CACHE: dict[int, Any] = {}


def get_embedder(embedder: Any = None) -> Any:
    """取嵌入器：外部注入优先，否则懒加载默认语义模型（进程内单例）。"""
    if embedder is not None:
        return embedder
    global _EMBEDDER
    if _EMBEDDER is None:
        from .semantic_embedding import SemanticEmbedder

        _EMBEDDER = SemanticEmbedder()
    return _EMBEDDER


def semantic_retrieve(
    question: str,
    materials: list,
    actor: dict,
    *,
    embedder: Any = None,
    min_score: float = DEFAULT_MIN_SCORE,
    top_k: int = 3,
) -> list[tuple[float, Any]]:
    """在提问者可见范围内用语义相似度取前 top_k，返回 (score, chunk)。

    case_id/version 传 None 表示跨全部案例（正式问答不按案例收窄）；
    权限过滤仍由 vector_search_scored 按 visibility 完成。
    """
    emb = get_embedder(embedder)
    key = id(materials)
    index = _INDEX_CACHE.get(key)
    if index is None or index.model_id != emb.model_id:
        index = build_index(materials, emb)
        _INDEX_CACHE[key] = index
    return vector_search_scored(
        question,
        index,
        actor,
        case_id=None,
        version=None,
        model_id=emb.model_id,
        top_k=top_k,
        min_score=min_score,
    )
