from typing import Sequence
def rerank(query: str, candidates: list[dict], top_k: int = 10) -> list[dict]:
    if not candidates:
        return []
    query_terms = set(query.lower().split())
    scored = []
    for candidate in candidates:
        score = candidate.get("combined_score", candidate.get("score", 0.0))
        content = candidate.get("content", "")
        symbol = candidate.get("symbol_name") or ""
        content_terms = set(content.lower().split())
        symbol_terms = set(symbol.lower().split())
        overlap = len(query_terms & (content_terms | symbol_terms))
        boost = overlap * 0.05
        scored.append({**candidate, "rerank_score": score + boost})
    scored.sort(key=lambda x: x["rerank_score"], reverse=True)
    return scored[:top_k]