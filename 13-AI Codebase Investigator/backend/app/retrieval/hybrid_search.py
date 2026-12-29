import logging

from app.core.logging import log_event
from app.retrieval.keyword_search import keyword_search
from app.retrieval.vector_search import vector_search

logger = logging.getLogger("ai_codebase_investigator")


def hybrid_search(
    db,
    project_id: str,
    query: str,
    query_vector: list[float],
    top_k: int = 20,
    repository_id: str | None = None,
    vector_weight: float | None = None,
    keyword_weight: float | None = None,
) -> list[dict]:
    v_weight = vector_weight if vector_weight is not None else 0.6
    k_weight = keyword_weight if keyword_weight is not None else 0.4
    vector_results = vector_search(db, project_id, query_vector, top_k=top_k * 2, repository_id=repository_id)
    keyword_results = keyword_search(db, project_id, query, top_k=top_k * 2, repository_id=repository_id)
    merged = _merge_results(vector_results, keyword_results, v_weight, k_weight)
    log_event(
        logger,
        logging.INFO,
        "hybrid_search",
        project_id=project_id,
        retrieval_count=len(merged),
    )
    return merged[:top_k]


def _normalization_max(results: list[dict]) -> float:
    best = max((r["score"] for r in results), default=0.0)
    return best if best > 0 else 1.0


def _merge_results(
    vector_results: list[dict],
    keyword_results: list[dict],
    vector_weight: float,
    keyword_weight: float,
) -> list[dict]:
    max_vector = _normalization_max(vector_results)
    max_keyword = _normalization_max(keyword_results)
    merged: dict[str, dict] = {}
    for rank, item in enumerate(vector_results, start=1):
        chunk_id = item["chunk_id"]
        norm_score = max(item["score"], 0.0) / max_vector
        merged[chunk_id] = {
            **item,
            "vector_score": norm_score,
            "keyword_score": 0.0,
            "combined_score": norm_score * vector_weight,
            "vector_rank": rank,
            "keyword_rank": None,
        }
    for rank, item in enumerate(keyword_results, start=1):
        chunk_id = item["chunk_id"]
        norm_score = max(item["score"], 0.0) / max_keyword
        if chunk_id in merged:
            existing = merged[chunk_id]
            existing["keyword_score"] = norm_score
            existing["combined_score"] = existing["vector_score"] * vector_weight + norm_score * keyword_weight
            existing["keyword_rank"] = rank
        else:
            merged[chunk_id] = {
                **item,
                "vector_score": 0.0,
                "keyword_score": norm_score,
                "combined_score": norm_score * keyword_weight,
                "vector_rank": None,
                "keyword_rank": rank,
            }
    return sorted(merged.values(), key=lambda x: x["combined_score"], reverse=True)
