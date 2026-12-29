from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Sequence

_IMPORT_PATTERN = re.compile(
    r"^\s*(?:import|from)\s+(['\"])([^'\"]+)\1|^\s*(?:import|from)\s+([\w.]+)",
    re.MULTILINE,
)
_REQUIRE_PATTERN = re.compile(r"require\s*\(\s*(['\"])([^'\"]+)\1\s*\)")


@dataclass
class DependencyNode:
    name: str
    file_paths: list[str] = field(default_factory=list)


@dataclass
class DependencyGraph:
    nodes: dict[str, DependencyNode] = field(default_factory=dict)
    edges: list[tuple[str, str]] = field(default_factory=list)


def _normalize_module(module: str) -> str:
    """Extract the top-level module/package name from an import path.

    Handles Python dotted imports (``app.auth`` -> ``app``), JS path imports
    (``./components/Button`` -> ``components``) and scoped npm packages
    (``@scope/pkg`` -> ``@scope/pkg``).
    """
    module = module.strip()
    if not module:
        return module
    if module.startswith("@"):
        parts = module.split("/")
        return "/".join(parts[:2]) if len(parts) > 1 else module
    module = module.lstrip("./")
    if not module:
        return "."
    top = re.split(r"[/.]", module, maxsplit=1)[0]
    return top or module


def _extract_imports(content: str) -> list[str]:
    """Extract all imported module names from file content, supporting multiple languages."""
    modules = []
    for match in _IMPORT_PATTERN.finditer(content):
        quoted = match.group(2)
        dotted = match.group(3)
        if quoted:
            modules.append(quoted)
        elif dotted:
            modules.append(dotted)
    for match in _REQUIRE_PATTERN.finditer(content):
        modules.append(match.group(2))
    return [_normalize_module(m) for m in modules]


def build_dependency_graph(files: Sequence[tuple[str, str]]) -> DependencyGraph:
    nodes: dict[str, DependencyNode] = {}
    edges: list[tuple[str, str]] = []
    file_to_modules: dict[str, list[str]] = {}

    for file_path, content in files:
        modules = list(dict.fromkeys(m for m in _extract_imports(content) if m))
        file_to_modules[file_path] = modules
        node = nodes.get(file_path)
        if node is None:
            nodes[file_path] = DependencyNode(name=file_path, file_paths=[file_path])

    for file_path, modules in file_to_modules.items():
        for module in modules:
            if module not in nodes:
                nodes[module] = DependencyNode(name=module, file_paths=[])
            edges.append((file_path, module))

    seen: set[tuple[str, str]] = set()
    unique_edges: list[tuple[str, str]] = []
    for source, target in edges:
        if source == target:
            continue
        key = (source, target)
        if key not in seen:
            seen.add(key)
            unique_edges.append(key)
    return DependencyGraph(nodes=nodes, edges=unique_edges)
