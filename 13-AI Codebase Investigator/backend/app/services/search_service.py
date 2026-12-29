import logging

from sqlalchemy.orm import Session

from app.core.logging import log_event
from app.models.project import Project
from app.repositories.chunk_repository import ChunkRepository
from app.retrieval.embeddings import EmbeddingClient
from app.retrieval.hybrid_search import hybrid_search

logger = logging.getLogger("ai_codebase_investigator")


class SearchService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.chunk_repository = ChunkRepository(db)

    def search_code(self, query: str, project_id: str | None = None) -> list:
        if not query or not project_id:
            return []
        project = self.db.get(Project, project_id)
        if not project or not project.repository_id:
            return []
        embedding_client = EmbeddingClient()
        try:
            query_vector = embedding_client.embed_query(query)
        except Exception as exc:
            logger.error("query embedding failed: %s", exc)
            return []
        try:
            chunks = hybrid_search(
                db=self.db,
                project_id=str(project_id),
                query=query,
                query_vector=query_vector,
                top_k=20,
                repository_id=str(project.repository_id),
            )
        except Exception as exc:
            logger.error("hybrid search failed: %s", exc)
            return []
        for chunk in chunks:
            if chunk.get("relevance_score") is None:
                chunk["relevance_score"] = chunk.get("combined_score", chunk.get("score"))
        log_event(
            logger,
            logging.INFO,
            "search_service.search_code",
            project_id=str(project_id),
            retrieval_count=len(chunks),
        )
        return chunks
