import os
import tempfile
from app.ingestion.filtering import should_index_file, detect_language, get_file_type, is_binary_file, EXCLUDED_EXTENSIONS, EXCLUDED_FILES
from app.ingestion.parsing import get_supported_languages, parse_code, extract_structure
from app.ingestion.chunking import chunk_file
from app.ingestion.metadata import create_chunk_metadata, create_file_metadata
from app.ingestion.discovery import discover_files
def test_detect_language_known_extensions():
    assert detect_language("main.py") == "python"
    assert detect_language("app.ts") == "typescript"
    assert detect_language("style.css") == "css"
    assert detect_language("readme.md") == "markdown"
def test_detect_language_unknown_extension():
    assert detect_language("notes.txt") == "text"
    assert detect_language("Makefile") == "text"
def test_get_file_type_code():
    assert get_file_type("python") == "code"
    assert get_file_type("javascript") == "code"
    assert get_file_type("html") == "code"
    assert get_file_type("css") == "code"
    assert get_file_type("json") == "code"
def test_get_file_type_documentation():
    assert get_file_type("markdown") == "documentation"
def test_get_file_type_other():
    assert get_file_type("text") == "other"
def test_is_binary_file_true():
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(b"\x00\x01\x02\x03")
        path = f.name
    try:
        assert is_binary_file(path) is True
    finally:
        os.unlink(path)
def test_is_binary_file_false():
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".py") as f:
        f.write("print('hello')\n")
        path = f.name
    try:
        assert is_binary_file(path) is False
    finally:
        os.unlink(path)
def test_should_index_file_excluded_extension():
    assert should_index_file("image.png", 1024, 1_048_576) is False
def test_should_index_file_too_large():
    assert should_index_file("big.py", 2_000_000, 1_048_576) is False
def test_should_index_file_excluded_filename():
    assert should_index_file(".env", 100, 1_048_576) is False
def test_should_index_file_valid():
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".py") as f:
        f.write("print('hello')\n")
        path = f.name
    try:
        assert should_index_file(path, 100, 1_048_576) is True
    finally:
        os.unlink(path)
def test_get_supported_languages():
    langs = get_supported_languages()
    assert "python" in langs
    assert "javascript" in langs
def test_parse_code_unsupported_language():
    assert parse_code("", "text", "hello") is None
def test_parse_code_supported_language_returns_tree_or_none():
    result = parse_code("", "python", "print('hello')")
    assert result is None or hasattr(result, "text")
def test_extract_structure_none_tree():
    assert extract_structure(None, "python") == {"functions": [], "classes": [], "imports": []}
def test_chunk_file_empty_content():
    assert chunk_file("a.py", "", "python") == []
def test_chunk_file_python():
    content = "def foo():\n    pass\n\n\ndef bar():\n    pass\n"
    chunks = chunk_file("a.py", content, "python")
    assert len(chunks) >= 1
    assert all(c["file_path"] == "a.py" for c in chunks)
    assert all(c["language"] == "python" for c in chunks)
def test_chunk_file_unknown_language():
    content = "line1\nline2\nline3\n"
    chunks = chunk_file("a.txt", content, "text")
    assert len(chunks) >= 1
def test_create_chunk_metadata():
    meta = create_chunk_metadata("a.py", "python", "foo", "function", 1, 10, "Bar")
    assert meta["symbol_name"] == "foo"
    assert meta["start_line"] == 1
    assert meta["end_line"] == 10
def test_create_file_metadata():
    meta = create_file_metadata("a.py", "python", "code")
    assert meta["file_type"] == "code"
def test_discover_files(tmp_path):
    (tmp_path / "a.py").write_text("print(1)")
    (tmp_path / "b.py").write_text("print(2)")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "c.py").write_text("print(3)")
    files = sorted(discover_files(str(tmp_path)))
    assert len(files) == 3