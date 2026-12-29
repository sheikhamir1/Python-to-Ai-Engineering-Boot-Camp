from typing import Optional
def create_chunk_metadata(
    file_path: str,
    language: str,
    symbol_name: Optional[str],
    symbol_type: Optional[str],
    start_line: int,
    end_line: int,
    parent_symbol: Optional[str] = None,
) -> dict:
    return {
        "file_path": file_path,
        "language": language,
        "symbol_name": symbol_name,
        "symbol_type": symbol_type,
        "start_line": start_line,
        "end_line": end_line,
        "parent_symbol": parent_symbol,
    }
def create_file_metadata(file_path: str, language: str, file_type: str) -> dict:
    return {
        "file_path": file_path,
        "language": language,
        "file_type": file_type,
    }