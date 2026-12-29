import logging
import time
from typing import Sequence

from app.core.config import settings
from app.core.logging import log_event

try:
    from google.genai import types
except ImportError:  # pragma: no cover - optional dependency
    types = None

logger = logging.getLogger("ai_codebase_investigator")

# Delay between batch API calls to avoid hitting Gemini rate limits (429)
_BATCH_DELAY_SECONDS = 60
# Target token budget per embedding request, kept under the 30K/min limit
_BATCH_TOKEN_LIMIT = 29_000
# Rough token estimate for code/text: ~4 characters per token
_CHARS_PER_TOKEN = 4


def _normalize_dimension(values: list[float], target_dim: int) -> list[float]:
    current = len(values)
    if current == target_dim:
        return values
    if current > target_dim:
        return values[:target_dim]
    return values + [0.0] * (target_dim - current)


def _estimate_token_count(text: str) -> int:
    if not text:
        return 0
    return max(1, len(text) // _CHARS_PER_TOKEN)


class EmbeddingClient:
    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        provider = settings.EMBEDDING_PROVIDER.lower()
        if provider == "gemini":
            return self._embed_with_gemini(texts)
        return self._embed_with_openai(texts)

    def embed_query(self, text: str) -> list[float]:
        embeddings = self.embed_texts([text])
        return embeddings[0] if embeddings else []

    def _embed_with_openai(self, texts: Sequence[str]) -> list[list[float]]:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("openai package is required for OpenAI embeddings") from exc
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.embeddings.create(
            model=settings.EMBEDDING_MODEL,
            input=list(texts),
        )
        results = []
        for item in response.data:
            results.append(_normalize_dimension(list(item.embedding), settings.EMBEDDING_DIMENSIONS))
        log_event(logger, logging.INFO, "openai_embedding", model=settings.EMBEDDING_MODEL)
        return results

    def _embed_with_gemini(self, texts: Sequence[str]) -> list[list[float]]:
        try:
            from google import genai
        except ImportError as exc:
            raise RuntimeError("google-genai package is required for Gemini embeddings") from exc
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        if types is None:
            raise RuntimeError("google-genai types are not available")
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        target_dim = settings.EMBEDDING_DIMENSIONS
        results: list[list[float]] = []
        batch: list[str] = []
        batch_tokens = 0
        for text in texts:
            token_count = _estimate_token_count(text)
            if batch and batch_tokens + token_count > _BATCH_TOKEN_LIMIT:
                self._send_gemini_batch(client, batch, target_dim, results)
                time.sleep(_BATCH_DELAY_SECONDS)
                batch = []
                batch_tokens = 0
            batch.append(text)
            batch_tokens += token_count
        if batch:
            self._send_gemini_batch(client, batch, target_dim, results)
        log_event(logger, logging.INFO, "gemini_embedding", model=settings.GEMINI_EMBEDDING_MODEL)
        return results

    def _send_gemini_batch(self, client, batch: list[str], target_dim: int, results: list[list[float]]) -> None:
        try:
            response = client.models.embed_content(
                model=settings.GEMINI_EMBEDDING_MODEL,
                contents=batch,
                config=types.EmbedContentConfig(task_type="SEMANTIC_SIMILARITY", output_dimensionality=target_dim),
            )
            for emb in response.embeddings:
                results.append(_normalize_dimension(list(emb.values), target_dim))
        except Exception as exc:
            results.extend([[] for _ in batch])
            logger.error("Gemini batch embedding error: %s", exc)
