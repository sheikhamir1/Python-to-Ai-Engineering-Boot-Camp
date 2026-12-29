from typing import Sequence
def build_context(chunks: Sequence[dict], max_chunks: int = 5) -> str:
    if not chunks:
        return "No relevant code context was found for this question."
    selected = chunks[:max_chunks]
    parts = []
    for idx, chunk in enumerate(selected, start=1):
        file_path = chunk.get("file_path", "unknown")
        start_line = chunk.get("start_line", 1)
        end_line = chunk.get("end_line", 1)
        language = chunk.get("language", "")
        symbol = chunk.get("symbol_name") or ""
        symbol_type = chunk.get("symbol_type") or ""
        header = f"SOURCE {idx}\nFile: {file_path}\nLines: {start_line}-{end_line}\nLanguage: {language}"
        if symbol:
            header += f"\nSymbol: {symbol_type} {symbol}"
        content = chunk.get("content", "")
        parts.append(f"{header}\n\n```\n{content}\n```")
    return "\n\n".join(parts)
def build_sources(chunks: Sequence[dict]) -> list[dict]:
    sources = []
    for chunk in chunks:
        sources.append(
            {
                "file_path": chunk.get("file_path", "unknown"),
                "start_line": chunk.get("start_line", 1),
                "end_line": chunk.get("end_line", 1),
                "language": chunk.get("language", ""),
                "symbol_name": chunk.get("symbol_name"),
                "symbol_type": chunk.get("symbol_type"),
                "score": chunk.get("rerank_score", chunk.get("combined_score", chunk.get("score", 0.0))),
            }
        )
    return sources