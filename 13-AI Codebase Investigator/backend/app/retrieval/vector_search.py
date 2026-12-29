from typing import Optional
from uuid import UUID as UUIDType

from sqlalchemy.orm import Session

from app.models.code_chunk import CodeChunk
from app.models.file import File
from app.models.project import Project
from app.models.repository import Repository


def vector_search(
    db: Session,
    project_id: UUIDType,
    query_vector: list[float],
    top_k: int = 20,
    repository_id: Optional[UUIDType] = None,
) -> list[dict]:
    if not query_vector:
        return []
    # pgvector cosine distance: 0.0 = identical, larger = less similar.
    distance = CodeChunk.embedding.cosine_distance(query_vector)
    # Expose a similarity score where HIGHER is better (1.0 - distance).
    similarity = (1.0 - distance).label("score")
    query = (
        db.query(
            CodeChunk.id,
            CodeChunk.file_id,
            CodeChunk.content,
            CodeChunk.language,
            CodeChunk.symbol_name,
            CodeChunk.symbol_type,
            CodeChunk.start_line,
            CodeChunk.end_line,
            CodeChunk.chunk_metadata,
            File.path.label("file_path"),
            similarity,
        )
        .join(File, CodeChunk.file_id == File.id)
        .join(Repository, File.repository_id == Repository.id)
        .join(Project, Repository.project_id == Project.id)
        .filter(Project.id == project_id)
        .filter(CodeChunk.embedding.is_not(None))
    )
    if repository_id:
        query = query.filter(Repository.id == repository_id)
    query = query.order_by(distance.asc()).limit(top_k)
    rows = query.all()
    return [_row_to_dict(r) for r in rows]


def _row_to_dict(row) -> dict:
    return {
        "chunk_id": str(row.id),
        "file_id": str(row.file_id),
        "file_path": row.file_path,
        "content": row.content,
        "language": row.language,
        "symbol_name": row.symbol_name,
        "symbol_type": row.symbol_type,
        "start_line": row.start_line,
        "end_line": row.end_line,
        "chunk_metadata": row.chunk_metadata,
        "score": float(row.score) if row.score is not None else 0.0,
    }
