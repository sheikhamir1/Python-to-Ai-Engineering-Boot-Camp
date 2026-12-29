import re
from typing import Optional
from uuid import UUID as UUIDType

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.code_chunk import CodeChunk
from app.models.file import File
from app.models.project import Project
from app.models.repository import Repository

_TERM_PATTERN = re.compile(r"[^\w\s]", re.UNICODE)


def keyword_search(
    db: Session,
    project_id: UUIDType,
    query: str,
    top_k: int = 20,
    repository_id: Optional[UUIDType] = None,
) -> list[dict]:
    search_query = _build_search_query(query)
    if not search_query:
        return []
    vector_expr = func.to_tsvector("english", CodeChunk.content)
    ts_query = func.to_tsquery("english", search_query)
    rank = func.ts_rank(vector_expr, ts_query)
    query_obj = (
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
            rank.label("score"),
        )
        .join(File, CodeChunk.file_id == File.id)
        .join(Repository, File.repository_id == Repository.id)
        .join(Project, Repository.project_id == Project.id)
        .filter(Project.id == project_id)
        .filter(vector_expr.op("@@")(ts_query))
    )
    if repository_id:
        query_obj = query_obj.filter(Repository.id == repository_id)
    rows = query_obj.order_by(rank.desc()).limit(top_k).all()
    return [_row_to_dict(r) for r in rows]


def _build_search_query(query: str) -> str:
    """Build a safe ``a & b & c`` tsquery string from free text.

    Special tsquery characters (quotes, parentheses, ``&``/``|``/``!`` etc.)
    would otherwise break the query with a syntax error, so they are stripped.
    """
    terms = []
    for raw in query.replace("/", " ").split():
        term = _TERM_PATTERN.sub("", raw).strip("_")
        if term:
            terms.append(term)
    return " & ".join(terms)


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
