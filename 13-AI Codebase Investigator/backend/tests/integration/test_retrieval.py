import random
from unittest.mock import patch
from uuid import uuid4
from app.retrieval.vector_search import vector_search
from app.retrieval.keyword_search import keyword_search
from app.retrieval.hybrid_search import hybrid_search
from app.retrieval.embeddings import EmbeddingClient
from app.models.project import Project
from app.models.repository import Repository
from app.models.file import File
from app.models.code_chunk import CodeChunk
from app.models.user import User
from pgvector.sqlalchemy import Vector
def _setup_project(db_session) -> tuple[str, str, str]:
    user = User(name="Retrieval User", email=f"retrieval-{uuid4()}@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    project = Project(user_id=user.id, name="Retrieval Project", description="Test")
    db_session.add(project)
    db_session.flush()
    repository = Repository(project_id=project.id, url="https://example.com/repo.git", branch="main")
    db_session.add(repository)
    db_session.flush()
    return str(project.id), str(repository.id), str(user.id)
def _create_chunk(db_session, repository_id: str, content: str, embedding: list[float]) -> CodeChunk:
    file_obj = File(
        repository_id=repository_id,
        path="app/main.py",
        language="python",
        size=len(content.encode("utf-8")),
        hash="abc123",
        file_type="code",
    )
    db_session.add(file_obj)
    db_session.flush()
    chunk = CodeChunk(
        file_id=file_obj.id,
        content=content,
        language="python",
        start_line=1,
        end_line=len(content.splitlines()),
        embedding=embedding,
    )
    db_session.add(chunk)
    db_session.flush()
    return chunk
def test_vector_search_returns_chunks(db_session):
    project_id, repository_id, _ = _setup_project(db_session)
    embedding = [0.1] * 1536
    _create_chunk(db_session, repository_id, "def login(): pass", embedding)
    query_vector = [0.1] * 1536
    results = vector_search(db_session, project_id, query_vector, top_k=5)
    assert len(results) >= 1
    assert results[0]["file_path"] == "app/main.py"
def test_keyword_search_returns_chunks(db_session):
    project_id, repository_id, _ = _setup_project(db_session)
    _create_chunk(db_session, repository_id, "def login(): pass", [0.1] * 1536)
    results = keyword_search(db_session, project_id, "login", top_k=5)
    assert len(results) >= 1
    assert results[0]["file_path"] == "app/main.py"
def test_hybrid_search_combines_results(db_session):
    project_id, repository_id, _ = _setup_project(db_session)
    _create_chunk(db_session, repository_id, "def login(): pass", [0.1] * 1536)
    _create_chunk(db_session, repository_id, "def payment(): pass", [0.2] * 1536)
    query_vector = [0.1] * 1536
    results = hybrid_search(db_session, project_id, "login", query_vector, top_k=5)
    assert len(results) >= 1
    assert all("combined_score" in r for r in results)
def test_hybrid_search_scoped_by_repository(db_session):
    project_id, repository_id, _ = _setup_project(db_session)
    _create_chunk(db_session, repository_id, "def login(): pass", [0.1] * 1536)
    query_vector = [0.1] * 1536
    results = hybrid_search(db_session, project_id, "login", query_vector, top_k=5, repository_id=repository_id)
    assert len(results) >= 1
    assert all(r["file_path"] == "app/main.py" for r in results)
def test_embedding_dimension_normalization(db_session):
    client = EmbeddingClient()
    with patch("app.retrieval.embeddings.settings") as mock_settings, patch.object(
        client, "_embed_with_openai", return_value=[[0.1] * 1536]
    ) as mock:
        mock_settings.EMBEDDING_PROVIDER = "openai"
        mock_settings.OPENAI_API_KEY = "key"
        mock_settings.EMBEDDING_MODEL = "text-embedding-3-small"
        mock_settings.EMBEDDING_DIMENSIONS = 1536
        result = client.embed_query("hello")
        assert len(result) == 1536
        assert all(v == 0.1 for v in result)