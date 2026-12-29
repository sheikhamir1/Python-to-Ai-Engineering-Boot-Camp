from unittest.mock import MagicMock, patch
from app.models.user import User
from app.models.message import MessageRole
from app.services.auth_service import AuthService
from app.services.project_service import ProjectService
from app.services.conversation_service import ConversationService
from app.services.chat_service import ChatService
from app.services.search_service import SearchService
from app.schemas.user import UserCreate
from app.schemas.project import ProjectCreate
from app.core.exceptions import ValidationError
def test_auth_service_register():
    db = MagicMock()
    db.query(User).filter().first.return_value = None
    service = AuthService(db)
    data = UserCreate(name="Test", email="test@example.com", password="secret")
    user = service.register(data)
    assert user.email == "test@example.com"
    assert user.name == "Test"
def test_auth_service_register_duplicate_email():
    db = MagicMock()
    db.query(User).filter().first.return_value = object()
    service = AuthService(db)
    data = UserCreate(name="Test", email="test@example.com", password="secret")
    try:
        service.register(data)
    except ValidationError as e:
        assert e.code == "EMAIL_EXISTS"
def test_project_service_create_project():
    db = MagicMock()
    service = ProjectService(db)
    data = ProjectCreate(name="Project A")
    project = service.create_project(user_id="user-1", data=data)
    assert project.name == "Project A"
def test_conversation_service_create_and_add_message():
    db = MagicMock()
    service = ConversationService(db)
    conv = service.create_conversation(project_id="proj-1", user_id="user-1", title="Chat")
    assert conv.title == "Chat"
    msg = service.add_message(conversation_id=conv.id, role=MessageRole.user, content="Hello")
    assert msg.content == "Hello"
def test_chat_service_chat():
    db = MagicMock()
    with patch("app.services.chat_service.generate_answer", return_value={"answer": "mocked", "sources": []}):
        service = ChatService(db)
        result = service.chat(conversation_id="conv-1", message_content="Hello")
        assert result["conversation_id"] == "conv-1"
        assert result["message"] == "mocked"
        assert result["sources"] == []
def test_search_service_search_code():
    db = MagicMock()
    service = SearchService(db)
    results = service.search_code(query="auth")
    assert results == []