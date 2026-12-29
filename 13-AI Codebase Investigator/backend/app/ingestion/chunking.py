DEFAULT_CHUNK_SIZE = 1000
MIN_CHUNK_SIZE = 50
MAX_CHUNK_SIZE = 1500


def chunk_file(
    file_path: str,
    content: str,
    language: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> list[dict]:
    lines = content.splitlines()
    if not lines:
        return []
    symbols = _detect_symbols(content, language)
    if symbols:
        chunks = _chunk_by_symbols(lines, symbols, chunk_size)
    else:
        chunks = _chunk_by_lines(lines, chunk_size)
    return [_build_chunk(file_path, language, c) for c in chunks]


def _detect_symbols(content: str, language: str) -> list[dict]:
    from app.ingestion.parsing import parse_code, extract_structure

    tree = parse_code("", language, content)
    if tree is None:
        return []
    structure = extract_structure(tree, language)
    symbols = []
    for cls in structure.get("classes", []):
        symbols.append({"name": cls["name"], "type": "class", "start_line": cls["line"]})
    for fn in structure.get("functions", []):
        symbols.append({"name": fn["name"], "type": "function", "start_line": fn["line"]})
    symbols.sort(key=lambda s: s["start_line"])
    return symbols


def _chunk_by_symbols(lines: list[str], symbols: list[dict], chunk_size: int) -> list[dict]:
    chunks = []
    boundaries = [s["start_line"] - 1 for s in symbols]
    boundaries.append(len(lines))
    boundaries = sorted(set(boundaries))
    # Always include the first line so content before the first symbol is kept.
    if boundaries and boundaries[0] != 0:
        boundaries.insert(0, 0)
    # A trailing boundary equal to len(lines) only marks the end.
    for i, start in enumerate(boundaries):
        end = boundaries[i + 1] if i + 1 < len(boundaries) else len(lines)
        chunk_lines = lines[start:end]
        if not chunk_lines:
            continue
        symbol = next((s for s in symbols if s["start_line"] - 1 == start), None)
        chunks.append({
            "start_line": start + 1,
            "end_line": end,
            "content": "\n".join(chunk_lines),
            "symbol_name": symbol["name"] if symbol else None,
            "symbol_type": symbol["type"] if symbol else None,
        })
    return _merge_small_chunks(chunks, chunk_size)


def _chunk_by_lines(lines: list[str], chunk_size: int) -> list[dict]:
    chunks = []
    start = 0
    while start < len(lines):
        end = min(start + chunk_size, len(lines))
        chunks.append({
            "start_line": start + 1,
            "end_line": end,
            "content": "\n".join(lines[start:end]),
            "symbol_name": None,
            "symbol_type": None,
        })
        start = end
    return chunks


def _merge_small_chunks(chunks: list[dict], target_size: int) -> list[dict]:
    if not chunks:
        return []
    merged = []
    current = chunks[0].copy()
    for next_chunk in chunks[1:]:
        current_size = current["end_line"] - current["start_line"]
        next_size = next_chunk["end_line"] - next_chunk["start_line"]
        if current_size < MIN_CHUNK_SIZE and current_size + next_size <= MAX_CHUNK_SIZE:
            current["content"] += "\n" + next_chunk["content"]
            current["end_line"] = next_chunk["end_line"]
            if not current["symbol_name"] and next_chunk.get("symbol_name"):
                current["symbol_name"] = next_chunk["symbol_name"]
                current["symbol_type"] = next_chunk.get("symbol_type")
        else:
            merged.append(current)
            current = next_chunk.copy()
    merged.append(current)
    return merged


def _build_chunk(file_path: str, language: str, chunk: dict) -> dict:
    return {
        "file_path": file_path,
        "language": language,
        "start_line": chunk["start_line"],
        "end_line": chunk["end_line"],
        "content": chunk["content"],
        "symbol_name": chunk.get("symbol_name"),
        "symbol_type": chunk.get("symbol_type"),
    }
