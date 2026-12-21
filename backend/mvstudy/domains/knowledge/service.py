"""Q1 服务：把检索结果包装成带出处的回答。

检索策略：默认语义检索（31 号票验证过的模型），关键词检索保留为可注入的
降级路径，用于无 ML 依赖环境或旧测试。两种策略共用同一套权限过滤与引用装配。
"""
from .retrieval import search

# 正式问答默认走语义；部署环境可在 app.extensions["knowledge_retriever"] 覆盖为 keyword。
DEFAULT_RETRIEVER = "semantic"


def _retrieve(question, materials, actor, retriever):
    """按策略取回 (score, chunk) 列表；score 仅用于排序，不进入回答。"""
    if retriever == "keyword":
        # search() 已返回 (score, chunk) 列表，直接透传。
        return search(question, materials, actor)
    from .semantic_service import semantic_retrieve

    return semantic_retrieve(question, materials, actor)


def answer_question(question, materials, actor, retriever=DEFAULT_RETRIEVER):
    """回答一个问题，返回 status / answer / citations / retriever。"""
    if not question or not question.strip():
        raise ValueError("empty_question")

    hits = _retrieve(question, materials, actor, retriever)
    if not hits:
        return {
            "status": "insufficient_evidence",
            "answer": "课程材料中未找到与该问题相关的依据。",
            "citations": [],
            "retriever": retriever,
        }

    answer = "\n\n".join(chunk.content for _, chunk in hits)
    citations = [
        {"material_id": chunk.material_id, "locator": chunk.locator}
        for _, chunk in hits
    ]
    return {
        "status": "answered",
        "answer": answer,
        "citations": citations,
        "retriever": retriever,
    }