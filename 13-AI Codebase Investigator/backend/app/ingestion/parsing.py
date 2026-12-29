import re
from typing import Any, Optional

SUPPORTED_LANGUAGES = {
    "python",
    "javascript",
    "typescript",
    "java",
    "c",
    "cpp",
    "go",
    "rust",
    "ruby",
    "php",
    "shell",
}


def get_supported_languages() -> set[str]:
    return set(SUPPORTED_LANGUAGES)


def parse_code(file_path: str, language: str, content: str) -> Optional[Any]:
    if language not in SUPPORTED_LANGUAGES:
        return None
    return _parse_with_tree_sitter(content, language)


def extract_structure(tree: Any, language: str) -> dict:
    if tree is None:
        return {"functions": [], "classes": [], "imports": []}
    return {
        "functions": _extract_functions(tree, language),
        "classes": _extract_classes(tree, language),
        "imports": _extract_imports(tree, language),
    }


def _parse_with_tree_sitter(content: str, language: str) -> Optional[Any]:
    try:
        import tree_sitter
        from tree_sitter_languages import get_language

        lang = get_language(language)
        parser = tree_sitter.Parser()
        try:
            parser.set_language(lang)
        except AttributeError:
            # tree-sitter >= 0.22 exposes `language` as a property instead.
            parser.language = lang
        return parser.parse(bytes(content, "utf8"))
    except Exception:
        return None


def _tree_source(tree: Any) -> str:
    """Best-effort extraction of the original source text from a parse tree.

    ``Tree`` objects do not expose ``.text`` (only nodes do), so fall back to
    ``root_node.text``; return "" when nothing usable is available.
    """
    text = getattr(tree, "text", None)
    if text:
        return text.decode("utf8", errors="ignore") if isinstance(text, (bytes, bytearray)) else str(text)
    root = getattr(tree, "root_node", None)
    node_text = getattr(root, "text", None) if root is not None else None
    if node_text:
        return node_text.decode("utf8", errors="ignore") if isinstance(node_text, (bytes, bytearray)) else str(node_text)
    return ""


def _extract_functions(tree: Any, language: str) -> list[dict]:
    patterns = {
        "python": r"^\s*def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        "javascript": r"^\s*(async\s+)?function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        "typescript": r"^\s*(async\s+)?function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        "java": r"^\s*(public|protected|private|static)?\s*(async)?\s*\w+\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        "go": r"^\s*func\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        "rust": r"^\s*(pub\s+)?fn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        "ruby": r"^\s*def\s+([A-Za-z_][A-Za-z0-9_]*)\s*",
        "php": r"^\s*(public|protected|private|static)?\s*function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
    }
    pattern = patterns.get(language)
    if not pattern:
        return []
    source = _tree_source(tree)
    functions = []
    for i, line in enumerate(source.splitlines(), start=1):
        m = re.match(pattern, line)
        if m:
            functions.append({"name": m.group(m.lastindex), "line": i})
    return functions


def _extract_classes(tree: Any, language: str) -> list[dict]:
    patterns = {
        "python": r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)",
        "javascript": r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)",
        "typescript": r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)",
        "java": r"^\s*(public|protected|private)?\s*class\s+([A-Za-z_][A-Za-z0-9_]*)",
        "go": r"^\s*type\s+([A-Za-z_][A-Za-z0-9_]*)\s+struct",
        "rust": r"^\s*(pub\s+)?struct\s+([A-Za-z_][A-Za-z0-9_]*)",
        "ruby": r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)",
        "php": r"^\s*(abstract\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)",
    }
    pattern = patterns.get(language)
    if not pattern:
        return []
    source = _tree_source(tree)
    classes = []
    for i, line in enumerate(source.splitlines(), start=1):
        m = re.match(pattern, line)
        if m:
            classes.append({"name": m.group(m.lastindex), "line": i})
    return classes


def _extract_imports(tree: Any, language: str) -> list[str]:
    patterns = {
        "python": r"^\s*(import\s+\S+|from\s+\S+\s+import\s+\S+)",
        "javascript": r"^\s*(import\s+.*from\s+['\"].*['\"])",
        "typescript": r"^\s*(import\s+.*from\s+['\"].*['\"])",
        "java": r"^\s*import\s+[\w.]+;",
        "go": r"^\s*import\s+\(?.*['\"]?([^'\"\s]+)['\"]?\)?",
        "rust": r"^\s*(use\s+.*;)",
        "ruby": r"^\s*(require\s+['\"].*['\"]|require_relative\s+['\"].*['\"])",
        "php": r"^\s*(require|include)(_once)?\s+",
    }
    pattern = patterns.get(language)
    if not pattern:
        return []
    source = _tree_source(tree)
    imports = []
    for line in source.splitlines():
        m = re.match(pattern, line)
        if m:
            imports.append(line.strip())
    return imports
