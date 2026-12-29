from unittest.mock import MagicMock, patch
from app.retrieval.embeddings import EmbeddingClient, _normalize_dimension
from app.retrieval.reranker import rerank
from app.retrieval.context_builder import build_context, build_sources
from app.retrieval.hybrid_search import _merge_results
from app.core.config import settings
def test_normalize_dimension_truncate():
    values = [0.1] * 2000
    result = _normalize_dimension(values, 1536)
    assert len(result) == 1536
    assert all(v == 0.1 for v in result)
def test_normalize_dimension_pad():
    values = [0.1] * 512
    result = _normalize_dimension(values, 1536)
    assert len(result) == 1536
    assert all(v == 0.1 for v in result[:512])
    assert all(v == 0.0 for v in result[512:])
def test_normalize_dimension_exact():
    values = [0.1] * 1536
    result = _normalize_dimension(values, 1536)
    assert len(result) == 1536
    assert result == values
def test_embed_query_openai():
    client = EmbeddingClient()
    with patch.object(settings, "EMBEDDING_PROVIDER", "openai"), patch.object(
        client, "_embed_with_openai", return_value=[[0.1] * 1536]
    ) as mock:
        result = client.embed_query("hello")
        assert len(result) == 1536
        mock.assert_called_once_with(["hello"])
def test_embed_texts_gemini():
    client = EmbeddingClient()
    with patch("app.retrieval.embeddings.settings") as mock_settings, patch.object(
        client, "_embed_with_gemini", return_value=[[0.1] * 1536, [0.2] * 1536]
    ) as mock:
        mock_settings.EMBEDDING_PROVIDER = "gemini"
        mock_settings.GEMINI_API_KEY = "key"
        mock_settings.GEMINI_EMBEDDING_MODEL = "gemini-embedding-001"
        mock_settings.EMBEDDING_DIMENSIONS = 1536
        result = client.embed_texts(["hello", "world"])
        assert len(result) == 2
        mock.assert_called_once_with(["hello", "world"])
def test_merge_results_basic():
    vector_results = [
        {"chunk_id": "1", "score": 0.9, "content": "a"},
        {"chunk_id": "2", "score": 0.7, "content": "b"},
    ]
    keyword_results = [
        {"chunk_id": "2", "score": 0.8, "content": "b"},
        {"chunk_id": "3", "score": 0.5, "content": "c"},
    ]
    merged = _merge_results(vector_results, keyword_results, 0.6, 0.4)
    ids = [m["chunk_id"] for m in merged]
    assert "1" in ids
    assert "2" in ids
    assert "3" in ids
    assert merged[0]["chunk_id"] == "2"
def test_rerank_basic():
    candidates = [
        {"chunk_id": "1", "content": "auth login", "score": 0.95, "combined_score": 0.95},
        {"chunk_id": "2", "content": "payment charge", "score": 0.9, "combined_score": 0.9},
    ]
    result = rerank("auth", candidates, top_k=1)
    assert len(result) == 1
    assert result[0]["chunk_id"] == "1"
def test_build_context_empty():
    assert build_context([]) == "No relevant code context was found for this question."
def test_build_context_formats_chunks():
    chunks = [
        {
            "file_path": "app/auth.py",
            "start_line": 10,
            "end_line": 20,
            "language": "python",
            "symbol_name": "login",
            "symbol_type": "function",
            "content": "def login(): pass",
        }
    ]
    ctx = build_context(chunks)
    assert "app/auth.py" in ctx
    assert "Lines: 10-20" in ctx
    assert "def login(): pass" in ctx
def test_build_sources():
    chunks = [
        {
            "file_path": "a.py",
            "start_line": 1,
            "end_line": 10,
            "language": "python",
            "score": 0.8,
        }
    ]
    sources = build_sources(chunks)
    assert sources[0]["file_path"] == "a.py"
    assert sources[0]["score"] == 0.8