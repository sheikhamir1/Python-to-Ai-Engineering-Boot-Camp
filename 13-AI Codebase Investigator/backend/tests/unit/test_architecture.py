from app.architecture.analyzer import RepositoryAnalyzer, FileInfo
from app.architecture.dependency_graph import build_dependency_graph
from app.architecture.service_map import map_services
def test_analyzer_detects_frontend():
    analyzer = RepositoryAnalyzer()
    files = [
        FileInfo(path="frontend/src/App.tsx", language="typescript", content="import React from 'react';\nexport default function App() {}"),
        FileInfo(path="backend/main.py", language="python", content="from fastapi import FastAPI\napp = FastAPI()"),
    ]
    components = analyzer.analyze(files)
    types = {c.type for c in components}
    assert "frontend" in types
    assert "backend" in types
def test_analyzer_detects_auth_from_content():
    analyzer = RepositoryAnalyzer()
    files = [
        FileInfo(path="app/auth.py", language="python", content="import jwt\ndef login(): pass"),
    ]
    components = analyzer.analyze(files)
    types = {c.type for c in components}
    assert "auth" in types
def test_analyzer_detects_database_from_content():
    analyzer = RepositoryAnalyzer()
    files = [
        FileInfo(path="db/session.py", language="python", content="from sqlalchemy import create_engine\nengine = create_engine('...')"),
    ]
    components = analyzer.analyze(files)
    types = {c.type for c in components}
    assert "database" in types
def test_analyzer_detects_external_integrations():
    analyzer = RepositoryAnalyzer()
    files = [
        FileInfo(path="app/payments.py", language="python", content="import stripe\ndef charge(): pass"),
    ]
    components = analyzer.analyze(files)
    types = {c.type for c in components}
    assert "external" in types
def test_analyzer_empty_files():
    analyzer = RepositoryAnalyzer()
    components = analyzer.analyze([])
    assert components == []
def test_dependency_graph_basic():
    files = [
        ("app/main.py", "from app.auth import login\nfrom app.models import User"),
        ("app/auth.py", "from app.models import User"),
        ("app/models.py", "from database import session"),
        ("database.py", ""),
    ]
    graph = build_dependency_graph(files)
    assert "app" in graph.nodes
    assert "database" in graph.nodes
def test_dependency_graph_edges():
    files = [
        ("app/main.py", "from app.auth import login"),
        ("app/auth.py", ""),
    ]
    graph = build_dependency_graph(files)
    edge_pairs = [(e[0], e[1]) for e in graph.edges]
    assert ("app/main.py", "app") in edge_pairs
def test_dependency_graph_empty():
    graph = build_dependency_graph([])
    assert graph.nodes == {}
    assert graph.edges == []
def test_service_map_groups_files():
    files = [
        ("app/services/user.py", ""),
        ("app/services/order.py", ""),
        ("app/models/user.py", ""),
        ("app/routes/auth.py", ""),
        ("app/middleware/auth.py", ""),
        ("app/repositories/user.py", ""),
        ("app/utils/helpers.py", ""),
    ]
    result = map_services(files)
    names = {s["name"] for s in result.services}
    assert "services" in names
    assert "models" in names
    assert "routes" in names
    assert "middleware" in names
    assert "repositories" in names
def test_service_map_deduplicates_paths():
    files = [
        ("app/services/user.py", ""),
        ("app/services/user.py", ""),
    ]
    result = map_services(files)
    service = next(s for s in result.services if s["name"] == "services")
    assert service["file_count"] == 1