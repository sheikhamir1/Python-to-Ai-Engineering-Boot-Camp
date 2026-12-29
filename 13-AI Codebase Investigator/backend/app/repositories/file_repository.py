from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.code_chunk import CodeChunk
from app.models.file import File, FileType
from app.models.message_source import MessageSource


class FileRepository:
    """Data access for indexed files."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        repository_id,
        path: str,
        language: Optional[str] = None,
        size: int = 0,
        hash: Optional[str] = None,
        file_type=FileType.other,
    ) -> File:
        file_obj = File(
            repository_id=repository_id,
            path=path,
            language=language,
            size=size,
            hash=hash,
            file_type=file_type,
        )
        self.db.add(file_obj)
        self.db.flush()
        return file_obj

    def get_by_id(self, file_id) -> Optional[File]:
        return self.db.get(File, file_id)

    def get_by_path(self, repository_id, path: str) -> Optional[File]:
        stmt = select(File).where(File.repository_id == repository_id, File.path == path)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_repository(self, repository_id) -> list[File]:
        stmt = select(File).where(File.repository_id == repository_id).order_by(File.path.asc())
        return list(self.db.execute(stmt).scalars().all())

    def _detach_message_sources(self, chunk_ids_subquery) -> None:
        """Null out message_sources.chunk_id for chunks that are about to be
        deleted (the FK has no ON DELETE rule, so this prevents violations)."""
        self.db.execute(
            update(MessageSource)
            .where(MessageSource.chunk_id.in_(chunk_ids_subquery))
            .values(chunk_id=None)
        )

    def delete(self, file_obj: File) -> None:
        chunk_ids = select(CodeChunk.id).where(CodeChunk.file_id == file_obj.id)
        self._detach_message_sources(chunk_ids)
        self.db.delete(file_obj)
        self.db.flush()

    def delete_by_repository(self, repository_id) -> int:
        files = self.get_by_repository(repository_id)
        chunk_ids = select(CodeChunk.id).join(File, CodeChunk.file_id == File.id).where(
            File.repository_id == repository_id
        )
        self._detach_message_sources(chunk_ids)
        for file_obj in files:
            self.db.delete(file_obj)
        self.db.flush()
        return len(files)
