import json
from typing import Iterator, Sequence

from app.llm.client import LLMClient
from app.llm.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from app.retrieval.context_builder import build_context, build_sources

_INSUFFICIENT_CONTEXT_MESSAGE = (
    "I couldn't find enough evidence in the indexed repository to answer this reliably."
)


def _format_sse_data(payload: str) -> str:
    """Format a payload as an SSE data block.

    Per the SSE spec, multi-line payloads must be emitted as multiple
    ``data:`` lines inside one block (the client re-joins them with newlines).
    """
    lines = payload.split("\n")
    return "".join(f"data: {line}\n" for line in lines) + "\n"


def generate_answer(question: str, chunks: Sequence[dict]) -> dict:
    if not chunks:
        return {
            "answer": _INSUFFICIENT_CONTEXT_MESSAGE,
            "sources": [],
        }
    client = LLMClient()
    context = build_context(chunks)
    prompt = USER_PROMPT_TEMPLATE.format(question=question, context=context)
    answer = client.generate(prompt=prompt, system_prompt=SYSTEM_PROMPT)
    sources = build_sources(chunks)
    return {
        "answer": answer,
        "sources": sources,
    }


def stream_answer(question: str, chunks: Sequence[dict]) -> Iterator[str]:
    if not chunks:
        yield _format_sse_data(_INSUFFICIENT_CONTEXT_MESSAGE)
        yield "data: [DONE]\n\n"
        return
    client = LLMClient()
    context = build_context(chunks)
    prompt = USER_PROMPT_TEMPLATE.format(question=question, context=context)
    yielded = False
    for token in client.generate_stream(prompt=prompt, system_prompt=SYSTEM_PROMPT):
        if token is None:
            continue
        yielded = True
        yield _format_sse_data(token)
    if not yielded:
        yield _format_sse_data("")
    sources = [
        {
            "file_path": chunk.get("file_path", ""),
            "start_line": chunk.get("start_line"),
            "end_line": chunk.get("end_line"),
        }
        for chunk in chunks
    ]
    yield "event: sources\ndata: " + json.dumps(sources) + "\n\n"
    yield "event: done\ndata: [DONE]\n\n"
