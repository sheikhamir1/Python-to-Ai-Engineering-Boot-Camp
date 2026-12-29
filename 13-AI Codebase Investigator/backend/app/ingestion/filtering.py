import os
from typing import Optional
EXCLUDED_EXTENSIONS = {
    ".pyc", ".pyo", ".so", ".dll", ".exe", ".bin", ".png",
    ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".pdf", ".zip",
    ".tar", ".gz", ".mp3", ".mp4", ".avi", ".mov", ".wav",
}
EXCLUDED_FILES = {
    ".env", ".gitignore", ".gitattributes", ".dockerignore",
    "LICENSE", "LICENSE.md", "LICENSE.txt",
}
def should_index_file(file_path: str, file_size: int, max_file_size: int) -> bool:
    if file_size > max_file_size:
        return False
    filename = os.path.basename(file_path)
    if filename in EXCLUDED_FILES:
        return False
    _, ext = os.path.splitext(filename)
    if ext.lower() in EXCLUDED_EXTENSIONS:
        return False
    if is_binary_file(file_path):
        return False
    return True
def is_binary_file(file_path: str, block_size: int = 8192) -> bool:
    try:
        with open(file_path, "rb") as f:
            chunk = f.read(block_size)
            if b"\x00" in chunk:
                return True
            text_chars = bytearray({7, 8, 9, 10, 12, 13, 27} | set(range(0x20, 0x100)))
            non_text = chunk.translate(None, text_chars)
            return len(non_text) / max(len(chunk), 1) > 0.30
    except OSError:
        return True
def detect_language(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    mapping = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".jsx": "javascript",
        ".java": "java",
        ".c": "c",
        ".cpp": "cpp",
        ".h": "c",
        ".hpp": "cpp",
        ".go": "go",
        ".rs": "rust",
        ".rb": "ruby",
        ".php": "php",
        ".sql": "sql",
        ".sh": "shell",
        ".bash": "shell",
        ".md": "markdown",
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".html": "html",
        ".css": "css",
        ".xml": "xml",
        ".toml": "toml",
        ".ini": "ini",
    }
    return mapping.get(ext, "text")
def get_file_type(language: str) -> str:
    code_languages = {
        "python", "javascript", "typescript", "java", "c", "cpp",
        "go", "rust", "ruby", "php", "sql", "shell",
        "html", "css", "xml", "json", "yaml", "toml", "ini",
    }
    doc_languages = {"markdown"}
    if language in code_languages:
        return "code"
    if language in doc_languages:
        return "documentation"
    return "other"