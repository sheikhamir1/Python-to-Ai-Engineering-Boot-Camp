from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Sequence

_FRONTEND_DIR_HINTS = {"frontend", "public", "pages", "components", "client", "ui", "assets", "styles", "static"}
_BACKEND_DIR_HINTS = {"backend", "server"}
_SERVICE_DIR_HINTS = {"services"}
_ROUTE_DIR_HINTS = {"routes", "controllers"}
_MODEL_DIR_HINTS = {"models", "entities", "schemas", "types", "dtos"}
_DB_DIR_HINTS = {"database", "db", "migrations", "repositories"}
_AUTH_DIR_HINTS = {"auth", "authentication", "middleware", "guards"}
_CONFIG_DIR_HINTS = {"config", "configuration", "settings", "env"}
_EXTERNAL_DIR_HINTS = {"external", "integrations", "third-party", "plugins", "addons"}

_FRONTEND_EXTS = {".jsx", ".tsx", ".vue", ".svelte", ".html", ".htm", ".css", ".scss", ".sass", ".less"}
_BACKEND_EXTS = {".py", ".js", ".ts", ".go", ".java", ".rb", ".php", ".c", ".cpp"}

_COMPONENT_KEYWORDS: dict[str, list[str]] = {
    "frontend": ["react", "vue", "angular", "next", "nuxt", "vite", "webpack", "jsx", "tsx"],
    "api": ["@app.route", "@router", "express()", "fastapi", "flask", "django", "spring", "gin", "echo", "router", "endpoint", "router.get", "router.post", "app.get", "app.post", "app.use", "@app"],
    "service": ["service", "usecase", "interactor"],
    "model": ["schema", "entity", "orm", "sqlalchemy", "mongoose", "typeorm"],
    "database": ["engine", "session", "connection", "migration", "alembic", "flyway", "knex"],
    "auth": ["jwt", "token", "password", "login", "oauth", "passport", "guard"],
    "external": ["requests", "httpx", "openai", "stripe", "sendgrid", "slack", "aws", "azure"],
}

_KEYWORD_PATTERNS: dict[str, list[re.Pattern]] = {}


def _build_keyword_patterns():
    for category, keywords in _COMPONENT_KEYWORDS.items():
        _KEYWORD_PATTERNS[category] = [
            re.compile(r"\b" + re.escape(kw) + r"\b", re.IGNORECASE) for kw in keywords
        ]


_build_keyword_patterns()


def _match_keywords(content: str, category: str) -> bool:
    patterns = _KEYWORD_PATTERNS.get(category, [])
    return any(p.search(content) for p in patterns)


def _first_path_parts(path: str) -> list[str]:
    parts = path.replace("\\", "/").split("/")
    return [p.lower() for p in parts if p]


def _file_extension(path: str) -> str:
    return "." + path.split(".")[-1].lower() if "." in path else ""


def _detect_component_type(path: str, file_info: "FileInfo") -> str | None:
    parts = _first_path_parts(path)
    ext = _file_extension(path)
    content = file_info.content

    # 1. Clear frontend locations / file types.
    if any(part in _FRONTEND_DIR_HINTS for part in parts) or ext in _FRONTEND_EXTS:
        return "frontend"

    # 2. Explicit directory names map straight to a component type.
    if any(part in _BACKEND_DIR_HINTS for part in parts):
        return "backend"
    if any(part in _SERVICE_DIR_HINTS for part in parts):
        return "service"
    if any(part in _ROUTE_DIR_HINTS for part in parts):
        return "api"
    if any(part in _MODEL_DIR_HINTS for part in parts):
        return "model"
    if any(part in _DB_DIR_HINTS for part in parts):
        return "database"
    if any(part in _AUTH_DIR_HINTS for part in parts):
        return "auth"
    if any(part in _CONFIG_DIR_HINTS for part in parts):
        return "config"
    if any(part in _EXTERNAL_DIR_HINTS for part in parts):
        return "external"

    # 3. Otherwise classify source files by their content.
    if ext in _BACKEND_EXTS:
        if _match_keywords(content, "auth"):
            return "auth"
        if _match_keywords(content, "database"):
            return "database"
        if _match_keywords(content, "external"):
            return "external"
        if _match_keywords(content, "service"):
            return "service"
        if _match_keywords(content, "api"):
            return "api"
        if _match_keywords(content, "model"):
            return "model"
        if _match_keywords(content, "frontend"):
            return "frontend"
        return "backend"

    return "other"


@dataclass
class FileInfo:
    path: str
    language: str = ""
    content: str = ""
    file_type: str = "other"


@dataclass
class Component:
    type: str
    name: str
    file_count: int = 0
    files: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)


class RepositoryAnalyzer:
    def analyze(self, files: Sequence[FileInfo]) -> list[Component]:
        components: dict[str, Component] = {}
        for file_info in files:
            component_type = _detect_component_type(file_info.path, file_info)
            if component_type not in components:
                components[component_type] = Component(
                    type=component_type,
                    name=self._format_name(component_type),
                )
            components[component_type].files.append(file_info.path)
            components[component_type].file_count += 1
        return [c for c in components.values() if c.file_count > 0]

    def _format_name(self, component_type: str) -> str:
        names = {
            "frontend": "Frontend",
            "backend": "Backend",
            "api": "API Layer",
            "service": "Services",
            "model": "Models",
            "database": "Database",
            "auth": "Authentication",
            "external": "External Integrations",
            "config": "Configuration",
            "other": "Other",
        }
        return names.get(component_type, component_type.capitalize())
