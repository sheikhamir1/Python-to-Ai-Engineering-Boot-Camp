from pydantic import ValidationError
from app.schemas.user import UserCreate, UserLogin, UserRead
from app.schemas.project import ProjectCreate, ProjectRead
from app.schemas.repository import RepositoryCreate, RepositoryUpdate, RepositoryRead
from app.schemas.file import FileCreate, FileRead
from app.schemas.code_chunk import CodeChunkCreate, CodeChunkRead
from app.schemas.conversation import ConversationCreate, ConversationRead
from app.schemas.message import MessageCreate, MessageRead
from app.schemas.message_source import MessageSourceCreate, MessageSourceRead
from app.schemas.indexing_job import (
    IndexingJobCreate,
    IndexingJobUpdate,
    IndexingJobRead,
)
from app.models.user import User
from app.models.project import Project
from app.models.repository import Repository
from app.models.file import File
from app.models.code_chunk import CodeChunk
from app.models.conversation import Conversation
from app.models.message import Message, MessageRole
from app.models.message_source import MessageSource
from app.models.indexing_job import IndexingJob, IndexingJobStatus
def test_schema_imports():
    assert UserCreate
    assert UserLogin
    assert UserRead
    assert ProjectCreate
    assert ProjectRead
    assert RepositoryCreate
    assert RepositoryUpdate
    assert RepositoryRead
    assert FileCreate
    assert FileRead
    assert CodeChunkCreate
    assert CodeChunkRead
    assert ConversationCreate
    assert ConversationRead
    assert MessageCreate
    assert MessageRead
    assert MessageSourceCreate
    assert MessageSourceRead
    assert IndexingJobCreate
    assert IndexingJobUpdate
    assert IndexingJobRead
def test_user_create_schema():
    data = UserCreate(name="Test User", email="TEST@Example.COM", password="secret")
    assert data.name == "Test User"
    assert data.email == "test@example.com"
    assert data.password == "secret"
def test_user_create_schema_invalid_empty_name():
    try:
        UserCreate(name="", email="test@example.com", password="secret")
    except ValidationError:
        pass
    else:
        raise AssertionError("Expected validation error for empty name")
def test_user_login_schema():
    data = UserLogin(email="user@example.com", password="secret")
    assert data.email == "user@example.com"
    assert data.password == "secret"
def test_user_read_from_model():
    from datetime import datetime, timezone
    user = User(
        name="Test User",
        email="test@example.com",
        password_hash="hashed",
    )
    user.id = "00000000-0000-0000-0000-000000000001"
    user.created_at = datetime.now(timezone.utc)
    user.updated_at = datetime.now(timezone.utc)
    schema = UserRead.model_validate(user)
    assert schema.name == "Test User"
    assert schema.email == "test@example.com"
def test_project_create_schema():
    from uuid import UUID
    data = ProjectCreate(
        name="Test Project",
        description="Test",
        repository_id=UUID("00000000-0000-0000-0000-000000000002"),
    )
    assert data.name == "Test Project"
    assert data.repository_id is not None
def test_repository_create_schema():
    from uuid import UUID
    data = RepositoryCreate(
        project_id=UUID("00000000-0000-0000-0000-000000000003"),
        url="https://github.com/test/repo",
        branch="main",
        status="connected",
    )
    assert data.project_id is not None
    assert str(data.url) == "https://github.com/test/repo"
def test_repository_update_schema():
    data = RepositoryUpdate(branch="develop", status="indexed")
    assert data.branch == "develop"
    assert data.status.value == "indexed"
def test_repository_create_schema_rejects_invalid_url():
    from pydantic import ValidationError
    from uuid import UUID
    try:
        RepositoryCreate(project_id=UUID("00000000-0000-0000-0000-000000000003"), url="not-a-url")
    except ValidationError:
        assert True
        return
    assert False, "Expected ValidationError for invalid URL"
def test_file_create_schema():
    from uuid import UUID
    data = FileCreate(
        repository_id=UUID("00000000-0000-0000-0000-000000000004"),
        path="src/main.py",
        language="python",
        size=1024,
        file_type="code",
    )
    assert data.path == "src/main.py"
    assert data.size == 1024
def test_code_chunk_create_schema():
    from uuid import UUID
    data = CodeChunkCreate(
        file_id=UUID("00000000-0000-0000-0000-000000000005"),
        content="def hello(): pass",
        language="python",
        start_line=1,
        end_line=1,
        symbol_name="hello",
        symbol_type="function",
    )
    assert data.content == "def hello(): pass"
    assert data.start_line == 1
def test_conversation_create_schema():
    from uuid import UUID
    data = ConversationCreate(
        project_id=UUID("00000000-0000-0000-0000-000000000006"),
        title="Test Conversation",
    )
    assert data.title == "Test Conversation"
def test_message_create_schema():
    from uuid import UUID
    from app.models.message import MessageRole
    data = MessageCreate(
        conversation_id=UUID("00000000-0000-0000-0000-000000000007"),
        role=MessageRole.user,
        content="How does auth work?",
    )
    assert data.role == MessageRole.user
    assert data.content == "How does auth work?"
def test_message_source_create_schema():
    from uuid import UUID
    data = MessageSourceCreate(
        message_id=UUID("00000000-0000-0000-0000-000000000008"),
        file_path="src/auth.py",
        start_line=10,
        end_line=20,
        relevance_score=0.9,
    )
    assert data.file_path == "src/auth.py"
    assert data.relevance_score == 0.9
def test_indexing_job_create_schema():
    from uuid import UUID
    data = IndexingJobCreate(
        repository_id=UUID("00000000-0000-0000-0000-000000000009"),
        status="completed",
        files_total=10,
        files_processed=10,
        chunks_created=5,
    )
    assert data.status.value == "completed"
def test_indexing_job_update_schema():
    data = IndexingJobUpdate(
        status="completed",
        files_processed=10,
        chunks_created=5,
    )
    assert data.status.value == "completed"