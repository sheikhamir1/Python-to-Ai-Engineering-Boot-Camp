from uuid import UUID
from app.models.user import User
from app.repositories.project_repository import ProjectRepository
from app.repositories.file_repository import FileRepository
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.conversation_repository import ConversationRepository
from app.models.message import MessageRole
def test_project_repository_create_and_get(db_session):
    user = User(name="Repo User", email="repo@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    repo = ProjectRepository(db_session)
    project = repo.create(user_id=user.id, name="Project A", description="Desc A")
    assert project.id is not None
    assert project.name == "Project A"
    assert project.description == "Desc A"
    fetched = repo.get_by_id(project.id)
    assert fetched is not None
    assert fetched.name == "Project A"
def test_project_repository_get_by_user(db_session):
    user = User(name="Repo User 2", email="repo2@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    repo = ProjectRepository(db_session)
    repo.create(user_id=user.id, name="P1")
    repo.create(user_id=user.id, name="P2")
    projects = repo.get_by_user(user_id=user.id)
    assert len(projects) == 2
def test_project_repository_update(db_session):
    user = User(name="Repo User 3", email="repo3@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    repo = ProjectRepository(db_session)
    project = repo.create(user_id=user.id, name="Old Name")
    updated = repo.update(project, name="New Name", description="New Desc")
    assert updated.name == "New Name"
    assert updated.description == "New Desc"
def test_project_repository_delete(db_session):
    user = User(name="Repo User 4", email="repo4@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    repo = ProjectRepository(db_session)
    project = repo.create(user_id=user.id, name="To Delete")
    repo.delete(project)
    assert repo.get_by_id(project.id) is None
def test_file_repository_create_and_list(db_session):
    user = User(name="File User", email="file@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    project_repo = ProjectRepository(db_session)
    project = project_repo.create(user_id=user.id, name="File Project")
    repository = project_repo.attach_repository(project, "https://github.com/test/repo")
    file_repo = FileRepository(db_session)
    file1 = file_repo.create(repository_id=repository.id, path="src/a.py", language="python", size=10, file_type="code")
    file2 = file_repo.create(repository_id=repository.id, path="src/b.py", language="python", size=20, file_type="code")
    files = file_repo.get_by_repository(repository_id=repository.id)
    assert len(files) == 2
    assert file_repo.get_by_path(repository_id=repository.id, path="src/a.py") is not None
def test_chunk_repository_create_and_list(db_session):
    user = User(name="Chunk User", email="chunk@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    project_repo = ProjectRepository(db_session)
    project = project_repo.create(user_id=user.id, name="Chunk Project")
    repository = project_repo.attach_repository(project, "https://github.com/test/repo")
    file_repo = FileRepository(db_session)
    file_obj = file_repo.create(repository_id=repository.id, path="src/main.py", language="python", size=100, file_type="code")
    chunk_repo = ChunkRepository(db_session)
    chunk = chunk_repo.create(
        file_id=file_obj.id,
        content="def hello(): pass",
        language="python",
        start_line=1,
        end_line=1,
        symbol_name="hello",
        symbol_type="function",
    )
    chunks = chunk_repo.get_by_file(file_id=file_obj.id)
    assert len(chunks) == 1
    assert chunks[0].content == "def hello(): pass"
def test_conversation_repository_create_and_messages(db_session):
    user = User(name="Chat User", email="chat@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    project_repo = ProjectRepository(db_session)
    project = project_repo.create(user_id=user.id, name="Chat Project")
    conv_repo = ConversationRepository(db_session)
    conversation = conv_repo.create(project_id=project.id, user_id=user.id, title="Test Chat")
    assert conversation.id is not None
    assert conversation.title == "Test Chat"
    conv_repo.add_message(conversation_id=conversation.id, role=MessageRole.user, content="Hello")
    conv_repo.add_message(conversation_id=conversation.id, role=MessageRole.assistant, content="Hi there")
    messages = conv_repo.get_messages(conversation_id=conversation.id)
    assert len(messages) == 2
    assert messages[0].role == MessageRole.user
    assert messages[1].role == MessageRole.assistant