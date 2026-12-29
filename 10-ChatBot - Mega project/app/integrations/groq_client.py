"""Isolated Groq API client."""
from typing import Iterator, List

from groq import APIError, APITimeoutError, Groq

from app.core.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


class GroqError(Exception):
    """Raised when the Groq provider fails."""


class GroqClient:
    """Thin wrapper around the Groq SDK to keep the rest of the app provider-agnostic."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self._api_key = api_key or settings.GROQ_API_KEY
        self._model = model or settings.GROQ_MODEL
        self._client = Groq(api_key=self._api_key, timeout=settings.GROQ_TIMEOUT)

    @property
    def model(self) -> str:
        return self._model

    def _format_messages(
        self, history: List[dict[str, str]]
    ) -> List[dict[str, str]]:
        # Provider expects {role, content}; we already produce that shape.
        return history

    def generate(
        self,
        messages: List[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.5,
        max_tokens: int = 2048,
    ) -> str:
        """Non-streaming generation."""
        try:
            response = self._client.chat.completions.create(
                model=model or self._model,
                messages=self._format_messages(messages),
                temperature=temperature,
                max_tokens=max_tokens,
              
            )
        except APITimeoutError as e:
            logger.error("Groq timeout: %s", e)
            raise GroqError("AI provider timed out") from e
        except APIError as e:
            logger.error("Groq API error: %s", e)
            raise GroqError("AI provider error") from e
        except Exception as e:
            logger.exception("Unexpected Groq error")
            raise GroqError("Unexpected AI provider error") from e

        try:
            return (response.choices[0].message.content or "").strip()
        except (AttributeError, IndexError, KeyError) as e:
            raise GroqError("Malformed AI response") from e

    def stream(
        self,
        messages: List[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.5,
        max_tokens: int = 2048,
    ) -> Iterator[str]:
        """Yield text chunks as they arrive."""
        try:
            stream = self._client.chat.completions.create(
                model=model or self._model,
                messages=self._format_messages(messages),
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )
        except APITimeoutError as e:
            raise GroqError("AI provider timed out") from e
        except APIError as e:
            raise GroqError("AI provider error") from e
        except Exception as e:
            raise GroqError("Unexpected AI provider error") from e

        for chunk in stream:
            try:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    yield delta.content
            except (AttributeError, IndexError, KeyError):
                continue