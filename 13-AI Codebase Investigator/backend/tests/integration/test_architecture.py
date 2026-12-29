import os
import tempfile
from uuid import uuid4
from app.architecture.analyzer import RepositoryAnalyzer
from app.architecture.dependency_graph import build_dependency_graph
from app.architecture.service_map import map_services
from app.models.project import Project
from app.models.repository import Repository
from app.models.user import User
from app.models.file import File
from app.models.code_chunk import CodeChunk
from app.repositories.project_repository import ProjectRepository
from app.services.architecture_service import ArchitectureService
def _setup_repo(db_session) -> tuple[str, str]:
    user = User(name="Arch User", email=f"arch-{uuid4()}@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    project = Project(user_id=user.id, name="Arch Project", description="Test")
    db_session.add(project)
    db_session.flush()
    repository = Repository(project_id=project.id, url="https://example.com/repo.git", branch="main")
    db_session.add(repository)
    db_session.flush()
    return str(project.id), str(repository.id)
def _create_file(db_session, repository_id: str, path: str, language: str = "python") -> File:
    file = File(repository_id=repository_id, path=path, language=language, size=100, hash="abc", file_type="code")
    db_session.add(file)
    db_session.flush()
    return file
def _create_chunk(db_session, file_id: str, content: str) -> CodeChunk:
    chunk = CodeChunk(file_id=file_id, content=content, language="python", start_line=1, end_line=1)
    db_session.add(chunk)
    db_session.flush()
    return chunk
def test_architecture_service_returns_components(db_session):
    project_id, repository_id = _setup_repo(db_session)
    f1 = _create_file(db_session, repository_id, "frontend/src/App.tsx", language="typescript")
    _create_chunk(db_session, f1.id, "import React from 'react';\nexport default function App() {}")
    f2 = _create_file(db_session, repository_id, "backend/main.py", language="python")
    _create_chunk(db_session, f2.id, "from fastapi import FastAPI\napp = FastAPI()")
    f3 = _create_file(db_session, repository_id, "app/auth.py", language="python")
    _create_chunk(db_session, f3.id, "import jwt\ndef login(): pass")
    result = ArchitectureService(db_session).get_architecture(project_id=project_id)
    assert result["project_id"] == project_id
    component_types = {c["type"] for c in result["components"]}
    assert "frontend" in component_types
    assert "backend" in component_types
    assert "auth" in component_types
def test_architecture_service_returns_services(db_session):
    project_id, repository_id = _setup_repo(db_session)
    f1 = _create_file(db_session, repository_id, "app/services/user.py", language="python")
    _create_chunk(db_session, f1.id, "class UserService: pass")
    f2 = _create_file(db_session, repository_id, "app/models/user.py", language="python")
    _create_chunk(db_session, f2.id, "class User: pass")
    result = ArchitectureService(db_session).get_architecture(project_id=project_id)
    service_names = {s["name"] for s in result["services"]}
    assert "services" in service_names
    assert "models" in service_names
def test_architecture_service_returns_dependency_graph(db_session):
    project_id, repository_id = _setup_repo(db_session)
    f1 = _create_file(db_session, repository_id, "app/main.py", language="python")
    _create_chunk(db_session, f1.id, "from app.auth import login")
    f2 = _create_file(db_session, repository_id, "app/auth.py", language="python")
    _create_chunk(db_session, f2.id, "")
    result = ArchitectureService(db_session).get_architecture(project_id=project_id)
    assert "dependency_graph" in result
    assert "nodes" in result["dependency_graph"]
    assert "edges" in result["dependency_graph"]
    assert len(result["dependency_graph"]["edges"]) > 0