import os
import tempfile
from uuid import uuid4
from app.ingestion.pipeline import ingest_repository
from app.models.project import Project
from app.models.repository import Repository
from app.models.user import User
from app.models.file import File, FileType
from app.models.code_chunk import CodeChunk
from app.repositories.project_repository import ProjectRepository
def _setup_repo(db_session) -> tuple[str, str]:
    user = User(name="Indexing User", email=f"index-{uuid4()}@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    project = Project(user_id=user.id, name="Indexing Project", description="Test")
    db_session.add(project)
    db_session.flush()
    repository = Repository(project_id=project.id, url="https://example.com/repo.git", branch="main")
    db_session.add(repository)
    db_session.flush()
    return str(project.id), str(repository.id)
def test_ingest_repository_creates_files_and_chunks(db_session):
    project_id, repository_id = _setup_repo(db_session)
    with tempfile.TemporaryDirectory() as repo_path:
        os.makedirs(os.path.join(repo_path, "app"))
        with open(os.path.join(repo_path, "app", "main.py"), "w", encoding="utf-8") as f:
            f.write("def hello():\n    print('hello')\n\n\ndef world():\n    pass\n")
        with open(os.path.join(repo_path, "README.md"), "w", encoding="utf-8") as f:
            f.write("# Title\n\nBody\n")
        with open(os.path.join(repo_path, ".env"), "w", encoding="utf-8") as f:
            f.write("SECRET=value\n")
        result = ingest_repository(repo_path, repository_id, project_id, db_session)
        assert result["files_total"] >= 3
        assert result["files_processed"] >= 2
        assert result["chunks_created"] >= 1
        files = db_session.query(File).filter(File.repository_id == repository_id).all()
        assert len(files) >= 2
        paths = [f.path for f in files]
        assert "app/main.py" in paths
        assert "README.md" in paths
        py_file = next(f for f in files if f.path == "app/main.py")
        chunks = db_session.query(CodeChunk).filter(CodeChunk.file_id == py_file.id).all()
        assert len(chunks) >= 1
        assert chunks[0].language == "python"
def test_ingest_repository_skips_excluded_files(db_session):
    project_id, repository_id = _setup_repo(db_session)
    with tempfile.TemporaryDirectory() as repo_path:
        os.makedirs(os.path.join(repo_path, "node_modules", "pkg"))
        with open(os.path.join(repo_path, "node_modules", "pkg", "index.js"), "w", encoding="utf-8") as f:
            f.write("module.exports = {};\n")
        with open(os.path.join(repo_path, "app.py"), "w", encoding="utf-8") as f:
            f.write("print('hello')\n")
        result = ingest_repository(repo_path, repository_id, project_id, db_session)
        files = db_session.query(File).filter(File.repository_id == repository_id).all()
        paths = [f.path for f in files]
        assert "node_modules/pkg/index.js" not in paths
        assert "app.py" in paths
def test_ingest_repository_handles_binary_file(db_session):
    project_id, repository_id = _setup_repo(db_session)
    with tempfile.TemporaryDirectory() as repo_path:
        with open(os.path.join(repo_path, "image.png"), "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n\x00\x00\x00")
        with open(os.path.join(repo_path, "main.py"), "w", encoding="utf-8") as f:
            f.write("print('hello')\n")
        result = ingest_repository(repo_path, repository_id, project_id, db_session)
        files = db_session.query(File).filter(File.repository_id == repository_id).all()
        paths = [f.path for f in files]
        assert "image.png" not in paths
        assert "main.py" in paths