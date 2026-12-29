from typing import Iterator, Sequence
from app.core.config import settings
from app.core.logging import log_event
import logging
logger = logging.getLogger("ai_codebase_investigator")
class LLMClient:
    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        provider = settings.LLM_PROVIDER.lower()
        if provider == "gemini":
            return self._generate_with_gemini(prompt, system_prompt)
        return self._generate_with_openai(prompt, system_prompt)
    def generate_stream(self, prompt: str, system_prompt: str | None = None) -> Iterator[str]:
        provider = settings.LLM_PROVIDER.lower()
        if provider == "gemini":
            yield from self._stream_with_gemini(prompt, system_prompt)
        else:
            yield from self._stream_with_openai(prompt, system_prompt)
    def _generate_with_openai(self, prompt: str, system_prompt: str | None = None) -> str:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("openai package is required for OpenAI LLM") from exc
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=messages,
        )
        content = response.choices[0].message.content or ""
        log_event(
            logger,
            logging.INFO,
            "openai_llm",
            model=settings.LLM_MODEL,
            finish_reason=response.choices[0].finish_reason,
        )
        return content
    def _stream_with_openai(self, prompt: str, system_prompt: str | None = None) -> Iterator[str]:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("openai package is required for OpenAI LLM") from exc
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        stream = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=messages,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta if chunk.choices else None
            if delta and delta.content:
                yield delta.content
    def _generate_with_gemini(self, prompt: str, system_prompt: str | None = None) -> str:
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError("google-genai package is required for Gemini LLM") from exc
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        contents = [prompt]
        config = None
        if system_prompt:
            config = types.GenerateContentConfig(system_instruction=system_prompt)
        response = client.models.generate_content(
            model=settings.GEMINI_LLM_MODEL,
            contents=contents,
            config=config,
        )
        text = response.text or ""
        log_event(
            logger,
            logging.INFO,
            "gemini_llm",
            model=settings.GEMINI_LLM_MODEL,
        )
        return text
    def _stream_with_gemini(self, prompt: str, system_prompt: str | None = None) -> Iterator[str]:
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError("google-genai package is required for Gemini LLM") from exc
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        contents = [prompt]
        config = None
        if system_prompt:
            config = types.GenerateContentConfig(system_instruction=system_prompt)
        for chunk in client.models.generate_content_stream(
            model=settings.GEMINI_LLM_MODEL,
            contents=contents,
            config=config,
        ):
            text = chunk.text or ""
            if text:
                yield text