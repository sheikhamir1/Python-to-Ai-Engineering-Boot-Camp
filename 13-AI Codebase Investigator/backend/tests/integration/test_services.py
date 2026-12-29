from uuid import UUID
from unittest.mock import patch
from app.models.user import User
from app.services.auth_service import AuthService
from app.services.project_service import ProjectService
from app.services.conversation_service import ConversationService
from app.services.chat_service import ChatService
from app.schemas.user import UserCreate
from app.schemas.project import ProjectCreate
from app.models.message import MessageRole
from app.core.exceptions import ValidationError
def test_auth_service_register_integration(db_session):
    service = AuthService(db_session)
    data = UserCreate(name="Service User", email="service@example.com", password="secret")
    user = service.register(data)
    assert user.id is not None
    assert user.email == "service@example.com"
    assert user.name == "Service User"
def test_auth_service_register_duplicate_email_integration(db_session):
    service = AuthService(db_session)
    data = UserCreate(name="User", email="dup@example.com", password="secret")
    service.register(data)
    try:
        service.register(data)
    except ValidationError as e:
        assert e.code == "EMAIL_EXISTS"
def test_auth_service_authenticate_integration(db_session):
    service = AuthService(db_session)
    data = UserCreate(name="Auth User", email="auth@example.com", password="secret")
    service.register(data)
    user = service.authenticate(email="auth@example.com", password="secret")
    assert user is not None
    assert user.email == "auth@example.com"
    assert service.authenticate(email="auth@example.com", password="wrong") is None
def test_project_service_create_project_integration(db_session):
    user = User(name="Proj User", email="proj@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    service = ProjectService(db_session)
    data = ProjectCreate(name="Integration Project", description="Desc")
    project = service.create_project(user_id=user.id, data=data)
    assert project.id is not None
    assert project.name == "Integration Project"
def test_project_service_get_projects_integration(db_session):
    user = User(name="Proj User 2", email="proj2@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    service = ProjectService(db_session)
    service.create_project(user_id=user.id, data=ProjectCreate(name="P1"))
    service.create_project(user_id=user.id, data=ProjectCreate(name="P2"))
    projects = service.get_projects_for_user(user_id=user.id)
    assert len(projects) == 2
def test_conversation_service_create_and_messages_integration(db_session):
    user = User(name="Conv User", email="conv@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    from app.repositories.project_repository import ProjectRepository
    project = ProjectRepository(db_session).create(user_id=user.id, name="Conv Project")
    service = ConversationService(db_session)
    conv = service.create_conversation(project_id=project.id, user_id=user.id, title="Chat")
    assert conv.id is not None
    service.add_message(conversation_id=conv.id, role=MessageRole.user, content="Hello")
    service.add_message(conversation_id=conv.id, role=MessageRole.assistant, content="Hi")
    messages = service.get_messages(conversation_id=conv.id)
    assert len(messages) == 2
def test_chat_service_chat_integration(db_session):
    user = User(name="Chat User", email="chat@example.com", password_hash="hashed")
    db_session.add(user)
    db_session.flush()
    from app.repositories.project_repository import ProjectRepository
    from app.repositories.conversation_repository import ConversationRepository
    project = ProjectRepository(db_session).create(user_id=user.id, name="Chat Project")
    conv = ConversationRepository(db_session).create(project_id=project.id, user_id=user.id, title="Chat")
    with patch("app.services.chat_service.generate_answer", return_value={"answer": "Mocked answer", "sources": []}):
        service = ChatService(db_session)
        result = service.chat(conversation_id=conv.id, message_content="Hello")
        assert result["conversation_id"] == conv.id
        assert result["message"] == "Mocked answer"