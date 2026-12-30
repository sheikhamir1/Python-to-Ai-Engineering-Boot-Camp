import os
import re
import math
import time
import requests
from typing import List, Dict, Any, Tuple
from dotenv import load_dotenv
from src.state.schemas import ResearchState
from src.utils.logger import (
    log,
    log_process_start,
    log_process_end,
    log_error,
)
from src.utils.checkpoint import save_checkpoint

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/embed")
OLLAMA_EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "qwen3-embedding:0.6b")

# Max characters per text to prevent 400 errors from Ollama
# qwen3-embedding has 32K context, but we cap at 4000 chars (~1000 tokens) for safety
MAX_TEXT_CHARS = 4000


def _normalize_ref(ref: str) -> str:
    """Normalize canonical reference for grouping."""
    if not ref:
        return ""
    normalized = re.sub(r"[^\w\s]", "", ref.lower())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def _is_specific_ref(ref: str) -> bool:
    """Check if a canonical reference is specific enough (contains a hadith/verse number)."""
    if not ref:
        return False
    return any(c.isdigit() for c in ref)


def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Compute cosine similarity between two dense embedding vectors."""
    if len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(x * y for x, y in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(x * x for x in vec_a))
    norm_b = math.sqrt(sum(x * x for x in vec_b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _merge_block_group(group: List[dict]) -> dict:
    """Merge a group of duplicate blocks into one block."""
    base = dict(group[0])

    verbatims = [b.get("verbatim", "") for b in group if b.get("verbatim")]
    unique_verbatims = []
    for v in verbatims:
        if v and v not in unique_verbatims:
            unique_verbatims.append(v)

    if len(unique_verbatims) > 1:
        combined = "\n\n".join(unique_verbatims)
        base["verbatim"] = combined
    else:
        base["verbatim"] = unique_verbatims[0] if unique_verbatims else ""

    claims = [b.get("claim", "") for b in group if b.get("claim")]
    unique_claims = []
    for c in claims:
        if c and c not in unique_claims:
            unique_claims.append(c)
    base["claim"] = " | ".join(unique_claims)

    source_urls = []
    source_titles = []
    for b in group:
        url = b.get("source_url", "")
        title = b.get("source_title", "")
        if url and url not in source_urls:
            source_urls.append(url)
        if title and title not in source_titles:
            source_titles.append(title)

    base["source_url"] = source_urls[0] if source_urls else ""
    base["source_title"] = source_titles[0] if source_titles else ""
    base["all_source_urls"] = source_urls
    base["all_source_titles"] = source_titles
    base["merge_count"] = len(group)

    best_ref = max([b.get("canonical_ref", "") for b in group], key=len, default="")
    base["canonical_ref"] = best_ref

    best_subtopic = max([b.get("subtopic_label", "") for b in group], key=len, default="")
    base["subtopic_label"] = best_subtopic

    return base


def _deduplicate_by_canonical_ref(blocks: List[dict]) -> Tuple[List[dict], List[dict]]:
    """Group blocks by normalized canonical_ref. Only groups blocks with specific refs."""
    ref_groups: Dict[str, List[dict]] = {}
    singletons: List[dict] = []

    for block in blocks:
        ref = _normalize_ref(block.get("canonical_ref", ""))
        if ref and _is_specific_ref(ref):
            if ref not in ref_groups:
                ref_groups[ref] = []
            ref_groups[ref].append(block)
        else:
            singletons.append(block)

    merged: List[dict] = []
    for ref, group in ref_groups.items():
        if len(group) == 1:
            merged.append(group[0])
        else:
            merged.append(_merge_block_group(group))

    return merged, singletons


def _get_ollama_embeddings(texts: List[str], model_name: str, batch_size: int = 20) -> List[List[float]]:
    """Get embeddings from Ollama REST API with truncation and error handling.

    - Truncates texts longer than MAX_TEXT_CHARS to prevent 400 errors
    - Retries failed batches with smaller batch sizes
    - Skips texts that can't be embedded (returns zero vector)
    """
    all_embeddings = []
    total_batches = (len(texts) + batch_size - 1) // batch_size

    log(f"Ollama Embedding: {len(texts)} texts -> {total_batches} batches of {batch_size}", "STEP")

    # Truncate long texts to prevent 400 errors
    truncated_texts = []
    for t in texts:
        if len(t) > MAX_TEXT_CHARS:
            truncated_texts.append(t[:MAX_TEXT_CHARS])
        else:
            truncated_texts.append(t)

    for batch_idx in range(total_batches):
        start = batch_idx * batch_size
        end = min(start + batch_size, len(texts))
        batch_texts = truncated_texts[start:end]

        # Try the batch, with fallback to smaller batches on 400 errors
        batch_embeddings = None
        try:
            response = requests.post(
                OLLAMA_URL,
                json={"model": model_name, "input": batch_texts},
                timeout=120,
            )
            response.raise_for_status()
            data = response.json()
            embeddings = data.get("embeddings", [])
            if len(embeddings) == len(batch_texts):
                batch_embeddings = embeddings
            else:
                log_error(
                    Exception(f"Embedding count mismatch: got {len(embeddings)}, expected {len(batch_texts)}"),
                    f"Ollama batch {batch_idx + 1}",
                )
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 400:
                # 400 Bad Request — likely a text too long or invalid
                # Retry with smaller batches (1 text at a time)
                log(f"Ollama batch {batch_idx + 1} got 400, retrying with smaller batches", "WARN")
                batch_embeddings = []
                for i, text in enumerate(batch_texts):
                    try:
                        resp = requests.post(
                            OLLAMA_URL,
                            json={"model": model_name, "input": [text]},
                            timeout=120,
                        )
                        resp.raise_for_status()
                        data = resp.json()
                        embs = data.get("embeddings", [])
                        if len(embs) == 1:
                            batch_embeddings.append(embs[0])
                        else:
                            # Can't embed this text — use zero vector
                            log_error(Exception(f"Failed to embed text {start + i}"), f"Ollama single text")
                            batch_embeddings.append([0.0] * 1024)
                    except Exception as e2:
                        log_error(e2, f"Ollama single text {start + i} failed")
                        # Use zero vector as fallback
                        batch_embeddings.append([0.0] * 1024)
            else:
                log_error(e, f"Ollama embedding batch {batch_idx + 1} failed")
                raise
        except Exception as e:
            log_error(e, f"Ollama embedding batch {batch_idx + 1} failed")
            raise

        if batch_embeddings is None:
            raise Exception(f"Failed to get embeddings for batch {batch_idx + 1}")

        all_embeddings.extend(batch_embeddings)

        log(f"Ollama batch {batch_idx + 1}/{total_batches} complete ({len(all_embeddings)}/{len(texts)} embeddings)", "STEP")

    if len(all_embeddings) != len(texts):
        raise Exception(f"Embedding count mismatch: got {len(all_embeddings)}, expected {len(texts)}")

    return all_embeddings


def _deduplicate_by_embedding_similarity(
    blocks: List[dict],
    threshold: float = 0.95,
) -> List[dict]:
    """Deduplicate blocks by Ollama embedding cosine similarity.

    Uses local Ollama embedding model — no API rate limits, no waiting needed.
    Texts are truncated to MAX_TEXT_CHARS to prevent 400 errors.
    Failed embeddings use zero vectors (won't match anything).

    Args:
        blocks: List of atomic block dicts.
        threshold: Cosine similarity threshold (default 0.95 for high accuracy).

    Returns:
        List of deduped blocks.
    """
    if len(blocks) <= 1:
        return blocks

    import numpy as np

    texts = [b.get("verbatim", "") or b.get("claim", "") for b in blocks]

    log(f"Ollama Embedding: model={OLLAMA_EMBEDDING_MODEL}, texts={len(texts)}", "STEP")

    # Get embeddings from Ollama (no rate limits, runs locally)
    embedding_vectors = _get_ollama_embeddings(texts, OLLAMA_EMBEDDING_MODEL, batch_size=20)

    # Find duplicate clusters using union-find
    parent = list(range(len(blocks)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: int, y: int) -> None:
        px, py = find(x), find(y)
        if px != py:
            parent[px] = py

    # Compare all pairs using numpy vectorized cosine similarity
    vectors = np.array(embedding_vectors, dtype=np.float32)
    # Normalize vectors (L2 norm)
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1.0  # avoid division by zero
    normalized = vectors / norms
    # Cosine similarity matrix: (n, n)
    sim_matrix = normalized @ normalized.T
    # Find pairs above threshold (upper triangle only, i < j)
    rows, cols = np.where(np.triu(sim_matrix, k=1) >= threshold)
    for i, j in zip(rows.tolist(), cols.tolist()):
        union(i, j)

    # Group by root
    clusters: Dict[int, List[int]] = {}
    for idx in range(len(blocks)):
        root = find(idx)
        if root not in clusters:
            clusters[root] = []
        clusters[root].append(idx)

    # Merge each cluster
    merged: List[dict] = []
    for indices in clusters.values():
        if len(indices) == 1:
            merged.append(blocks[indices[0]])
        else:
            group = [blocks[idx] for idx in indices]
            merged.append(_merge_block_group(group))

    return merged


def dedup_merge_node(state: ResearchState) -> dict:
    """Phase 2: Semantic Deduplication + Multi-source Merging.

    Takes all atomic_blocks, deduplicates them by:
    1. Exact canonical_ref grouping (fast path, only specific refs with numbers)
    2. Local Ollama embedding cosine similarity clustering (0.95 threshold)

    Uses Ollama embedding model (qwen3-embedding:0.6b or nomic-embed-text:latest).
    No API rate limits — runs locally on GPU/CPU.

    Texts are truncated to MAX_TEXT_CHARS (4000 chars) to prevent 400 errors.
    Failed embeddings use zero vectors (won't match anything).

    Merges duplicate blocks: keeps verbatim once, combines unique commentary, merges citations.
    """
    log_process_start(
        "dedup_merge_node", f"blocks={len(state.get('atomic_blocks', []))}"
    )

    # --- CHECKPOINT: Skip if already completed ---
    run_id = state.get("run_id", "unknown")
    if state.get("deduped_blocks"):
        log(f"Dedup Merge: SKIPPED (already completed, {len(state['deduped_blocks'])} blocks)", "STEP")
        return state

    atomic_blocks = state.get("atomic_blocks", [])
    if not atomic_blocks:
        log("Dedup Merge: no atomic blocks to process", "STEP")
        log_process_end("dedup_merge_node", "no_blocks")
        return {
            **state,
            "deduped_blocks": [],
        }

    log(f"Dedup Merge: starting with {len(atomic_blocks)} atomic blocks", "STEP")
    log(f"Dedup Merge: using Ollama embedding model={OLLAMA_EMBEDDING_MODEL}", "STEP")

    # Step 1: Deduplicate by exact canonical_ref
    canonical_merged, singletons = _deduplicate_by_canonical_ref(atomic_blocks)
    log(
        f"Dedup Merge: after canonical_ref grouping: {len(canonical_merged)} groups + {len(singletons)} singletons",
        "RESULT",
    )

    # Step 2: Combine all remaining blocks for similarity dedup
    all_remaining = canonical_merged + singletons
    log(f"Dedup Merge: {len(all_remaining)} blocks for similarity dedup", "STEP")

    # Step 3: Deduplicate by Ollama embedding similarity
    deduped_blocks = _deduplicate_by_embedding_similarity(
        all_remaining, threshold=0.95
    )
    log(f"Dedup Merge: after similarity dedup: {len(deduped_blocks)} blocks", "RESULT")

    # Log merge stats
    total_original = len(atomic_blocks)
    total_final = len(deduped_blocks)
    reduction = total_original - total_final
    log(
        f"Dedup Merge: removed {reduction} duplicate blocks ({reduction/total_original*100:.1f}% reduction)",
        "RESULT",
    )

    log_process_end("dedup_merge_node", f"deduped_blocks={len(deduped_blocks)}")

    new_state = {
        **state,
        "deduped_blocks": deduped_blocks,
        "atomic_blocks": [],  # Clear atomic_blocks after dedup - no longer needed downstream
    }

    # --- CHECKPOINT: Save state after completion ---
    save_checkpoint(run_id, "dedup_merge", new_state)

    return new_state
