import hashlib
import logging
import os
import time
from pathlib import Path
from typing import Callable, Optional

from app.ingestion.chunking import chunk_file
from app.ingestion.discovery import discover_files
from app.ingestion.filtering import detect_language, get_file_type, should_index_file
from app.ingestion.metadata import create_chunk_metadata
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.file_repository import FileRepository
from app.retrieval.embeddings import EmbeddingClient

logger = logging.getLogger("ai_codebase_investigator")

_MAX_RETRIES = 3
_INITIAL_BACKOFF = 3


def _safe_rel_path(repo_path: str, file_path: str) -> str:
    base = Path(repo_path).resolve()
    target = Path(file_path).resolve()
    try:
        rel = target.relative_to(base)
    except ValueError:
        raise ValueError("Path traversal detected.")
    return str(rel).replace("\\", "/")


def ingest_repository(
    repo_path: str,
    repository_id: str,
    project_id: str,
    db,
    max_file_size: int = 1_048_576,
    progress_callback: Optional[Callable[[int, int], None]] = None,
) -> dict:
    file_repo = FileRepository(db)
    chunk_repo = ChunkRepository(db)
    embedding_client = EmbeddingClient()

    files_total = 0
    files_processed = 0
    chunks_created = 0

    # Full re-index semantics: wipe previously indexed files (and their chunks)
    # for this repository so no stale data survives from an older snapshot.
    file_repo.delete_by_repository(repository_id)

    all_files = list(discover_files(repo_path))
    files_total = len(all_files)
    if progress_callback:
        progress_callback(0, files_total)

    for file_path in all_files:
        try:
            size = _get_file_size(file_path)
            if not should_index_file(file_path, size, max_file_size):
                continue
            rel_path = _safe_rel_path(repo_path, file_path)
            language = detect_language(file_path)
            file_type = get_file_type(language)
            content = _read_file(file_path)
            content_hash = _hash_content(content)

            existing = file_repo.get_by_path(repository_id, rel_path)
            if existing:
                file_repo.delete(existing)
                db.flush()

            file_obj = file_repo.create(
                repository_id=repository_id,
                path=rel_path,
                language=language,
                size=size,
                hash=content_hash,
                file_type=file_type,
            )
            files_processed += 1

            chunks = chunk_file(rel_path, content, language)
            chunk_texts = [str(chunk["content"]) for chunk in chunks]
            embeddings = _generate_embeddings_with_retry(embedding_client, chunk_texts, rel_path)
            for i, chunk in enumerate(chunks):
                chunk_metadata = create_chunk_metadata(
                    file_path=rel_path,
                    language=language,
                    symbol_name=chunk.get("symbol_name"),
                    symbol_type=chunk.get("symbol_type"),
                    start_line=chunk["start_line"],
                    end_line=chunk["end_line"],
                )
                chunk_embedding = embeddings[i] if i < len(embeddings) else None
                chunk_repo.create(
                    file_id=file_obj.id,
                    content=chunk["content"],
                    language=language,
                    start_line=chunk["start_line"],
                    end_line=chunk["end_line"],
                    symbol_name=chunk.get("symbol_name"),
                    symbol_type=chunk.get("symbol_type"),
                    chunk_metadata=chunk_metadata,
                    embedding=chunk_embedding,
                )
                chunks_created += 1
            db.flush()
            if progress_callback:
                progress_callback(files_processed, files_total)
        except Exception as exc:
            # One unreadable/invalid file must not kill the whole index run.
            logger.warning("skipping file %s: %s", file_path, exc)
            db.rollback()
            continue

    return {
        "files_total": files_total,
        "files_processed": files_processed,
        "chunks_created": chunks_created,
    }


def _generate_embeddings_with_retry(
    embedding_client: EmbeddingClient,
    chunk_texts: list[str],
    rel_path: str,
) -> list[list[float] | None]:
    if not chunk_texts:
        return []
    for attempt in range(_MAX_RETRIES):
        try:
            embeddings = embedding_client.embed_texts(chunk_texts)
            for emb in embeddings:
                if not emb:
                    raise ValueError("Empty embedding returned")
            return embeddings
        except Exception as exc:
            logger.warning(
                "embedding attempt %s/%s failed for %s: %s", attempt + 1, _MAX_RETRIES, rel_path, exc
            )
            if attempt < _MAX_RETRIES - 1:
                backoff = _INITIAL_BACKOFF * (2 ** attempt)
                time.sleep(backoff)
            else:
                logger.error("all embedding retries exhausted for %s; storing chunks without embeddings", rel_path)
                return [None] * len(chunk_texts)
    return [None] * len(chunk_texts)


def _get_file_size(file_path: str) -> int:
    try:
        return os.path.getsize(file_path)
    except OSError:
        return 0


def _read_file(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def _hash_content(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()
