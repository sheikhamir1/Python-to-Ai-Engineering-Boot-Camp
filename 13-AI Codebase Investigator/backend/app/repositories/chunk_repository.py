from typing import Optional

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.models.code_chunk import CodeChunk
from app.models.file import File
from app.models.message_source import MessageSource


class ChunkRepository:
    """Data access for code chunks."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        file_id,
        content: str,
        language: str = "",
        start_line: int = 1,
        end_line: int = 1,
        symbol_name: Optional[str] = None,
        symbol_type: Optional[str] = None,
        chunk_metadata: Optional[dict] = None,
        embedding: Optional[list[float]] = None,
    ) -> CodeChunk:
        chunk = CodeChunk(
            file_id=file_id,
            content=content,
            language=language or "",
            symbol_name=symbol_name,
            symbol_type=symbol_type,
            start_line=start_line,
            end_line=end_line,
            chunk_metadata=chunk_metadata,
            embedding=embedding,
        )
        self.db.add(chunk)
        self.db.flush()
        return chunk

    def get_by_id(self, chunk_id) -> Optional[CodeChunk]:
        return self.db.get(CodeChunk, chunk_id)

    def get_by_file(self, file_id) -> list[CodeChunk]:
        stmt = select(CodeChunk).where(CodeChunk.file_id == file_id).order_by(CodeChunk.start_line.asc())
        return list(self.db.execute(stmt).scalars().all())

    def get_by_repository(self, repository_id) -> list[CodeChunk]:
        stmt = (
            select(CodeChunk)
            .join(File, CodeChunk.file_id == File.id)
            .where(File.repository_id == repository_id)
            .order_by(CodeChunk.start_line.asc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def delete_by_file(self, file_id) -> int:
        chunk_ids = select(CodeChunk.id).where(CodeChunk.file_id == file_id)
        self.db.execute(
            update(MessageSource)
            .where(MessageSource.chunk_id.in_(chunk_ids))
            .values(chunk_id=None)
        )
        result = self.db.execute(delete(CodeChunk).where(CodeChunk.file_id == file_id))
        self.db.flush()
        return result.rowcount or 0
